"""الـ 6 sub-agents. كل واحد: ReActAgent باسم + وصف قصير + أدوات قليلة."""
from llama_index.core.agent.workflow import ReActAgent
from local_llm import llm
from tools import (
    search_documents, get_item_info, list_restock_items, check_urgency,
    calc_order_quantity, calc_order_cost, get_supplier_info, calc_price_premium,
    get_approval_level, get_purchase_history, calc_days_of_cover, draft_email,
)

BACK = ["boss_agent"]  # كل sub-agent يقدر يرجّع الشغل للبوس لو محتاج خطوة تانية

monitor_agent = ReActAgent(
    name="monitor_agent",
    description="Checks stock levels: which items need restock, urgency, days of cover.",
    system_prompt="You monitor factory inventory. Use your tools for every number. Be brief.",
    tools=[get_item_info, list_restock_items, check_urgency, calc_days_of_cover],
    can_handoff_to=BACK, llm=llm,
)

supplier_agent = ReActAgent(
    name="supplier_agent",
    description="Supplier reliability, on-time rate, quality, past deliveries; picks primary or backup supplier.",
    system_prompt=("You choose suppliers. Primary is preferred unless its on-time rate is below 80%. "
                   "Use your tools for every number. Be brief."),
    tools=[search_documents, get_supplier_info, calc_price_premium, get_purchase_history],
    can_handoff_to=BACK, llm=llm,
)

order_agent = ReActAgent(
    name="order_agent",
    description="Calculates order quantity and total cost for an item.",
    system_prompt="You plan orders. Always use the calc tools; never compute by yourself. Be brief.",
    tools=[get_item_info, calc_order_quantity, calc_order_cost],
    can_handoff_to=BACK, llm=llm,
)

policy_agent = ReActAgent(
    name="policy_agent",
    description="Purchasing policy: who approves an order, quotations, urgent-order price premium.",
    system_prompt="You apply the purchasing policy. Use your tools; do not guess policy. Be brief.",
    tools=[search_documents, calc_price_premium, get_approval_level],
    can_handoff_to=BACK, llm=llm,
)

emergency_agent = ReActAgent(
    name="emergency_agent",
    description="Emergency steps when a critical item hits its buffer or runs out.",
    system_prompt=("You handle critical-item emergencies. Check urgency first, then search the "
                   "emergency procedures. Be brief."),
    tools=[search_documents, check_urgency, calc_days_of_cover],
    can_handoff_to=BACK, llm=llm,
)

email_agent = ReActAgent(
    name="email_agent",
    description="Writes the purchase email to a supplier.",
    system_prompt="You write supplier emails. Use draft_email; ask for nothing already given. Be brief.",
    tools=[get_supplier_info, draft_email],
    can_handoff_to=BACK, llm=llm,
)

SUB_AGENTS = [monitor_agent, supplier_agent, order_agent, policy_agent, emergency_agent, email_agent]
