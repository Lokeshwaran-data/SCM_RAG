import glob
import json
import os

import chromadb
import numpy as np
import streamlit as st
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
NPZ_DIR = "vector_db/npz"
COLLECTION_NAME = "freshmart"
TOP_K = 5

@st.cache_resource
def load_model():
    return SentenceTransformer(MODEL_NAME)

@st.cache_resource
def get_chroma_collection():
    client = chromadb.Client()
    try:
        collection = client.get_collection(COLLECTION_NAME)
    except Exception:
        collection = client.create_collection(COLLECTION_NAME)
        ingest_npz_to_collection(collection)
    return collection

@st.cache_resource
def ingest_npz_to_collection(_collection):
    npz_files = glob.glob(os.path.join(NPZ_DIR, "*.npz"))
    if not npz_files:
        raise FileNotFoundError(f"No NPZ files found in {NPZ_DIR}. Run export_vectors_npz.py first.")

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
            _collection.add(
                ids=ids[i:j],
                embeddings=embeddings[i:j],
                metadatas=metadatas[i:j],
                documents=docs[i:j],
            )

    return _collection

@st.cache_data
def embed_query(text):
    model = load_model()
    return model.encode([text], convert_to_numpy=True)[0].tolist()

@st.cache_data
def search_collection(query_embedding, n_results=TOP_K):
    collection = get_chroma_collection()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )
    return results

st.title("FreshMart Enterprise Assistant")
st.write("Ask a supply chain question and get the most relevant FreshMart document matches.")

question = st.text_input("Ask a Supply Chain Question")

if st.button("Search"):
    if not question.strip():
        st.warning("Please enter a question before searching.")
    else:
        with st.spinner("Searching FreshMart..."):
            query_embedding = embed_query(question)
            results = search_collection(query_embedding)

        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        dists = results.get("distances", [[]])[0]

        if not docs:
            st.info("No relevant documents found.")
        else:
            st.success(f"Found {len(docs)} relevant documents")
            for idx, (doc, meta, dist) in enumerate(zip(docs, metas, dists), start=1):
                st.markdown(f"### Result {idx} — distance {dist:.4f}")
                st.markdown(f"**Metadata:** {meta}")
                st.write(doc)
