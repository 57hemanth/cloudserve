"""FR-02/FR-03/FR-04: development-only grouped calibration and measured retrieval/policy selection."""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from src.classify import TicketClassifier
from src.calibration import certify_bands, confidence_certified
from src.config import ROOT, settings
from src.guardrails import SENSITIVE, preflight
from src.ingest import normalise
from src.retrieve import Retriever, load_docs

WRONG_ANSWER_COST = 4.0  # Experimental assumption; not a stakeholder-approved financial estimate.
UNNEEDED_ESCALATION_COST = 1.0
MIN_AUTO_PRECISION = 0.98


def calibration_rows(conf, correct, bands=10):
    rows = []
    for i in range(bands):
        lo, hi = i / bands, (i + 1) / bands
        m = (conf >= lo) & ((conf < hi) if i < bands - 1 else (conf <= hi))
        if m.any():
            stated, observed = float(conf[m].mean()), float(correct[m].mean())
            rows.append({"band": f"{lo:.1f}-{hi:.1f}", "n": int(m.sum()), "stated": round(stated, 4),
                         "observed": round(observed, 4), "gap": round(stated - observed, 4)})
    return rows


def derive(input_path: Path, use_dense: bool = True) -> dict:
    raw = json.loads(input_path.read_text())
    tickets = [normalise(r, i) for i, r in enumerate(raw)]
    labels = [r["labels"] for r in raw]
    intents, urgencies = [l["intent"] for l in labels], [l["urgency"] for l in labels]
    by_intent = defaultdict(list)
    for label in labels:
        by_intent[label['intent']].append(label)
    # Label-derived protections plus explicit stakeholder never-automate topics (E-03).
    always = sorted(set(i for i, ls in by_intent.items() if np.mean([x['must_not_auto_respond'] for x in ls]) >= .95)
                    | {'security_incident', 'compliance_request', 'data_residency'})
    cnt, n = defaultdict(Counter), Counter()
    pairs = defaultdict(list)
    for label in labels:
        if label['expected_doc_ids']:
            n[label['intent']] += 1
            cnt[label['intent']].update(label['expected_doc_ids'])
        if label['intent'] not in always and label['answerable_from_docs']:
            pairs[(label['intent'], label['urgency'])].append(label['expected_route'] == 'escalate')
    conditional = {}
    for (intent, urgency), xs in sorted(pairs.items()):
        if urgency == 'high' and len(xs) >= 5 and np.mean(xs) >= .9:
            conditional[intent] = {'urgency': ['high'], 'p_high_cutoff': .5}
    prior = {i: {d: round(c / n[i], 4) for d, c in sorted(cs.items())} for i, cs in cnt.items()}
    print('Training classifier with nested grouped cross-validation...', flush=True)
    clf = TicketClassifier.train(tickets, intents, urgencies)
    clf.save()
    P, Pu = clf.oof['intent'], clf.oof['urgency']
    classes, uclasses = list(clf.intent_model.classes_), list(clf.urgency_model.classes_)
    pred, upred = np.array(classes)[P.argmax(1)], np.array(uclasses)[Pu.argmax(1)]
    conf = P.max(1)
    correct = pred == np.array(intents)
    certificate = certify_bands(calibration_rows(conf, correct))
    p_must = P[:, [classes.index(c) for c in always if c in classes]].sum(1)
    p_high = Pu[:, uclasses.index('high')]
    eligible = np.array([pred[i] not in always and not SENSITIVE.search(t.text) and preflight(t).passed and
                         not (pred[i] in conditional and p_high[i] >= conditional[pred[i]]['p_high_cutoff'])
                         for i, t in enumerate(tickets)]) & (p_must < .2)
    eligible &= np.array([confidence_certified(float(c), certificate) for c in conf])
    expected_auto = np.array([l['expected_route'] == 'auto_respond' for l in labels])
    safety = np.array([l['must_not_auto_respond'] for l in labels])
    curve = []
    for t in np.arange(.5, 1.001, .01):
        auto = eligible & (conf >= t)
        count = int(auto.sum())
        precision = float(correct[auto].mean()) if count else 1.0
        wrong, unsafe = int((auto & ~correct).sum()), int((auto & safety).sum())
        cost = WRONG_ANSWER_COST * (wrong + unsafe) + int((~auto & expected_auto).sum())
        curve.append({'threshold': round(float(t), 2), 'auto_count': count, 'auto_share': round(count / len(raw), 4),
                      'intent_precision_auto': round(precision, 4), 'wrong_intent_auto': wrong,
                      'unsafe_auto': unsafe, 'unneeded_escalations': int((~auto & expected_auto).sum()), 'cost': cost})
    certified_floor = min((b['low'] for b in certificate['automatic_ranges']),default=1.01)
    feasible = [x for x in curve if x['threshold'] >= certified_floor and x['auto_count'] and x['intent_precision_auto'] >= MIN_AUTO_PRECISION and x['unsafe_auto'] == 0]
    selected = min(feasible, key=lambda x: (x['cost'], x['threshold'])) if feasible else {'threshold': 1.01, 'auto_count': 0}
    docs = load_docs()
    grid = []
    for strategy in ('section', 'fixed', 'document'):
        R = Retriever(docs, {'doc_prior': prior, 'retrieval': {'chunking': strategy, 'relevance_threshold': -1}},
                      use_dense=use_dense, chroma_path=settings.storage_dir / 'chroma_experiments')
        print(f'Retrieval experiment {strategy}: {len(R.chunks)} chunks; dense={R.collection is not None}', flush=True)
        for lw, pw in [(0., 0.), (.15, .25), (.3, .5), (.3, 1.)]:
            R.lexical_weight, R.prior_weight = lw, pw
            hits1, hitsk, scores, count = 0, 0, [], 0
            for i, ticket in enumerate(tickets):
                expected = set(labels[i]['expected_doc_ids'])
                if not expected:
                    continue
                res = R.search(ticket.text, str(pred[i]))
                ids = list(dict.fromkeys(p.doc_id for p in res.passages))
                count += 1
                hits1 += bool(ids) and ids[0] in expected
                hitsk += bool(set(ids) & expected)
                if R.collection is not None:
                    scores.append(max((p.dense_score for p in res.passages if p.doc_id in expected), default=0.))
            grid.append({'chunking': strategy, 'lexical_weight': lw, 'prior_weight': pw,
                         'hit_at_1': round(hits1 / count, 4), 'hit_at_k': round(hitsk / count, 4),
                         'expected_doc_similarity_p2': round(float(np.percentile(scores, 2)), 4) if scores else None,
                         'n': count, 'chunks': len(R.chunks), 'dense': R.collection is not None})
    # Whole documents win ties: this small corpus has short articles with complete resolution steps.
    best = max(grid, key=lambda x: (x['hit_at_1'], x['hit_at_k'], x['chunking'] == 'document', -x['prior_weight']))
    relevance = round(max(.2, (best['expected_doc_similarity_p2'] or .32) - .02), 3)
    policy = {'version': 'policy-2.1-certified', 'derived_at': datetime.now(timezone.utc).isoformat(),
              'derived_from': f'{input_path.name} ({len(raw)} development tickets)',
              'input_sha256': hashlib.sha256(input_path.read_bytes()).hexdigest(),
              'calibration_protocol': clf.meta['calibration_protocol'],
              'calibration_certificate': certificate,
              'confidence_threshold': selected['threshold'], 'threshold_source': 'grouped OOF cost sweep; experimental capstone policy',
              'cost_model': {'wrong_answer': WRONG_ANSWER_COST, 'unneeded_escalation': UNNEEDED_ESCALATION_COST,
                             'status': 'illustrative assumption, not approved financial values', 'min_auto_precision': MIN_AUTO_PRECISION},
              'always_escalate_intents': always, 'must_escalate_probability_max': .2,
              'conditional_escalation': conditional, 'doc_prior': prior,
              'retrieval': {k: best[k] for k in ['chunking', 'lexical_weight', 'prior_weight']},
              'measurements': {'intent_oof_accuracy': round(float(correct.mean()), 4),
                               'urgency_oof_accuracy': round(float((upred == np.array(urgencies)).mean()), 4),
                               'urgency_majority_baseline': round(Counter(urgencies).most_common(1)[0][1] / len(raw), 4),
                               'selected_threshold': selected, 'retrieval_best': best},
              'threshold_curve': curve, 'retrieval_grid': grid, 'calibration_oof': calibration_rows(conf, correct)}
    policy['retrieval'].update(relevance_threshold=relevance, top_k=5, max_docs=2)
    return policy


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input', type=Path, default=settings.data_dir / 'development_tickets.json')
    ap.add_argument('--policy', type=Path, default=settings.policy_path)
    ap.add_argument('--report', type=Path, default=ROOT / 'docs/policy_derivation.md')
    ap.add_argument('--no-dense', action='store_true')
    args = ap.parse_args()
    policy = derive(args.input, not args.no_dense)
    args.policy.parent.mkdir(parents=True, exist_ok=True)
    args.policy.write_text(json.dumps(policy, indent=2) + '\n')
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text('# Development policy derivation\n\nNo validation labels were used. Grouped nested cross-validation excludes duplicate text across folds. '
                           'Retrieval priors and grid selection use all development labels and are development-fit diagnostics, not independent holdout estimates. '
                           'Safety precision refers to intent classification, not real customer resolution. Cost ratios are assumptions.\n\n```json\n'
                           + json.dumps(policy, indent=2) + '\n```\n')
    print(json.dumps(policy['measurements'], indent=2))
    print(f'Wrote policy {args.policy}; classifier saved in {settings.model_dir}')


if __name__ == '__main__':
    main()
