import chromadb
from llama_index.core import VectorStoreIndex, Settings
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore
from local_llm import llm

TOP_K = 5

Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
Settings.llm = llm

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("inventory_supply")
vector_store = ChromaVectorStore(chroma_collection=collection)
index = VectorStoreIndex.from_vector_store(vector_store)

retriever = index.as_retriever(similarity_top_k=TOP_K)
query_engine = index.as_query_engine(llm=llm, similarity_top_k=TOP_K, response_mode="tree_summarize")


def test_retriever(question: str):
    print(f"\n{'='*70}\nQUESTION: {question}\n{'='*70}")
    for i, node in enumerate(retriever.retrieve(question), 1):
        meta = node.node.metadata
        print(f"[{i}] score={node.score:.3f} | {meta['doc_type']} | {meta['file_name']}")
        print("    ", node.node.get_content()[:200].replace("\n", " "))


def test_engine(question: str):
    response = query_engine.query(question)
    print(f"\nANSWER:\n{response}")
    print("SOURCES:", [(n.node.metadata["file_name"], round(n.score, 3)) for n in response.source_nodes])


if __name__ == "__main__":
    q = "What is the unit cost and primary supplier of SKU-202?"
    test_retriever(q)
    test_engine(q)
