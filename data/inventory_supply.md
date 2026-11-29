# Factory Inventory, Spare Parts, and Suppliers Guide

## 1. Inventory Items, Stock Levels, and Costs
- Item SKU-201 (Steel Flange 4 inch): Current stock is 45 units. Minimum reorder level is 60 units. Unit cost is 240 EGP. Safety buffer is 15 units. Primary supplier is Nile Steel Parts (lead time: 4 days).
- Item SKU-202 (Industrial Seal Kit V2): Current stock is 14 units. Minimum reorder level is 20 units. Unit cost is 520 EGP. Safety buffer is 6 units. Primary supplier is Delta Seals Co. (lead time: 5 days). Backup supplier is Cairo Industrial Supply (lead time: 2 days, unit cost 560 EGP).
- Item SKU-203 (Cutting Coolant 20L Drum): Current stock is 18 units. Minimum reorder level is 12 units. Unit cost is 1100 EGP. Safety buffer is 4 units. Primary supplier is Misr Fluids & Oils (lead time: 3 days).
- Item SKU-204 (Limit Switch IP67): Current stock is 7 units. Minimum reorder level is 15 units. Unit cost is 410 EGP. Safety buffer is 5 units. Primary supplier is Automation Hub (lead time: 6 days). Backup supplier is Delta Seals Co. (lead time: 4 days, unit cost 435 EGP).
- Item SKU-205 (Heavy Duty Conveyor Belt Meter): Current stock is 85 units. Minimum reorder level is 50 units. Unit cost is 310 EGP. Safety buffer is 20 units. Primary supplier is Nile Steel Parts (lead time: 5 days).
- Item SKU-206 (Ball Bearing 6205 ZZ): Current stock is 12 units. Minimum reorder level is 20 units. Unit cost is 340 EGP. Safety buffer is 8 units. Primary supplier is Delta Seals Co. (lead time: 5 days).
- Item SKU-207 (Hydraulic Filter Element): Current stock is 6 units. Minimum reorder level is 10 units. Unit cost is 480 EGP. Safety buffer is 5 units. Primary supplier is Cairo Industrial Supply (lead time: 2 days).
- Item SKU-208 (Proximity Sensor M18): Current stock is 9 units. Minimum reorder level is 14 units. Unit cost is 590 EGP. Safety buffer is 6 units. Primary supplier is Automation Hub (lead time: 6 days).
- Item SKU-209 (Industrial Grease Cartridge 400g): Current stock is 22 units. Minimum reorder level is 18 units. Unit cost is 185 EGP. Safety buffer is 10 units. Primary supplier is Misr Fluids & Oils (lead time: 3 days).
- Item SKU-210 (Stainless Steel Pipe 2 inch Meter): Current stock is 30 units. Minimum reorder level is 45 units. Unit cost is 420 EGP. Safety buffer is 15 units. Primary supplier is Nile Steel Parts (lead time: 4 days).

## 2. Suppliers Directory and Notes
- Nile Steel Parts: Contact email orders@nilesteelparts-demo.com. Standard delivery in 4 to 5 days; prefers orders in multiples of 5 units or meters.
- Delta Seals Co.: Contact email sales@deltaseals-demo.com. May delay by 1 to 2 days during end-of-month dispatch peaks.
- Cairo Industrial Supply: Contact email urgent@cairoindustrial-demo.com. Fast local supplier for urgent backup replenishment.
- Misr Fluids & Oils: Contact email orders@misrfluids-demo.com. Reliable 3-day delivery; volume discount applies when ordering 10 or more drums.
- Automation Hub: Contact email support@automationhub-demo.com. Longer lead time on electrical sensors; place reorder early when stock approaches threshold.

## 3. Replenishment and Purchase Draft Policy
- An item needs restocking when current stock is below the minimum reorder level.
- Recommended order quantity to reach a safe level is: (minimum_reorder_level - current_stock) + safety_buffer.
- Estimated order cost is: recommended_order_quantity * unit_cost.
- Whenever a supplier email draft is prepared, include the item SKU, item name, supplier name and email, order quantity, and estimated total cost.
