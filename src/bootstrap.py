"""NFR-01: explicit, idempotent build of classifier/policy and persistent corpus index."""
import argparse
from .config import settings, load_policy
from .retrieve import Retriever, load_docs
from .classify import TicketClassifier


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rebuild', action='store_true', help='Re-derive policy and train from development data only')
    ap.add_argument('--no-dense', action='store_true', help='Offline bootstrap with lexical retrieval')
    args = ap.parse_args()
    settings.ensure_dirs()
    if args.rebuild or not settings.policy_path.exists() or not (settings.model_dir / 'classifier.pkl').exists():
        from scripts.build_policy import derive
        import json
        policy = derive(settings.data_dir / 'development_tickets.json', not args.no_dense and settings.dense_retrieval_enabled)
        settings.policy_path.parent.mkdir(parents=True, exist_ok=True)
        settings.policy_path.write_text(json.dumps(policy, indent=2) + '\n')
        report = settings.policy_path.parent.parent / 'docs/policy_derivation.md'
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text('# Policy derivation\n\nDevelopment only; grouped nested calibration. Cost ratio is an experimental assumption. '
                          'Retrieval measurements use development-fitted priors, not held-out estimates.\n\n```json\n' + json.dumps(policy, indent=2) + '\n```\n')
    policy = load_policy()
    TicketClassifier.load()
    R = Retriever(load_docs(), policy, use_dense=not args.no_dense and settings.dense_retrieval_enabled)
    print(f'Bootstrap ready: {len(R.docs)} documents, {len(R.chunks)} chunks, threshold {policy["confidence_threshold"]}, '
          f'dense={R.collection is not None}. {R.dense_error}')


if __name__ == '__main__':
    main()
