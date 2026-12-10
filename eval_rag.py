from llama_index.core.evaluation import FaithfulnessEvaluator, RelevancyEvaluator
from local_llm import build_local_llm
judge_llm = build_local_llm()     # local model instead of the HF API
from query import query_engine

faithfulness = FaithfulnessEvaluator(llm=judge_llm)
relevancy = RelevancyEvaluator(llm=judge_llm)

QUESTIONS = [
    "What is the unit cost and primary supplier of SKU-202?",
    "How reliable is Automation Hub on deliveries?",
    "Who must approve a purchase order of 12,000 EGP?",
    "What should we do if a critical item has no backup supplier?",
    "Where should I order SKU-204 from, and who must approve it?",
]

rows = []
for q in QUESTIONS:
    response = query_engine.query(q)
    f = faithfulness.evaluate_response(query=q, response=response)
    r = relevancy.evaluate_response(query=q, response=response)
    rows.append((q, f.passing, r.passing))
    print(f"\nQ: {q}\nA: {response}")
    print("Sources:", sorted({n.node.metadata['file_name'] for n in response.source_nodes}))
    print("Faithful:", f.passing, "| Relevant:", r.passing)
    print("Feedback:", (f.feedback or "")[:200])

print("\n" + "=" * 70)
print(f"{'Question':65} Faith  Relev")
for q, f, r in rows:
    print(f"{q[:63]:65} {str(f):6} {str(r):6}")
