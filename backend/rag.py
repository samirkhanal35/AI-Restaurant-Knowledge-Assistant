import os
import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# -----------------------------
# 1️⃣ Load CSV data
# -----------------------------
menu_df = pd.read_csv("data/menu.csv")
inventory_df = pd.read_csv("data/inventory.csv")

all_texts = []
sources = []

# -----------------------------
# Menu CSV: combine Dish + Ingredients
# -----------------------------
for idx, row in menu_df.iterrows():
    dish = str(row.get('Dish', '')).strip()
    ingredients = str(row.get('Ingredients', '')).strip()
    if dish or ingredients:
        text = dish + " | Ingredients: " + ingredients
        all_texts.append(text.lower())
        sources.append('menu')

# -----------------------------
# Inventory CSV: combine Item + Description
# -----------------------------
for idx, row in inventory_df.iterrows():
    item = str(row.get('Item', '')).strip()
    desc = str(row.get('Description', '')).strip()
    if item or desc:
        text = item + " | Description: " + desc
        all_texts.append(text.lower())
        sources.append('inventory')

# -----------------------------
# SOPs and text folders
# -----------------------------


def chunk_text(text, chunk_size=150):
    words = text.split()
    return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]


for folder in ['SOPs', 'text']:
    folder_path = os.path.join("data", folder)
    if os.path.exists(folder_path):
        for filename in os.listdir(folder_path):
            if filename.endswith(".txt"):
                with open(os.path.join(folder_path, filename), 'r', encoding='utf-8') as f:
                    text = f.read()
                    chunks = chunk_text(text, chunk_size=150)
                    all_texts.extend([c.lower() for c in chunks])
                    sources.extend([folder] * len(chunks))

# -----------------------------
# 2️⃣ Create embeddings + FAISS index
# -----------------------------
model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(all_texts, convert_to_numpy=True)

index = faiss.IndexFlatL2(embeddings.shape[1])
index.add(embeddings)

# -----------------------------
# 3️⃣ Retrieval function
# -----------------------------


def retrieve_answer(query: str, top_k: int = 5, source_priority=None):
    query_emb = model.encode([query.lower()], convert_to_numpy=True)
    D, I = index.search(query_emb, top_k * 3)  # overfetch for filtering

    results = []
    for idx in I[0]:
        src = sources[idx]
        text = all_texts[idx]
        if source_priority:
            if src in source_priority:
                results.append(text)
        else:
            results.append(text)
        if len(results) >= top_k:
            break

    return results
