from pathlib import Path
import chromadb
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

CHUNK_SIZE = 256
CHUNK_OVERLAP = 20

DOC_TYPES = {
    "inventory_supply.md": "item",
    "item_details.md": "item",
    "purchasing_policy.md": "policy",
    "supplier_performance.md": "supplier",
    "emergency_procedures.md": "emergency",
    "purchase_history.md": "history",
}

def add_metadata(file_path: str) -> dict:
    name = Path(file_path).name
    return {"file_name": name, "doc_type": DOC_TYPES.get(name, "other")}

Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
splitter = SentenceSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

documents = SimpleDirectoryReader(
    input_dir="data", required_exts=[".md"], file_metadata=add_metadata
).load_data()

client = chromadb.PersistentClient(path="./chroma_db")
try:
    client.delete_collection("inventory_supply")
except Exception:
    pass
collection = client.get_or_create_collection("inventory_supply")

vector_store = ChromaVectorStore(chroma_collection=collection)
storage_context = StorageContext.from_defaults(vector_store=vector_store)

VectorStoreIndex.from_documents(
    documents, storage_context=storage_context,
    transformations=[splitter], show_progress=True,
)
print("Documents:", len(documents), "| Chunks:", collection.count())
