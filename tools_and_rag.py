from llama_index.core.tools import FunctionTool, QueryEngineTool
from inventory_data import INVENTORY
from query import query_engine


def list_items_below_min() -> str:
    """Useful for listing inventory items whose stock is below the minimum reorder level."""
    items = [f"{sku} ({d['name']}): stock {d['stock']}, min {d['min_level']}, {d['criticality']}"
             for sku, d in INVENTORY.items() if d["stock"] < d["min_level"]]
    return "\n".join(items)


def calculate_reorder(sku: str) -> str:
    """Useful for calculating the order quantity and estimated cost for one SKU, e.g. SKU-204."""
    d = INVENTORY.get(sku.upper())
    if d is None:
        return f"Unknown SKU: {sku}"
    if d["stock"] >= d["min_level"]:
        return f"{sku}: stock is not below minimum level, no order needed."
    qty = (d["min_level"] - d["stock"]) + d["buffer"]
    cost = qty * d["unit_cost"]
    return f"{sku}: order {qty} units from {d['primary_supplier']}, estimated cost {cost} EGP"


list_tool = FunctionTool.from_defaults(
    list_items_below_min,
    name="list_items_below_min",
    description="Useful for listing inventory items whose stock is below the minimum reorder level.",
)

reorder_tool = FunctionTool.from_defaults(
    calculate_reorder,
    name="calculate_reorder",
    description="Useful for calculating the order quantity and estimated cost for one SKU, e.g. SKU-204.",
)

rag_tool = QueryEngineTool.from_defaults(
    query_engine=query_engine,
    name="inventory_knowledge_base",
    description=(
        "Useful for answering questions about suppliers, purchasing policy, approval limits, "
        "supplier performance, delivery delays, item criticality, machines and emergency procedures."
    ),
)

SYSTEM_PROMPT = """You are an inventory and procurement assistant for a factory.
Today's date is November 27, 2026 (end of month).

Before answering any question:
1. Look at the available data first: use list_items_below_min and calculate_reorder for stock
   levels, order quantities and costs. Never calculate numbers yourself.
2. Use inventory_knowledge_base for suppliers, delays, approval limits, policies, item criticality
   and emergency procedures. Never answer these from memory.
3. For complex questions, use more than one tool and combine the results.
4. Try to answer the question using the data. If the information is not found, say you don't know.
   Do not invent data.
5. Answer in English, briefly, and mention the supplier, quantity, cost and approver you used.
"""
