from typing import Any, Dict, List
from sqlalchemy import select
from sqlalchemy.orm import Session
from ...db import get_session
from ...models.operational import Book, Inventory, PurchaseOrder, Vendor


def fetch_inventory_levels() -> Dict[str, Any]:
    with get_session() as s:
        rows = (
            s.execute(
                select(Book.id, Book.title, Book.price, Inventory.on_hand, Inventory.reorder_point, Inventory.safety_stock)
                .join(Inventory, Inventory.book_id == Book.id)
            )
            .mappings()
            .all()
        )
        return {"items": [dict(r) for r in rows]}


def calculate_optimal_reorder_quantity(carrying_cost_rate: float = 0.15, order_cost: float = 20.0) -> Dict[str, Any]:
    # Toy EOQ: sqrt((2 * D * S) / H). Here we approximate D using reorder_point * 6.
    from math import sqrt

    with get_session() as s:
        items = (
            s.execute(
                select(Book.id, Book.price, Inventory.on_hand, Inventory.reorder_point, Inventory.safety_stock)
                .join(Inventory, Inventory.book_id == Book.id)
            )
            .mappings()
            .all()
        )
        suggestions: List[Dict[str, Any]] = []
        for it in items:
            price = float(it["price"]) or 10.0
            annual_demand = max(1, (it["reorder_point"] or 5) * 6)
            holding_cost = carrying_cost_rate * price
            eoq = max(1, int(sqrt((2 * annual_demand * order_cost) / max(0.0001, holding_cost))))
            if it["on_hand"] <= it["reorder_point"]:
                suggestions.append({"book_id": it["id"], "suggested_qty": eoq, "unit_price": price})
        return {"suggestions": suggestions}


def reorder_low_stock_items(supplier_name: str = "Default Vendor", suggestions: List[Dict[str, Any]] | None = None) -> Dict[str, Any]:
    with get_session() as s:
        vendor = s.query(Vendor).filter(Vendor.name == supplier_name).first()
        if not vendor:
            vendor = Vendor(name=supplier_name, lead_time_days=7)
            s.add(vendor)
            s.flush()

        if suggestions is None:
            # default: compute suggestions
            suggestions = calculate_optimal_reorder_quantity()["suggestions"]

        orders = []
        estimated_total = 0.0
        for sug in suggestions:
            po = PurchaseOrder(
                vendor_id=vendor.id,
                book_id=sug["book_id"],
                quantity=int(sug["suggested_qty"]),
                unit_price=float(sug.get("unit_price", 10.0)),
                status="pending",
            )
            estimated_total += po.quantity * po.unit_price
            s.add(po)
            s.flush()
            orders.append({"purchase_order_id": po.id, "book_id": po.book_id, "qty": po.quantity, "unit_price": po.unit_price})

        s.commit()
        return {"orders": orders, "estimated_total": estimated_total}

