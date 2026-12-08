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


import json
from datetime import datetime
from llama_index.core.tools import FunctionTool

DRAFTS_FILE = Path("po_drafts.json")


def check_approval_authority(estimated_cost: float) -> str:
    rules_info = query_engine.query(
        f"What is the purchasing policy, approval limit, and authorized approver for an order costing {estimated_cost}?"
    )
    return f"Estimated Cost: {estimated_cost}\nPolicy & Approval Reference:\n{rules_info}"


def assess_supplier_and_machine_risk(sku: str) -> str:
    sku_u = sku.upper()
    item = INVENTORY.get(sku_u)
    if not item:
        return f"SKU '{sku_u}' not found in INVENTORY."
    risk_info = query_engine.query(
        f"For SKU {sku_u} ({item.get('name', '')}), what are the supplier delivery delays, supplier performance, affected machines, and emergency procedures?"
    )
    return (
        f"SKU: {sku_u} | Name: {item.get('name')} | Stock: {item.get('stock')} | "
        f"Min Level: {item.get('min_level')} | Criticality: {item.get('criticality')}\n"
        f"Supplier & Machine Risk Details:\n{risk_info}"
    )


def create_purchase_order_draft(
    sku: str,
    quantity: int,
    estimated_cost: float,
    supplier: str,
    approver: str,
) -> str:
    drafts = []
    if DRAFTS_FILE.exists():
        try:
            drafts = json.loads(DRAFTS_FILE.read_text(encoding="utf-8"))
        except Exception:
            drafts = []
    draft = {
        "draft_id": f"PO-{len(drafts) + 1:04d}",
        "created_at": datetime.now().isoformat(),
        "sku": sku.upper(),
        "quantity": quantity,
        "estimated_cost": estimated_cost,
        "supplier": supplier,
        "approver": approver,
        "status": "PENDING_APPROVAL",
    }
    drafts.append(draft)
    DRAFTS_FILE.write_text(json.dumps(drafts, indent=2, ensure_ascii=False), encoding="utf-8")
    return f"Saved purchase order draft successfully: {json.dumps(draft, ensure_ascii=False)}"


approval_tool = FunctionTool.from_defaults(
    check_approval_authority,
    name="check_approval_authority",
    description="Check approval limits and authorized approver for an estimated order cost.",
)

risk_tool = FunctionTool.from_defaults(
    assess_supplier_and_machine_risk,
    name="assess_supplier_and_machine_risk",
    description="Assess supplier delivery delays, supplier performance, affected machines, and emergency procedures for a SKU.",
)

draft_po_tool = FunctionTool.from_defaults(
    create_purchase_order_draft,
    name="create_purchase_order_draft",
    description="Create and save a pending purchase order draft.",
)

MULTI_AGENT_ORCHESTRATOR_PROMPT = (
    "You are the central Multi-Agent Orchestrator for a factory inventory and procurement system. "
    "Today's date is December 8, 2026. "
    "Coordinate InventoryAgent, KnowledgeAgent, PolicyApprovalAgent, RiskAgent, and ProcurementDraftAgent "
    "accurately without inventing numbers, suppliers, SKUs, or approval rules."
)
