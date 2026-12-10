"""الـ 12 tool: دوال Python عادية (الاسم + الـ docstring = الـ schema اللي الموديل بيشوفه)."""
from pathlib import Path
from inventory_data import INVENTORY, SUPPLIERS

DATA_DIR = Path("data")

# الاستهلاك الشهري (من item_details.md) - من غير ما نعدّل inventory_data.py
MONTHLY_USE = {
    "SKU-201": 40, "SKU-202": 12, "SKU-203": 8, "SKU-204": 10, "SKU-205": 30,
    "SKU-206": 14, "SKU-207": 6, "SKU-208": 9, "SKU-209": 15, "SKU-210": 25,
}


# ---------- helpers ----------
def _sku(sku: str) -> str:
    s = str(sku).strip().upper()
    return s if s.startswith("SKU-") else f"SKU-{s}"


def _supplier(name: str):
    n = name.strip().lower()
    for key in SUPPLIERS:
        if n and (n == key.lower() or n in key.lower()):
            return key
    return None


# ---------- بيانات ----------
def get_item_info(sku: str) -> str:
    """Get stock, reorder level, safety buffer, unit cost, criticality and suppliers of one SKU (e.g. SKU-204)."""
    sku = _sku(sku)
    d = INVENTORY.get(sku)
    if not d:
        return f"Unknown SKU: {sku}"
    s = (f"{sku} ({d['name']}): stock={d['stock']}, min_reorder_level={d['min_level']}, "
         f"safety_buffer={d['buffer']}, unit_cost={d['unit_cost']} EGP, criticality={d['criticality']}, "
         f"primary_supplier={d['primary_supplier']} (lead {d['primary_lead_days']} days).")
    if d["backup_supplier"]:
        s += (f" backup_supplier={d['backup_supplier']} (lead {d['backup_lead_days']} days, "
              f"unit_cost={d['backup_unit_cost']} EGP).")
    else:
        s += " No backup supplier."
    return s


def list_restock_items() -> str:
    """List all items whose current stock is below the minimum reorder level."""
    rows = [f"{k} ({d['name']}): stock {d['stock']} < min {d['min_level']} [{d['criticality']}]"
            for k, d in INVENTORY.items() if d["stock"] < d["min_level"]]
    return "Items needing restock:\n" + "\n".join(rows) if rows else "No item needs restock."


def check_urgency(sku: str) -> str:
    """Check if an item is urgent: critical AND stock at or below its safety buffer."""
    sku = _sku(sku)
    d = INVENTORY.get(sku)
    if not d:
        return f"Unknown SKU: {sku}"
    urgent = d["criticality"] == "critical" and d["stock"] <= d["buffer"]
    gap = d["stock"] - d["buffer"]
    return (f"{sku}: criticality={d['criticality']}, stock={d['stock']}, buffer={d['buffer']}, "
            f"margin_above_buffer={gap}. URGENT={urgent}.")


def calc_days_of_cover(sku: str) -> str:
    """Estimate how many days the current stock lasts, using monthly consumption (30-day month)."""
    sku = _sku(sku)
    d = INVENTORY.get(sku)
    if not d:
        return f"Unknown SKU: {sku}"
    monthly = MONTHLY_USE[sku]
    days = d["stock"] / (monthly / 30)
    return f"{sku}: stock={d['stock']}, monthly use={monthly}, stock lasts about {days:.1f} days."


# ---------- موردين ----------
def get_supplier_info(supplier: str) -> str:
    """Get a supplier's email and on-time delivery percentage. Flags suppliers below the 80% threshold."""
    key = _supplier(supplier)
    if not key:
        return f"Unknown supplier: {supplier}. Known: {', '.join(SUPPLIERS)}"
    s = SUPPLIERS[key]
    flag = " (BELOW 80% policy threshold)" if s["on_time_pct"] < 80 else ""
    return f"{key}: email={s['email']}, on_time={s['on_time_pct']}%{flag}."


def calc_price_premium(sku: str) -> str:
    """Compute how much more expensive the backup supplier is than the primary supplier, in percent (limit 10% for urgent orders)."""
    sku = _sku(sku)
    d = INVENTORY.get(sku)
    if not d:
        return f"Unknown SKU: {sku}"
    if not d["backup_supplier"]:
        return f"{sku} has no backup supplier."
    pct = (d["backup_unit_cost"] - d["unit_cost"]) / d["unit_cost"] * 100
    ok = "within the 10% limit (no extra approval)" if pct <= 10 else "ABOVE 10%: Procurement Manager approval needed"
    return (f"{sku}: backup {d['backup_supplier']} costs {d['backup_unit_cost']} vs primary "
            f"{d['unit_cost']} EGP -> premium {pct:.1f}%, {ok}.")


def get_purchase_history(keyword: str) -> str:
    """Search past purchase orders by SKU (e.g. SKU-204) or supplier name and show delays."""
    f = DATA_DIR / "purchase_history.md"
    if not f.exists():
        return "purchase_history.md not found."
    kw = keyword.strip().lower()
    if kw.isdigit():
        kw = f"sku-{kw}"
    lines = [l.strip("- ").strip() for l in f.read_text(encoding="utf-8").splitlines()
             if l.startswith("- ") and kw in l.lower()]
    return "\n".join(lines) if lines else f"No history found for '{keyword}'."


# ---------- حسابات الطلب ----------
def calc_order_quantity(sku: str, supplier: str = "") -> str:
    """Recommended order quantity = (min_reorder_level - stock) + safety_buffer. Rounded up to a multiple of 5 for Nile Steel Parts. Supplier is optional (default: primary)."""
    sku = _sku(sku)
    d = INVENTORY.get(sku)
    if not d:
        return f"Unknown SKU: {sku}"
    if d["stock"] >= d["min_level"]:
        return f"{sku} does not need restocking (stock {d['stock']} >= min {d['min_level']})."
    qty = (d["min_level"] - d["stock"]) + d["buffer"]
    sup = _supplier(supplier) if supplier else d["primary_supplier"]
    note = ""
    if sup == "Nile Steel Parts" and qty % 5:
        rounded = -(-qty // 5) * 5
        note = f" Rounded up to {rounded} (Nile Steel Parts orders in multiples of 5)."
        qty = rounded
    return (f"{sku}: ({d['min_level']} - {d['stock']}) + {d['buffer']} -> order quantity = {qty}.{note}")


def calc_order_cost(sku: str, quantity: int, supplier: str = "") -> str:
    """Total cost of an order = quantity * unit cost. Use supplier='backup supplier name' for backup prices. Applies the 5% Misr discount for 10+ coolant drums."""
    sku = _sku(sku)
    d = INVENTORY.get(sku)
    if not d:
        return f"Unknown SKU: {sku}"
    quantity = int(quantity)
    sup = _supplier(supplier) if supplier else d["primary_supplier"]
    if sup == d["primary_supplier"]:
        unit = d["unit_cost"]
    elif sup == d["backup_supplier"]:
        unit = d["backup_unit_cost"]
    else:
        return f"{sup or supplier} is not a supplier of {sku}."
    total = quantity * unit
    note = ""
    if sup == "Misr Fluids & Oils" and sku == "SKU-203" and quantity >= 10:
        total *= 0.95
        note = " (5% Misr volume discount applied)"
    return f"{sku} from {sup}: {quantity} x {unit} EGP = {total:,.0f} EGP{note}."


def get_approval_level(total_cost: float, urgent: bool = False) -> str:
    """Who must approve a purchase order of this total cost (EGP), and whether two quotations are required."""
    c = float(total_cost)
    if c < 5000:
        who = "Warehouse Supervisor"
    elif c <= 20000:
        who = "Procurement Manager"
    else:
        who = "Plant Manager"
    if c > 15000:
        q = "Quotations: not required (urgent order)." if urgent else "Quotations: at least 2 supplier quotations required."
    else:
        q = "Quotations: not required (15,000 EGP or less)."
    return f"Order of {c:,.0f} EGP -> approved by {who}. {q}"


# ---------- إيميل + RAG ----------
def draft_email(sku: str, supplier: str, quantity: int, total_cost: float) -> str:
    """Draft a purchase email to a supplier with SKU, item name, supplier name and email, quantity and estimated total cost."""
    sku = _sku(sku)
    d = INVENTORY.get(sku)
    key = _supplier(supplier)
    if not d or not key:
        return "Cannot draft: unknown SKU or supplier."
    return (f"To: {SUPPLIERS[key]['email']}\n"
            f"Subject: Purchase Order Request - {sku}\n\n"
            f"Dear {key} team,\n\n"
            f"Please supply the following item:\n"
            f"- SKU: {sku}\n- Item: {d['name']}\n- Quantity: {int(quantity)}\n"
            f"- Estimated total cost: {float(total_cost):,.0f} EGP\n\n"
            f"Kindly confirm the delivery date at your earliest convenience.\n\nBest regards,\nProcurement Department")


def search_documents(question: str) -> str:
    """Search the factory documents (purchasing policy, emergency procedures, supplier performance, purchase history) and answer a question."""
    from query import query_engine  # import متأخر عشان نختبر باقي الـ tools من غير تحميل الموديلات
    return str(query_engine.query(question))
