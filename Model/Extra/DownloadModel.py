
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

print("Loading multilingual MiniLM model...")

with tqdm(total=1, desc="Loading model", unit="model") as pbar:
    model = SentenceTransformer(
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    pbar.update(1)

print("Model loaded successfully!")
print("Embedding dimensions:", model.get_sentence_embedding_dimension())
