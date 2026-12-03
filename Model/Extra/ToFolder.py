
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from pathlib import Path

# Specify the folder where the model files will be stored
MODEL_DIR = Path(__file__).parent / "multilingual-MiniLM-L12-v2"

print("Downloading/loading multilingual MiniLM...")

with tqdm(total=1, desc="Loading model", unit="model") as pbar:
    model = SentenceTransformer(
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    pbar.update(1)

# Save all required model files into the specified folder
model.save_pretrained(str(MODEL_DIR))

print(f"Model saved to: {MODEL_DIR.resolve()}")
print("Model loaded successfully!")
print("Embedding dimensions:", model.get_sentence_embedding_dimension())
