from sentence_transformers import SentenceTransformer
import chromadb

# load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# sample query text
query_text = "Find suppliers of dairy packaging near Chennai"

# compute embedding
query_emb = model.encode([query_text], convert_to_numpy=True)[0].tolist()

# connect to chroma and query
client = chromadb.Client()
# ensure collection exists; if not, create and ingest from NPZ files
try:
    collection = client.get_collection("freshmart")
except Exception:
    print("Collection 'freshmart' not found — creating and ingesting from vector_db/npz...")
    collection = client.create_collection("freshmart")
    # ingest NPZ files
    import glob, os, numpy as np, json
    NPZ_DIR = "vector_db/npz"
    npz_files = glob.glob(os.path.join(NPZ_DIR, "*.npz"))
    batch_size = 500
    for path in npz_files:
        name = os.path.splitext(os.path.basename(path))[0]
        arr = np.load(path, allow_pickle=True)
        ids = arr["ids"].tolist()
        docs = arr["docs"].tolist()
        metadatas_raw = arr["metadatas"].tolist()
        metadatas = [json.loads(m) if isinstance(m, (str, bytes)) and m else {} for m in metadatas_raw]
        embeddings = arr["embeddings"].tolist()
        for md in metadatas:
            md.setdefault("dataset", name)
        for i in range(0, len(ids), batch_size):
            j = min(i + batch_size, len(ids))
            collection.add(ids=ids[i:j], embeddings=embeddings[i:j], metadatas=metadatas[i:j], documents=docs[i:j])
    print("Ingested NPZ files into 'freshmart'")

results = collection.query(query_embeddings=[query_emb], n_results=5, include=["documents","metadatas","distances"]) 

print("Query:", query_text)
for i, (doc, meta, dist) in enumerate(zip(results.get('documents', [])[0], results.get('metadatas', [])[0], results.get('distances', [])[0])):
    print(f"\nRank {i+1} — distance={dist}")
    print("Metadata:", meta)
    print("Document snippet:", (doc or '')[:300])
