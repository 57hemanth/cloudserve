"""Package the local capstone without environments, credentials or fabricated project history."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from src.config import ROOT


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,default=ROOT.parent/'CloudServe_Capstone_Submission_Draft.zip')
    args=ap.parse_args()
    submission=ROOT/'submission'
    code_zip=submission/'04_Source_Code/cloudserve-support.zip'
    ignored={'.git','.venv','.vercel','.vercel-venv','.deployment','storage','__pycache__','.pytest_cache','submission','.env','.monitoring-token'}
    def ignore(directory, names):
        omitted = set(names) & ignored
        omitted.update(name for name in names if name.startswith('.env.') and name!='.env.example')
        if Path(directory) == ROOT/'evaluation':
            omitted.add('results')
        return omitted
    with tempfile.TemporaryDirectory(prefix='cloudserve-package-') as tmp:
        snapshot=Path(tmp)/'cloudserve-support'
        shutil.copytree(ROOT,snapshot,ignore=ignore)
        # The source archive has one honest local snapshot commit, enabling an actual clean clone.
        # It is explicitly NOT presented as three weeks of historical work.
        commands=[['git','init','-b','main'],['git','add','.'],
                  ['git','-c','user.name=Capstone AI-assisted build','-c','user.email=capstone@example.invalid',
                   'commit','-m','Snapshot completed local capstone implementation; AI assistance disclosed']]
        for cmd in commands:
            subprocess.run(cmd,cwd=snapshot,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=snapshot,text=True).strip()
        with ZipFile(code_zip,'w',ZIP_DEFLATED) as z:
            for p in sorted(snapshot.rglob('*')):
                if p.is_file():z.write(p,Path('cloudserve-support')/p.relative_to(snapshot))
    (submission/'04_Source_Code/Snapshot_Provenance.txt').write_text(
        'One current local snapshot commit enables cloning the source archive. No prior three-week history was supplied or manufactured.\n'
        f'Commit: {revision}\nPackaging does not modify the original checkout or its Git history.\n')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,'w',ZIP_DEFLATED) as z:
        for p in sorted(submission.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(submission))
    print(f'Source snapshot: {revision}\nDraft submission archive: {args.output}')


if __name__=='__main__':main()
