import re
from llama_index.core import Settings
from llama_index.core.agent.workflow import AgentWorkflow, ReActAgent
import tools_and_rag


def _get_llm():
    llm = globals().get("llm", Settings.llm)
    if hasattr(llm, "generate_kwargs") and isinstance(llm.generate_kwargs, dict):
        llm.generate_kwargs["do_sample"] = False
        llm.generate_kwargs["temperature"] = 0.0
        llm.generate_kwargs["repetition_penalty"] = 1.15
    if hasattr(llm, "temperature"):
        try:
            setattr(llm, "temperature", 0.0)
        except Exception:
            pass
    return llm


_active_llm = _get_llm()

InventoryAgent = ReActAgent(
    name="InventoryAgent",
    description="Checks stock levels below minimum and calculates reorder quantities and estimated costs.",
    system_prompt=(
        "You are InventoryAgent. Use only inventory tools to report stock levels, "
        "minimum thresholds, reorder quantities, and estimated costs accurately."
    ),
    tools=[t for t in [getattr(tools_and_rag, "list_tool", None), getattr(tools_and_rag, "reorder_tool", None)] if t is not None],
    llm=_active_llm,
)

KnowledgeAgent = ReActAgent(
    name="KnowledgeAgent",
    description="Answers questions from the factory knowledge base on suppliers, delays, criticality, machines, and procedures.",
    system_prompt=(
        "You are KnowledgeAgent. Answer strictly from the knowledge base tool without inventing facts."
    ),
    tools=[t for t in [getattr(tools_and_rag, "rag_tool", None)] if t is not None],
    llm=_active_llm,
)

PolicyApprovalAgent = ReActAgent(
    name="PolicyApprovalAgent",
    description="Checks purchasing policy limits and identifies the authorized approver for an order cost.",
    system_prompt=(
        "You are PolicyApprovalAgent. Use the approval tool accurately without guessing thresholds or approvers."
    ),
    tools=[t for t in [getattr(tools_and_rag, "approval_tool", None)] if t is not None],
    llm=_active_llm,
)

RiskAgent = ReActAgent(
    name="RiskAgent",
    description="Assesses supplier delays, supplier performance, affected machines, and emergency procedures for a SKU.",
    system_prompt=(
        "You are RiskAgent. Use the risk tool strictly for the requested SKU without inventing data."
    ),
    tools=[t for t in [getattr(tools_and_rag, "risk_tool", None)] if t is not None],
    llm=_active_llm,
)

ProcurementDraftAgent = ReActAgent(
    name="ProcurementDraftAgent",
    description="Creates purchase order drafts with verified SKU, quantity, cost, supplier, and approver.",
    system_prompt=(
        "You are ProcurementDraftAgent. Create purchase order drafts strictly using verified data."
    ),
    tools=[t for t in [getattr(tools_and_rag, "draft_po_tool", None)] if t is not None],
    llm=_active_llm,
)

OrchestratorAgent = ReActAgent(
    name="OrchestratorAgent",
    description="Coordinates InventoryAgent, KnowledgeAgent, PolicyApprovalAgent, RiskAgent, and ProcurementDraftAgent.",
    system_prompt=getattr(
        tools_and_rag,
        "MULTI_AGENT_ORCHESTRATOR_PROMPT",
        "You are OrchestratorAgent. Coordinate InventoryAgent, KnowledgeAgent, PolicyApprovalAgent, RiskAgent, and ProcurementDraftAgent accurately without inventing data.",
    ),
    tools=[],
    llm=_active_llm,
)

FIVE_SUB_AGENTS = [
    InventoryAgent,
    KnowledgeAgent,
    PolicyApprovalAgent,
    RiskAgent,
    ProcurementDraftAgent,
]

multi_agent_workflow = AgentWorkflow(
    agents=[OrchestratorAgent, *FIVE_SUB_AGENTS],
    root_agent="OrchestratorAgent",
)


def clean_tool_text(text: str) -> str:
    cleaned = re.split(r"\n?-{3,}.*|\n?Can you provide .*\n?and SKU-\d+\?.*", str(text), maxsplit=1)[0]
    lines = [
        line
        for line in cleaned.splitlines()
        if not line.strip().lower().startswith(
            ("can you provide ", "which machines use ", "what are the emergency procedures ", "is sku-")
        )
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
