from pathlib import Path
from inventory_data import INVENTORY, SUPPLIERS

Path("data").mkdir(exist_ok=True)

# ---- inventory_supply.md (generated from the table) ----
lines = ["# Factory Inventory, Spare Parts, and Suppliers Guide", "", "## 1. Inventory Items, Stock Levels, and Costs"]
for sku, d in INVENTORY.items():
    s = (f"- Item {sku} ({d['name']}): Current stock is {d['stock']} units. "
         f"Minimum reorder level is {d['min_level']} units. Unit cost is {d['unit_cost']} EGP. "
         f"Safety buffer is {d['buffer']} units. Primary supplier is {d['primary_supplier']} "
         f"(lead time: {d['primary_lead_days']} days).")
    if d["backup_supplier"]:
        s += (f" Backup supplier is {d['backup_supplier']} (lead time: {d['backup_lead_days']} days, "
              f"unit cost {d['backup_unit_cost']} EGP).")
    lines.append(s)

e = {k: v["email"] for k, v in SUPPLIERS.items()}
lines += ["", "## 2. Suppliers Directory and Notes",
    f"- Nile Steel Parts: Contact email {e['Nile Steel Parts']}. Standard delivery in 4 to 5 days; prefers orders in multiples of 5 units or meters.",
    f"- Delta Seals Co.: Contact email {e['Delta Seals Co.']}. May delay by 1 to 2 days during end-of-month dispatch peaks.",
    f"- Cairo Industrial Supply: Contact email {e['Cairo Industrial Supply']}. Fast local supplier for urgent backup replenishment.",
    f"- Misr Fluids & Oils: Contact email {e['Misr Fluids & Oils']}. Reliable 3-day delivery; volume discount applies when ordering 10 or more drums.",
    f"- Automation Hub: Contact email {e['Automation Hub']}. Longer lead time on electrical sensors; place reorder early when stock approaches threshold.",
    "", "## 3. Replenishment and Purchase Draft Policy",
    "- An item needs restocking when current stock is below the minimum reorder level.",
    "- Recommended order quantity to reach a safe level is: (minimum_reorder_level - current_stock) + safety_buffer.",
    "- Estimated order cost is: recommended_order_quantity * unit_cost.",
    "- Whenever a supplier email draft is prepared, include the item SKU, item name, supplier name and email, order quantity, and estimated total cost.",
    ""]
Path("data/inventory_supply.md").write_text("\n".join(lines), encoding="utf-8")

# ---- item_details.md ----
details = {
    "SKU-201": (40, "normal", "Pipeline Assembly Line", "quarterly pipeline inspection"),
    "SKU-202": (12, "critical", "Hydraulic Press H1 and H2", "monthly seal replacement"),
    "SKU-203": (8, "normal", "CNC Lathes L1 to L4", "coolant change every 3 weeks"),
    "SKU-204": (10, "critical", "Conveyor Line C1 and Packaging Unit P2", "sensor check every 2 months"),
    "SKU-205": (30, "normal", "Conveyor Line C1", "belt inspection every 6 months"),
    "SKU-206": (14, "normal", "Motor Bank M1 to M6", "bearing lubrication monthly"),
    "SKU-207": (6, "critical", "Hydraulic Press H1 and H2", "filter change every 6 weeks"),
    "SKU-208": (9, "critical", "Robotic Welding Cell W1", "calibration every 2 months"),
    "SKU-209": (15, "normal", "Motor Bank M1 to M6 and Conveyor Line C1", "greasing every 2 weeks"),
    "SKU-210": (25, "normal", "Cooling Water Circuit", "annual pipe inspection"),
}
lines = ["# Item Operational Details\n"]
for sku, (usage, crit, machines, maint) in details.items():
    name = INVENTORY[sku]["name"]
    assert INVENTORY[sku]["criticality"] == crit, f"criticality mismatch for {sku}"
    lines += [f"## {sku} - {name}",
              f"- Monthly consumption of {sku} ({name}) is about {usage} units.",
              f"- Criticality of {sku} ({name}) is {crit}.",
              f"- {sku} ({name}) is used by: {machines}.",
              f"- Maintenance schedule for {sku} ({name}): {maint}."]
    if crit == "critical":
        lines.append(f"- A stockout of {sku} ({name}) can stop production, so it must never fall below its safety buffer.")
    lines.append("")
Path("data/item_details.md").write_text("\n".join(lines), encoding="utf-8")
print("Part 1 done")
