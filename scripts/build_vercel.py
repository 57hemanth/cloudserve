"""Build platform-local classifier and immutable dense assets, with no model API or database calls."""
import hashlib
import json
import shutil
import tarfile
import tempfile
from pathlib import Path
import httpx
import numpy as np
from src.config import ROOT,load_policy
from src.classify import TicketClassifier
from src.ingest import normalise
from src.readonly_dense import MiniLM
from src.retrieve import Retriever,load_docs

MODEL_URL='https://chroma-onnx-models.s3.amazonaws.com/all-MiniLM-L6-v2/onnx.tar.gz'
MODEL_SHA256='913d7300ceae3b2dbc2c50d1de4baacab4be7b9380491c27fab7418616a16ec3'


def main():
    target=ROOT/'.deployment';dense=target/'dense';dense.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='cloudserve-embedding-build-') as temp:
        archive=Path(temp)/'onnx.tar.gz'
        with httpx.stream('GET',MODEL_URL,timeout=120,follow_redirects=True) as response:
            response.raise_for_status()
            with archive.open('wb') as output:
                for chunk in response.iter_bytes():output.write(chunk)
        if hashlib.sha256(archive.read_bytes()).hexdigest()!=MODEL_SHA256:
            raise RuntimeError('Embedding model checksum does not match the pinned upstream archive')
        with tarfile.open(archive) as source:
            for name in ['model.onnx','tokenizer.json']:
                with source.extractfile('onnx/'+name) as data,(dense/name).open('wb') as output:
                    shutil.copyfileobj(data,output)
    raw=json.loads((ROOT/'data/development_tickets.json').read_text())
    classifier=TicketClassifier.train([normalise(row,i) for i,row in enumerate(raw)],
                                    [row['labels']['intent'] for row in raw],[row['labels']['urgency'] for row in raw])
    classifier.save(target/'models')
    retriever=Retriever(load_docs(),load_policy(),use_dense=False)
    vectors=MiniLM(dense).encode([chunk.embed_text for chunk in retriever.chunks])
    np.save(dense/'vectors.npy',vectors,allow_pickle=False)
    (dense/'index.json').write_text(json.dumps({'corpus_hash':retriever._corpus_hash(),
                                             'ids':[chunk.chunk_id for chunk in retriever.chunks],
                                             'model_archive_sha256':MODEL_SHA256}))
    print('Built classifier from 500 development tickets and immutable dense index:',len(retriever.chunks),'chunks')


if __name__=='__main__':main()
