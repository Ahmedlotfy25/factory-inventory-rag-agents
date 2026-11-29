import asyncio
from llama_index.core.workflow import StartEvent, StopEvent, Workflow, step, Event, Context

from inventory_data import INVENTORY, SUPPLIERS
from query import query_engine

MONTH_END = True    # today is Nov 27, 2026 (last 3 days of the month)


class StockEvent(Event):
    summary: str

class SupplierEvent(Event):
    summary: str

class ContextEvent(Event):
    summary: str


class ReplenishmentWorkflow(Workflow):

    @step
    async def check_stock(self, ctx: Context, ev: StartEvent) -> StockEvent:
        orders = {}
        for sku, d in INVENTORY.items():
            if d["stock"] < d["min_level"]:
                qty = (d["min_level"] - d["stock"]) + d["buffer"]
                orders[sku] = dict(name=d["name"], qty=qty, supplier=d["primary_supplier"],
                                   unit_cost=d["unit_cost"], note="")
        await ctx.store.set("orders", orders)
        return StockEvent(summary=f"{len(orders)} items below minimum")

    @step
    async def choose_supplier(self, ctx: Context, ev: StockEvent) -> SupplierEvent:
        orders = await ctx.store.get("orders")
        for sku, o in orders.items():
            d = INVENTORY[sku]
            if d["criticality"] == "critical" and d["backup_supplier"]:
                weak_primary = SUPPLIERS[d["primary_supplier"]]["on_time_pct"] < 80
                delta_month_end = d["primary_supplier"] == "Delta Seals Co." and MONTH_END
                premium = (d["backup_unit_cost"] - d["unit_cost"]) / d["unit_cost"] * 100
                if (weak_primary or delta_month_end) and premium <= 10:
                    o["supplier"] = d["backup_supplier"]
                    o["unit_cost"] = d["backup_unit_cost"]
                    o["note"] = f"switched to backup (+{premium:.1f}%)"
            elif d["criticality"] == "critical":
                o["note"] = "WARNING: no backup supplier"
            o["cost"] = o["qty"] * o["unit_cost"]
        await ctx.store.set("orders", orders)
        return SupplierEvent(summary="suppliers chosen")

    @step
    async def get_context(self, ctx: Context, ev: SupplierEvent) -> ContextEvent:
        orders = await ctx.store.get("orders")
        suppliers = sorted({o["supplier"] for o in orders.values()})
        answers = []
        for sup in suppliers:
            r = await query_engine.aquery(f"What is the on-time delivery performance and delays of {sup}?")
            answers.append(f"{sup}: {r}")
        return ContextEvent(summary="\n".join(answers))

    @step
    async def draft_report(self, ctx: Context, ev: ContextEvent) -> StopEvent:
        orders = await ctx.store.get("orders")
        report = "ORDERS:\n"
        for sku, o in orders.items():
            report += f"- {sku} ({o['name']}): {o['qty']} units, {o['supplier']}, {o['cost']} EGP {o['note']}\n"
        report += f"\nTotal: {sum(o['cost'] for o in orders.values())} EGP\n"
        report += f"\nSUPPLIER CONTEXT:\n{ev.summary}"
        return StopEvent(result=report)


async def main():
    result = await ReplenishmentWorkflow(timeout=300).run()
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
