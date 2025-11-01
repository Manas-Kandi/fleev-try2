from sqlalchemy import select
from .db import get_session
from .models.operational import Book, Inventory
from .models.tools import Tool


def upsert_tool(name: str, version: str, entrypoint: str, description: str, input_schema: dict, output_schema: dict):
    with get_session() as s:
        t = s.execute(select(Tool).where(Tool.name == name, Tool.version == version)).scalar_one_or_none()
        if not t:
            t = Tool(
                name=name,
                version=version,
                entrypoint=entrypoint,
                description=description,
                input_schema=input_schema,
                output_schema=output_schema,
                status="active",
            )
            s.add(t)
            s.commit()


def seed_tools():
    upsert_tool(
        name="fetch_inventory_levels",
        version="1.0.0",
        entrypoint="app.tool_runner.tools.inventory_tools:fetch_inventory_levels",
        description="Query current inventory levels for all books",
        input_schema={"type": "object", "properties": {}},
        output_schema={"type": "object", "properties": {"items": {"type": "array"}}},
    )
    upsert_tool(
        name="calculate_optimal_reorder_quantity",
        version="1.0.0",
        entrypoint="app.tool_runner.tools.inventory_tools:calculate_optimal_reorder_quantity",
        description="Suggest EOQ-based reorder quantities for low-stock items",
        input_schema={"type": "object", "properties": {"carrying_cost_rate": {"type": "number"}, "order_cost": {"type": "number"}}},
        output_schema={"type": "object", "properties": {"suggestions": {"type": "array"}}},
    )
    upsert_tool(
        name="reorder_low_stock_items",
        version="1.0.0",
        entrypoint="app.tool_runner.tools.inventory_tools:reorder_low_stock_items",
        description="Create purchase orders for low-stock items based on suggestions",
        input_schema={"type": "object", "properties": {"supplier_name": {"type": "string"}, "suggestions": {"type": "array"}, "estimated_total": {"type": "number"}}},
        output_schema={"type": "object", "properties": {"orders": {"type": "array"}, "estimated_total": {"type": "number"}}},
    )


def seed_operational():
    with get_session() as s:
        if s.query(Book).count() == 0:
            books = [
                Book(isbn="9780007117116", title="The Fellowship of the Ring", author="J.R.R. Tolkien", price=12.99),
                Book(isbn="9780439064873", title="Harry Potter and the Chamber of Secrets", author="J.K. Rowling", price=9.99),
                Book(isbn="9780061120084", title="To Kill a Mockingbird", author="Harper Lee", price=8.99),
            ]
            for b in books:
                s.add(b)
                s.flush()
                s.add(Inventory(book_id=b.id, on_hand=3, reorder_point=5, safety_stock=2))
            s.commit()


def main():
    seed_tools()
    seed_operational()
    print("Seeded demo tools and data.")


if __name__ == "__main__":
    main()

