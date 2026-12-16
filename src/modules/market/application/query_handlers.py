from collections import defaultdict
from sqlalchemy import text
from src.modules.market.application import schemas
from src.core.sqlalchemy import AsyncSession


async def list_products(session: AsyncSession, query: schemas.ListProducts) -> schemas.ListProductsOut:
    async with session.begin():
        stmt = """
        SELECT id, name, description, category, price_amount, price_currency
        FROM products ORDER BY created_at LIMIT :limit OFFSET :offset
        """
        res = await session.execute(text(stmt), {"limit": query.limit, "offset": query.offset})
        total = await session.scalar(text("SELECT COUNT(*) FROM products"))
        mappings = res.mappings().all()

    return schemas.ListProductsOut(
        products=[schemas.ProductOut.model_validate(
        {
            **mapping,
            "price": {
                "amount": mapping["price_amount"],
                "currency": mapping["price_currency"],
            },
        }
    )
    for mapping in mappings],
        total=total,
        limit=query.limit,
        offset=query.offset
    )


async def list_orders(session: AsyncSession, query: schemas.ListOrders) -> schemas.ListOrdersOut:
    async with session.begin():
        order_stmt = """
        SELECT id, status
        FROM orders ORDER BY created_at LIMIT :limit OFFSET :offset
        """
        order_res = await session.execute(text(order_stmt), {"limit": query.limit, "offset": query.offset})
        total = await session.scalar(text("SELECT COUNT(*) FROM orders"))
        order_mappings = order_res.mappings().all()

        if not order_mappings:
            return schemas.ListOrdersOut(orders=[], limit=query.limit, offset=query.offset, total=total)

        order_ids = [mapping["id"] for mapping in order_mappings]

        item_stmt = "SELECT * FROM order_items WHERE order_items.order_id = ANY(:order_ids)"
        item_res = await session.execute(text(item_stmt), {"order_ids": order_ids})
        item_mappings = item_res.mappings().all()

    items_by_order = defaultdict(list)
    for mapping in item_mappings:
        items_by_order[mapping["order_id"]].append(schemas.OrderItem.model_validate(mapping))

    return schemas.ListOrdersOut(
        orders=[
            schemas.OrderOut(
                id=mapping["id"],
                status=mapping["status"],
                items=items_by_order[mapping["id"]],
            )
            for mapping in order_mappings
        ],
        total=total,
        limit=query.limit,
        offset=query.offset
    )
