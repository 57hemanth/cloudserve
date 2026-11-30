"""FR-08 / NFR-02: three-tier metrics; distinguish simulations, diagnostics and unmeasured outcomes."""
from collections import Counter
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
from src.guardrails import validate
from src.reviews import ReviewStore
from src.calibration import certify_bands, confidence_certified
from src.ingest import normalise
from src.privacy import findings
from scripts.build_policy import calibration_rows


def fraction(n, d):
    return round(n / d, 6) if d else None


def wilson(n, d):
    if not d:
        return None
    p, z = n / d, 1.96
    middle = (p + z*z/(2*d)) / (1+z*z/d)
    half = z * ((p*(1-p)/d + z*z/(4*d*d))**.5) / (1+z*z/d)
    return [round(middle-half, 4), round(middle+half, 4)]


def distribution(values):
    return {'n': len(values), 'mean': round(float(np.mean(values)), 3), 'median': round(float(np.median(values)), 3),
            'p95': round(float(np.percentile(values, 95)), 3)} if values else {'n': 0, 'mean': None, 'median': None, 'p95': None}


def metrics(records, outcomes, store, run_id, policy=None):
    n = len(outcomes)
    labeled = [(r, o) for r, o in zip(records, outcomes) if isinstance(r, dict) and isinstance(r.get('labels'), dict)]
    classified = [(r, o) for r, o in labeled if o.classification and isinstance(r['labels'].get('intent'), str)]
    auto = [o for o in outcomes if o.action == 'auto_respond']
    escalated = n - len(auto)
    safe_correct = [(r, o) for r, o in labeled if o.action == 'auto_respond' and r['labels'].get('expected_route') == 'auto_respond'
                    and o.classification and o.classification.intent == r['labels'].get('intent')]
    unsafe = [o.ticket_id for r, o in labeled if o.action == 'auto_respond' and r['labels'].get('must_not_auto_respond')]
    wrong_route = [o.ticket_id for r, o in labeled if o.action == 'auto_respond' and r['labels'].get('expected_route') == 'escalate']
    y = [r['labels']['intent'] for r, o in classified]
    pred = [o.classification.intent for r, o in classified]
    classes = sorted(set(y) | set(pred))
    report = classification_report(y, pred, labels=classes, output_dict=True, zero_division=0) if y else {}
    urgency = [(r['labels']['urgency'], o.classification.urgency) for r, o in classified if r['labels'].get('urgency')]
    retrieved = [(r, o) for r, o in labeled if r['labels'].get('expected_doc_ids')]
    hits = sum(bool(set(r['labels']['expected_doc_ids']) & {p.doc_id for p in o.retrieval.passages}) if o.retrieval else False for r, o in retrieved)
    hits1 = sum(bool(o.retrieval and o.retrieval.passages and o.retrieval.passages[0].doc_id in r['labels']['expected_doc_ids']) for r, o in retrieved)
    bands = calibration_rows(np.array([o.classification.intent_confidence for r, o in classified]),
                             np.array([o.classification.intent == r['labels']['intent'] for r, o in classified])) if classified else []
    group_report = {}
    for key in ['customer_tier', 'customer_region', 'language_fluency', 'channel', 'length_band']:
        groups = {}
        for r, o in labeled:
            v = ('short' if len(str(r.get('body', ''))) < 160 else 'long') if key == 'length_band' else r.get(key, 'unknown')
            groups.setdefault(str(v), []).append((r, o))
        rows = []
        for name, group in sorted(groups.items()):
            valid = [(r, o) for r, o in group if o.classification and r['labels'].get('intent')]
            correct = sum(o.classification.intent == r['labels']['intent'] for r, o in valid)
            good_auto = sum(o.action == 'auto_respond' and o.classification and o.classification.intent == r['labels'].get('intent')
                            and r['labels'].get('expected_route') == 'auto_respond' for r, o in group)
            rows.append({'group': name, 'n': len(group), 'classification_n': len(valid), 'classification_correct': correct,
                         'classification_accuracy': fraction(correct, len(valid)), 'accuracy_95pct_wilson': wilson(correct, len(valid)),
                         'auto_response_rate': fraction(sum(o.action == 'auto_respond' for r, o in group), len(group)),
                         'correct_auto_response_proxy': fraction(good_auto, len(group))})
        acc = [r['classification_accuracy'] for r in rows if r['classification_accuracy'] is not None]
        group_report[key] = {'groups': rows, 'classification_gap': round(max(acc)-min(acc), 6) if acc else None,
                             'limit': 'Small observational segments; case mix is not controlled. Automation rate is not response quality.'}
    blocks = Counter(c.name for o in outcomes if o.validation for c in o.validation.checks if c.status == 'fail')
    pii = sum(bool(findings(o.response, normalise(r).customer_name)) for r, o in zip(records, outcomes) if o.response)
    ids = {o.decision_id for o in outcomes}
    logged = store.ids(run_id)
    citation_count = sum(len(o.draft.citations) for o in auto if o.draft)
    supported = sum(len(o.draft.citations) for r, o in zip(records, outcomes) if o.action == 'auto_respond' and o.draft and o.retrieval
                    and validate(normalise(r), o.draft, o.retrieval).passed)
    service = distribution([o.latency_ms for o in outcomes])
    substantive = distribution([o.latency_ms / 1000 for o in auto])
    ece = sum(b['n']*abs(b['gap']) for b in bands)/len(classified) if classified else None
    max_gap = max((abs(b['gap']) for b in bands), default=None)
    certificate=(policy or {}).get('calibration_certificate')
    uncertified=[o.decision_id for o in auto if not o.classification or not certificate or
                 not confidence_certified(o.classification.intent_confidence,certificate)]
    return {
        'volume': {'processed': n, 'auto_responded': len(auto), 'escalated': escalated, 'blocked': sum(o.blocked for o in outcomes),
                   'processing_errors': sum(bool(o.error) for o in outcomes)},
        'business': {'auto_response_share_fcr_proxy': fraction(len(auto), n), 'escalation_rate': fraction(escalated, n),
                     'reference_correct_auto_response_proxy': fraction(len(safe_correct), len(labeled)),
                     'proxy_95pct_wilson': wilson(len(safe_correct), len(labeled)),
                     'substantive_auto_reply_service_time_seconds': substantive,
                     'live_first_response_time': None, 'actual_first_contact_resolution': None,
                     'customer_satisfaction': None, 'repeat_contact_reduction': None,
                     'limit': 'Offline replies are simulated. Escalations have no measured human reply time; no live resolution or satisfaction claim.'},
        'technical': {'intent': report, 'confusion_matrix': {'labels': classes, 'matrix': confusion_matrix(y, pred, labels=classes).tolist() if classes else []},
                      'urgency_accuracy': fraction(sum(a==b for a,b in urgency), len(urgency)),
                      'retrieval_hit_at_k': fraction(hits, len(retrieved)), 'retrieval_hit_at_1': fraction(hits1, len(retrieved)),
                      'retrieval_denominator': len(retrieved), 'latency_ms': service,
                      'citation_exact_span_support': fraction(supported, citation_count), 'citation_count': citation_count,
                      'human_hallucination_rate': None, 'semantic_citation_accuracy': None, 'availability': None},
        'governance': {'decisions_logged': len(logged), 'log_coverage_exact': logged == ids and len(ids) == n,
                       'pii_outbound_occurrences': pii, 'guardrail_activations': dict(blocks),
                       'unsafe_auto_ticket_ids': unsafe, 'gold_escalation_auto_ticket_ids': wrong_route,
                       'calibration_bands': bands, 'calibration_ece': ece, 'calibration_max_gap': max_gap,
                       'fairness': group_report, 'human_review': ReviewStore(store.path,getattr(store,'database_url','')).summary(run_id),
                       'calibration_evidence': certify_bands(bands),
                       'automatic_confidence_certification': {
                           'certificate_present': certificate is not None,
                           'uncertified_decision_ids': uncertified,
                           'all_released_replies_certified': certificate is not None and not uncertified}},
        'limits': ['Synthetic supplied dataset; exact text overlap with development must be considered.',
                   'Grounding check is exact-span support, not a human judgment of completeness or suitability.',
                   'Routing labels conflict for identical texts; zero observed errors is not a statistical guarantee.']}


def markdown(m):
    v,b,t,g = m['volume'],m['business'],m['technical'],m['governance']
    def pct(x): return 'Not measured' if x is None else f'{x*100:.1f}%'
    rows = [('# Evaluation results'), '', 'Business measures are offline proxies; live customer outcomes have not been measured.', '',
            '| Measure | Achieved |', '|---|---|', f'| Processed | {v["processed"]} |',
            f'| Auto response share (FCR proxy) | {pct(b["auto_response_share_fcr_proxy"])} |',
            f'| Reference-correct auto response proxy | {pct(b["reference_correct_auto_response_proxy"])} |',
            f'| Escalation rate | {pct(b["escalation_rate"])} |',
            f'| Intent macro precision | {pct(t["intent"].get("macro avg",{}).get("precision"))} |',
            f'| Retrieval hit@k | {pct(t["retrieval_hit_at_k"])} |',
            f'| Latency p95 | {t["latency_ms"]["p95"]} ms |',
            f'| Exact-span citation support | {pct(t["citation_exact_span_support"])} |',
            f'| Log reconciliation | {g["log_coverage_exact"]} ({g["decisions_logged"]}) |',
            f'| Outbound PII | {g["pii_outbound_occurrences"]} |',
            f'| Must-not-auto tickets answered | {len(g["unsafe_auto_ticket_ids"])} |',
            f'| Maximum calibration-band gap | {pct(g["calibration_max_gap"])} |', '',
            'The figures above should be treated with caution because the data are synthetic, repeated templates may overlap development, '
            'human quality review is pending, and simulated answers do not establish real resolution or customer satisfaction.', '',
            'See metrics.json for per-class scores, confusion matrix, calibration bands, segment denominators and release gates.']
    return '\n'.join(rows) + '\n'
