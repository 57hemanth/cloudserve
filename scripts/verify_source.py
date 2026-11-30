"""NFR-01: offline syntax and accidental-credential check over distributable source."""
import ast
import re
from pathlib import Path
from src.config import ROOT


def main():
    secret = re.compile(r'\b(?:sk-[A-Za-z0-9]{24,}|gsk_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16})\b')
    files = [p for p in ROOT.rglob('*') if p.is_file() and p.suffix in {'.py','.md','.toml','.yaml','.yml','.json','.html','.txt','.lock'}
             and not any(x in p.parts for x in {'.git','.venv','.vercel','.vercel-venv','.deployment','storage','results','__pycache__','submission'})]
    for p in files:
        text = p.read_text()
        if p.suffix == '.py':ast.parse(text, filename=str(p))
        if secret.search(text):raise RuntimeError(f'Possible credential in {p.relative_to(ROOT)}')
    print(f'Checked syntax and credential patterns across {len(files)} source files')


if __name__ == '__main__':main()
