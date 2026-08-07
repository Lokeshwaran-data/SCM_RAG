import os
import glob
import numpy as np
import json

import chromadb

NPZ_DIR = "vector_db/npz"

client = chromadb.Client()
COLLECTION_NAME = "freshmart"

# remove existing collection if present
try:
    existing = client.get_collection(COLLECTION_NAME)
    print(f"Collection '{COLLECTION_NAME}' exists, deleting")
    client.delete_collection(COLLECTION_NAME)
except Exception:
    pass

collection = client.create_collection(COLLECTION_NAME)
print(f"Created collection: {COLLECTION_NAME}")

npz_files = glob.glob(os.path.join(NPZ_DIR, "*.npz"))
if not npz_files:
    print("No npz files found in vector_db/npz. Run export_vectors_npz.py first.")
    raise SystemExit(1)

batch_size = 500

for path in npz_files:
    name = os.path.splitext(os.path.basename(path))[0]
    print(f"Ingesting {name} from {path}")
    arr = np.load(path, allow_pickle=True)
    ids = arr["ids"].tolist()
    docs = arr["docs"].tolist()
    metadatas_raw = arr["metadatas"].tolist()
    metadatas = [json.loads(m) if isinstance(m, (str, bytes)) and m else {} for m in metadatas_raw]
    embeddings = arr["embeddings"].tolist()

    # add dataset tag to metadata
    for md in metadatas:
        md.setdefault("dataset", name)

    # upsert in batches
    for i in range(0, len(ids), batch_size):
        j = min(i + batch_size, len(ids))
        batch_ids = ids[i:j]
        batch_emb = embeddings[i:j]
        batch_meta = metadatas[i:j]
        batch_docs = docs[i:j]
        try:
            collection.upsert(ids=batch_ids, embeddings=batch_emb, metadatas=batch_meta, documents=batch_docs)
        except Exception:
            # fallback to add
            collection.add(ids=batch_ids, embeddings=batch_emb, metadatas=batch_meta, documents=batch_docs)
    print(f"Ingested {len(ids)} vectors from {name}")

# persist if supported
try:
    client.persist()
    print("Persisted Chroma client")
except Exception:
    print("Client persist not supported or not needed")

print("All done. Collection 'freshmart' ready.")
