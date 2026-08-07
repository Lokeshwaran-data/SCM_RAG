import os
import json
import glob
import numpy as np

EMBED_DIR = "embeddings"
OUT_DIR = "vector_db/npz"
os.makedirs(OUT_DIR, exist_ok=True)

ndjson_files = glob.glob(os.path.join(EMBED_DIR, "*.ndjson"))
if not ndjson_files:
    print("No NDJSON embedding files found in embeddings/")
    raise SystemExit(1)

for path in ndjson_files:
    name = os.path.splitext(os.path.basename(path))[0]
    ids = []
    docs = []
    metadatas = []
    embeddings = []
    with open(path, "r", encoding="utf8") as f:
        for i, line in enumerate(f):
            obj = json.loads(line)
            emb = obj.get("embedding")
            if emb is None:
                continue
            ids.append(f"{name}_{i:06d}")
            docs.append(obj.get("content", ""))
            metadatas.append(obj.get("metadata", {}))
            embeddings.append(emb)
    if not embeddings:
        print(f"No embeddings in {path}, skipping")
        continue
    arr = np.array(embeddings, dtype=np.float32)
    out_path = os.path.join(OUT_DIR, f"{name}.npz")
    # Save arrays and JSON metadata as string
    np.savez_compressed(out_path, embeddings=arr, ids=np.array(ids), docs=np.array(docs, dtype=object), metadatas=np.array([json.dumps(m) for m in metadatas], dtype=object))
    print(f"Wrote {arr.shape[0]} vectors to {out_path}")
