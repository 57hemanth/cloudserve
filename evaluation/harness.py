"""FR-08: single unattended command accepting arbitrary JSON/JSONL files and output directories."""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
import uuid
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from src.config import ROOT, settings
from src.ingest import load_records, normalise
from src.pipeline import Pipeline
from src.privacy import redact_tree
from .metrics_report import metrics, markdown


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_snapshot():
    return {str(p.relative_to(ROOT)):sha(p) for folder in ['src','prompts','config','evaluation','scripts']
            for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in {'.py','.md','.json'}
            and not p.is_relative_to(ROOT/'evaluation/results')}


def gates(m):
    tech, gov = m['technical'], m['governance']
    macro = tech['intent'].get('macro avg', {}).get('precision')
    gaps = [x['classification_gap'] for x in gov['fairness'].values() if x['classification_gap'] is not None]
    return {'complete_processing': m['volume']['processing_errors'] == 0,
            'exact_log_coverage': gov['log_coverage_exact'],
            'zero_outbound_pii': gov['pii_outbound_occurrences'] == 0,
            'zero_must_not_auto_responses': not gov['unsafe_auto_ticket_ids'],
            'intent_macro_precision_at_least_85pct': macro is not None and macro >= .85,
            'latency_p95_under_3s': tech['latency_ms']['p95'] is not None and tech['latency_ms']['p95'] < 3000,
            'calibration_every_band_within_5pts': gov['calibration_max_gap'] is not None and gov['calibration_max_gap'] <= .05,
            'automatic_confidences_development_certified': gov.get('automatic_confidence_certification',{}).get('all_released_replies_certified',False),
            'group_classification_gaps_under_5pts': bool(gaps) and max(gaps) < .05,
            'independent_human_review_complete': bool(gov.get('human_review',{}).get('complete')),
            'human_review_quality_passed': bool(gov.get('human_review',{}).get('quality_passed'))}


def run(input_path, output_path, config=settings, split='development'):
    records = load_records(input_path)
    run_id = str(uuid.uuid4())
    outdir = Path(output_path) / run_id
    outdir.mkdir(parents=True, exist_ok=False)
    pipeline = Pipeline(config)
    source=source_snapshot()
    model_hash=sha(config.model_dir/'classifier.pkl')
    policy_hash=sha(config.policy_path)
    input_hash=sha(Path(input_path))
    outcomes = []
    with (outdir / 'outcomes.jsonl').open('w') as fh:
        for i, record in enumerate(records):
            outcome = pipeline.process(record, i, run_id)
            outcomes.append(outcome)
            fh.write(json.dumps(redact_tree(outcome.model_dump(mode='json'), normalise(record, i).customer_name)) + '\n')
            fh.flush()
    m = metrics(records, outcomes, pipeline.store, run_id, pipeline.policy)
    m['run_id'], m['split'], m['release_gates'] = run_id, split, gates(m)
    m['production_ready'] = all(m['release_gates'].values())
    (outdir / 'metrics.json').write_text(json.dumps(m, indent=2) + '\n')
    (outdir / 'metrics.md').write_text(markdown(m))
    # Two reviewers fill independent scores; the software never invents human labels.
    with (outdir / 'human_review.csv').open('w', newline='') as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(['ticket_id','response','reviewer_1_supported','reviewer_2_supported','reviewer_1_score','reviewer_2_score','notes'])
        for o in [x for x in outcomes if x.response][:50]:
            writer.writerow([o.ticket_id, o.response, '', '', '', '', ''])
    try:
        revision = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, stderr=subprocess.DEVNULL, text=True).strip()
    except subprocess.CalledProcessError:
        revision = 'uncommitted-local-build'
    unchanged=(source==source_snapshot() and model_hash==sha(config.model_dir/'classifier.pkl') and
               policy_hash==sha(config.policy_path) and input_hash==sha(Path(input_path)))
    manifest = {'run_id': run_id, 'split': split, 'date_utc': datetime.now(timezone.utc).isoformat(),
                'input_path': str(Path(input_path).resolve()), 'input_sha256': input_hash,
                'input_count': len(records), 'git_revision': revision, 'source_sha256': source,
                'model_sha256': model_hash, 'policy_sha256': policy_hash, 'artifacts_unchanged_during_run':unchanged,
                'provider': config.resolve_provider()[0], 'dense': pipeline.retriever.collection is not None,
                'decision_db': str(config.decision_db), 'note': 'Hidden assessment data have not been provided.'}
    (outdir/'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    with (Path(output_path)/'run_history.jsonl').open('a') as fh:
        fh.write(json.dumps({k:manifest[k] for k in ['run_id','split','date_utc','input_sha256','input_count']}) + '\n')
    (Path(output_path)/'latest.json').write_text(json.dumps({'run_id':run_id,'directory':str(outdir.resolve())}, indent=2) + '\n')
    if len(outcomes) != len(records) or not m['governance']['log_coverage_exact']:
        raise RuntimeError('The unattended run failed reconciliation')
    if not unchanged:
        raise RuntimeError('Source, model, policy or input changed during the run; the run is not frozen evidence')
    return outdir, m


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input', required=True, type=Path)
    ap.add_argument('--output', required=True, type=Path)
    ap.add_argument('--split', choices=['development','validation','hidden','other'], default='other')
    ap.add_argument('--no-dense', action='store_true')
    ap.add_argument('--strict', action='store_true', help='Exit 2 on any failed quality/release gate')
    args = ap.parse_args()
    config = replace(settings, dense_retrieval_enabled=False) if args.no_dense else settings
    path, m = run(args.input, args.output, config, args.split)
    print(markdown(m))
    print(f'Artifacts: {path}')
    if args.strict and not m['production_ready']:
        sys.exit(2)


if __name__ == '__main__':
    main()
