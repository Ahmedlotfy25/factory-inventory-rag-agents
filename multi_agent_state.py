import os
import asyncio
from llama_index.core.workflow import Context
from llama_index.core.agent.workflow import ReActAgent, AgentWorkflow
from llama_index.llms.huggingface_api import HuggingFaceInferenceAPI

from inventory_data import INVENTORY
from query import query_engine

llm = HuggingFaceInferenceAPI(
    model_name="Qwen/Qwen2.5-7B-Instruct",
    token=os.environ["HF_TOKEN"],
    temperature=0.1,
)


async def list_items_below_min(ctx: Context) -> str:
    """Useful for listing inventory items whose stock is below the minimum reorder level."""
    cur_state = await ctx.store.get("state")
    cur_state["num_fn_calls"] += 1
    items = {sku: d for sku, d in INVENTORY.items() if d["stock"] < d["min_level"]}
    cur_state["items_below_min"] = list(items.keys())
    await ctx.store.set("state", cur_state)
    return "\n".join(f"{sku} ({d['name']}): stock {d['stock']}, min {d['min_level']}, {d['criticality']}"
                     for sku, d in items.items())


async def calculate_reorder(ctx: Context, sku: str) -> str:
    """Useful for calculating the order quantity and estimated cost for one SKU, e.g. SKU-204."""
    cur_state = await ctx.store.get("state")
    cur_state["num_fn_calls"] += 1
    sku = sku.upper()
    d = INVENTORY.get(sku)
    if d is None:
        return f"Unknown SKU: {sku}"
    if d["stock"] >= d["min_level"]:
        return f"{sku}: stock is not below minimum level, no order needed."
    qty = (d["min_level"] - d["stock"]) + d["buffer"]
    cost = qty * d["unit_cost"]
    cur_state["reorders"][sku] = {"qty": qty, "cost": cost, "supplier": d["primary_supplier"]}
    await ctx.store.set("state", cur_state)
    return f"{sku}: order {qty} units from {d['primary_supplier']}, estimated cost {cost} EGP"


async def inventory_knowledge_base(ctx: Context, question: str) -> str:
    """Useful for questions about suppliers, delivery delays, supplier performance, purchasing policy,
    approval limits, item criticality, machines and emergency procedures."""
    cur_state = await ctx.store.get("state")
    cur_state["num_fn_calls"] += 1
    response = await query_engine.aquery(question)
    cur_state["knowledge_answers"].append({"question": question, "answer": str(response)})
    await ctx.store.set("state", cur_state)
    return str(response)


list_agent = ReActAgent(
    name="list_agent",
    description="Finds which inventory items are below their minimum reorder level",
    system_prompt="A helpful assistant that uses a tool to list items below minimum stock.",
    tools=[list_items_below_min], llm=llm,
)
reorder_agent = ReActAgent(
    name="reorder_agent",
    description="Calculates order quantity, supplier and estimated cost for one specific SKU",
    system_prompt="A helpful assistant that uses a tool to calculate reorder quantity and cost. Never calculate numbers yourself.",
    tools=[calculate_reorder], llm=llm,
)
knowledge_agent = ReActAgent(
    name="knowledge_agent",
    description="Answers questions about suppliers, delays, purchasing policy, approval limits, criticality and emergency procedures",
    system_prompt="A helpful assistant that answers only from the knowledge base tool. If not found, say you don't know.",
    tools=[inventory_knowledge_base], llm=llm,
)
coordinator = ReActAgent(
    name="coordinator",
    description="Receives the user question, decides which agent should handle it, and writes the final answer",
    system_prompt=(
        "You are the coordinator of a factory inventory assistant. Today is November 27, 2026 (end of month). "
        "Hand off to list_agent for items below minimum, reorder_agent for quantity and cost of one SKU, "
        "knowledge_agent for suppliers, delays, policies, approvals and emergencies. "
        "Use the fewest agents needed. If the question is not about the factory, say it is out of scope. "
        "Combine the results into a brief final answer. Do not invent data."
    ),
    tools=[], llm=llm,
)

workflow = AgentWorkflow(
    agents=[coordinator, list_agent, reorder_agent, knowledge_agent],
    root_agent="coordinator",
    initial_state={"num_fn_calls": 0, "items_below_min": [], "reorders": {}, "knowledge_answers": []},
    state_prompt="Current state: {state}. User message: {msg}",
)


async def ask(question: str):
    print(f"\n{'='*70}\nQUESTION: {question}\n{'='*70}")
    ctx = Context(workflow)
    response = await workflow.run(user_msg=question, ctx=ctx)
    print("ANSWER:", response)
    state = await ctx.store.get("state")
    print("Function calls:", state["num_fn_calls"], "| Items below min:", state["items_below_min"])


async def main():
    for q in ["Which items are below minimum?",
              "How much SKU-204 should I order?",
              "Who approves a 12,000 EGP order?",
              "Which critical items need restocking, where should I order SKU-204 from, and who must approve it?",
              "What's the weather today?"]:
        await ask(q)

if __name__ == "__main__":
    asyncio.run(main())
