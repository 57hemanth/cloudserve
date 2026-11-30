"""Read-only MiniLM cosine search for the small bundled corpus; no writable Chroma index."""
import json
from pathlib import Path
import numpy as np


class MiniLM:
    def __init__(self, directory: Path):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        self.tokenizer=Tokenizer.from_file(str(directory/'tokenizer.json'))
        self.tokenizer.enable_truncation(max_length=256)
        self.tokenizer.enable_padding(pad_id=0,pad_token='[PAD]',length=256)
        options=ort.SessionOptions()
        options.intra_op_num_threads=1
        options.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(directory/'model.onnx'),sess_options=options,providers=['CPUExecutionProvider'])

    def encode(self,texts):
        batches=[]
        for start in range(0,len(texts),16):
            tokens=self.tokenizer.encode_batch(texts[start:start+16])
            ids=np.asarray([t.ids for t in tokens],dtype=np.int64)
            mask=np.asarray([t.attention_mask for t in tokens],dtype=np.int64)
            hidden=self.session.run(None,{'input_ids':ids,'attention_mask':mask,'token_type_ids':np.zeros_like(ids)})[0]
            weights=mask[:,:,None]
            vectors=(hidden*weights).sum(axis=1)/np.maximum(weights.sum(axis=1),1e-9)
            vectors=vectors/np.maximum(np.linalg.norm(vectors,axis=1,keepdims=True),1e-12)
            batches.append(vectors.astype(np.float32))
        return np.concatenate(batches)


class ReadOnlyCollection:
    def __init__(self,directory: Path,chunks,corpus_hash):
        manifest=json.loads((directory/'index.json').read_text())
        if manifest['corpus_hash']!=corpus_hash or manifest['ids']!=[c.chunk_id for c in chunks]:
            raise ValueError('Bundled dense index does not match the current corpus')
        self.ids=manifest['ids']
        self.vectors=np.load(directory/'vectors.npy',allow_pickle=False)
        if self.vectors.shape!=(len(self.ids),384):raise ValueError('Invalid bundled dense vector shape')
        self.encoder=MiniLM(directory)

    def query(self,query_texts,n_results):
        similarities=self.encoder.encode(query_texts)@self.vectors.T
        orders=np.argsort(-similarities,axis=1,kind='stable')[:,:n_results]
        return {'ids':[[self.ids[i] for i in order] for order in orders],
                'distances':[[float(1-row[i]) for i in order] for row,order in zip(similarities,orders)]}
