import os
import json
import glob

import chromadb
from chromadb.config import Settings

# Persistent directory for Chroma
PERSIST_DIR = "vector_db/chroma_db"
EMBED_DIR = "embeddings"

client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=PERSIST_DIR))

# For each ndjson file in embeddings/, create or get a collection and upsert vectors
ndjson_files = glob.glob(os.path.join(EMBED_DIR, "*.ndjson"))
if not ndjson_files:
    print("No NDJSON embedding files found in embeddings/")
    raise SystemExit(1)

for path in ndjson_files:
    name = os.path.splitext(os.path.basename(path))[0]
    print(f"Processing {name} -> {path}")

    # read documents
    ids = []
    embeddings = []
    metadatas = []
    documents = []

    with open(path, "r", encoding="utf8") as f:
        for i, line in enumerate(f):
            obj = json.loads(line)
            meta = obj.get("metadata", {})
            doc = obj.get("content", "")
            emb = obj.get("embedding")
            if emb is None:
                continue
            # Create a unique id
            uid = f"{name}_{i:06d}"
            ids.append(uid)
            embeddings.append(emb)
            metadatas.append(meta)
            documents.append(doc)

    if not ids:
        print(f"No vectors found for {name}, skipping")
        continue

    collection = None
    try:
        collection = client.get_collection(name)
    except Exception:
        collection = client.create_collection(name)

    # upsert in batches to avoid memory spikes
    batch_size = 1000
    for i in range(0, len(ids), batch_size):
        j = min(i + batch_size, len(ids))
        collection.upsert(
            ids=ids[i:j],
            embeddings=embeddings[i:j],
            metadatas=metadatas[i:j],
            documents=documents[i:j],
        )

# persist to disk
client.persist()
print("Completed building Chroma vector DB at:", PERSIST_DIR)
