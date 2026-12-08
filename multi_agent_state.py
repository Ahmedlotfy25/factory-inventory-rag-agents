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


import re
from llama_index.core import Settings
import tools_and_rag

def clean_tool_text(text: str) -> str:
    cleaned = re.split(r"\n?-{3,}.*|\n?Can you provide .*\n?and SKU-\d+\?.*", str(text), maxsplit=1)[0]
    lines = [
        line for line in cleaned.splitlines()
        if not line.strip().lower().startswith(("can you provide ", "which machines use ", "what are the emergency procedures ", "is sku-"))
    ]
    return "\n".join(lines).strip()

def build_grounded_report(sku: str = "SKU-204", estimated_cost: float = 9430.0) -> str:
    reorder_info = clean_tool_text(tools_and_rag.reorder_tool.fn(sku))
    approval_info = clean_tool_text(tools_and_rag.approval_tool.fn(estimated_cost))
    risk_info = clean_tool_text(tools_and_rag.risk_tool.fn(sku))
    prompt = (
        f"Write a concise, complete summary strictly for {sku} using ONLY the text below.\n"
        f"Do NOT invent numbers, suppliers, or SKUs. Finish every sentence completely.\n\n"
        f"[REORDER]\n{reorder_info}\n\n"
        f"[APPROVAL]\n{approval_info}\n\n"
        f"[RISK]\n{risk_info}"
    )
    try:
        resp = Settings.llm.complete(prompt, max_tokens=600)
    except TypeError:
        resp = Settings.llm.complete(prompt)
    return resp.text.strip()
