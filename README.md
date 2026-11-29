%%writefile README.md
# Factory Inventory & Procurement Assistant (RAG & Multi-Agent System)

An intelligent inventory management and procurement assistant built with **LlamaIndex**, **ChromaDB**, and **Qwen2.5**. The system combines Retrieval-Augmented Generation (RAG), deterministic Python tools, event-driven workflows, and stateful multi-agent orchestration to monitor stock levels, evaluate supplier reliability, enforce purchasing policies, and automate replenishment decisions.

---

## 📋 Project Architecture & Files

* **`inventory_data.py`**: Contains the core structured dictionaries for `INVENTORY` (10 factory SKUs, stock levels, reorder thresholds, safety buffers, criticality, unit costs, and lead times) and `SUPPLIERS` (contact emails and on-time delivery percentages).
* **`generate_data.py` & `generate_data2.py`**: Generates six Markdown knowledge base documents inside the `data/` directory:
  * `inventory_supply.md`: Stock levels, supplier directory, and replenishment formulas.
  * `item_details.md`: Monthly consumption, target machinery, and maintenance schedules.
  * `purchasing_policy.md`: Approval hierarchies, quotation rules, urgent order premiums, and supplier selection logic.
  * `supplier_performance.md`: 6-month delivery reliability, average delays, and quality rejection rates.
  * `emergency_procedures.md`: Protocols for safety buffer breaches, zero-stock events, and single-source critical items.
  * `purchase_history.md`: Historical order logs comparing promised vs. actual delivery times.
* **`ingest.py`**: Chunks the Markdown files (`chunk_size=256`, `chunk_overlap=20`), generates embeddings using `BAAI/bge-small-en-v1.5`, attaches document metadata (`file_name`, `doc_type`), and persists vectors into a local **ChromaDB** collection (`./chroma_db`).
* **`local_llm.py`**: Configures a local HuggingFace LLM instance (`Qwen/Qwen2.5-3B-Instruct`) using PyTorch FP16 for offline inference and RAG evaluation.
* **`query.py`**: Sets up the ChromaDB retriever and LlamaIndex `tree_summarize` query engine (`similarity_top_k=5`) to answer policy and supplier questions.
* **`tools_and_rag.py`**: Wraps Python inventory functions (`list_items_below_min`, `calculate_reorder`) and the RAG query engine (`inventory_knowledge_base`) into LlamaIndex tools alongside the assistant's system prompt.
* **`simple_workflow.py`**: Implements an event-driven `ReplenishmentWorkflow` that automatically detects low stock, switches critical items to backup suppliers during month-end peaks or poor primary reliability (within a 10% cost premium cap), retrieves supplier context, and drafts a final order report.
* **`multi_agent_state.py`**: Orchestrates a stateful `AgentWorkflow` powered by `Qwen/Qwen2.5-7B-Instruct` via HuggingFace Inference API, coordinating specialized `ReActAgent` workers (`coordinator`, `list_agent`, `reorder_agent`, `knowledge_agent`) with shared context state.
* **`eval_rag.py`**: Evaluates RAG response quality across 5 benchmark questions using LlamaIndex's `FaithfulnessEvaluator` and `RelevancyEvaluator`.

---

## Setup & Installation

1. **Install Dependencies:**
   ```bash
   pip install -q llama-index llama-index-vector-stores-chroma llama-index-embeddings-huggingface \
       llama-index-llms-huggingface llama-index-llms-huggingface-api chromadb sentence-transformers accelerate



import os
os.environ["HF_TOKEN"] = "your_huggingface_token_here"
python generate_data.py
python generate_data2.py
python query.py
python simple_workflow.py
python multi_agent_state.py
python eval_rag.py
