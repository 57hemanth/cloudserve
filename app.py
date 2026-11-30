"""Vercel entrypoint. Durable state is mandatory and all mutable scratch stays under /tmp."""
import os
from dataclasses import replace
from pathlib import Path
from src.config import ROOT,settings
from src.api import create_app

if os.getenv('VERCEL') and (not settings.database_url or not settings.admin_token):
    raise RuntimeError('Vercel requires DATABASE_URL and ADMIN_TOKEN; refusing an unprotected or ephemeral deployment')

scratch=Path('/tmp/cloudserve')
config=replace(settings,storage_dir=scratch,chroma_path=scratch/'unused-chroma',
               decision_db=scratch/'unused-decisions.db',llm_cache_db=scratch/'provider-cache.db',
               llm_cache_enabled=False,model_dir=ROOT/'.deployment/models',
               readonly_dense_path=ROOT/'.deployment/dense',dense_retrieval_enabled=True,
               kill_switch_file=scratch/'unused-kill-switch')
app=create_app(config)
