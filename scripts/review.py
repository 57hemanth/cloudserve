"""FR-05/NFR-02: provision private reviewer credentials and summarize real submitted judgments."""
import argparse
import json
from pathlib import Path
from src.config import settings
from src.decision_log import DecisionStore
from src.reviews import ReviewStore


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest='command',required=True)
    p=sub.add_parser('provision');p.add_argument('--reviewer',required=True);p.add_argument('--token-file',type=Path,required=True)
    p=sub.add_parser('summary');p.add_argument('--run-id',required=True);p.add_argument('--output',type=Path)
    args=ap.parse_args();DecisionStore(settings.decision_db,settings.database_url);store=ReviewStore(settings.decision_db,settings.database_url)
    if args.command=='provision':
        store.provision(args.reviewer,args.token_file)
        print(f'Reviewer account created: {args.reviewer}. Private token file: {args.token_file}. No reviews or scores were generated.')
    else:
        text=json.dumps(store.summary(args.run_id),indent=2)+'\n'
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text)
        print(text)


if __name__=='__main__':main()
