# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
from sqlalchemy import text
from src.modules.storage.application import schemas
from src.core.sqlalchemy import AsyncSession


async def list_stock_items(session: AsyncSession, query: schemas.ListStockItems) -> schemas.ListStockItemsOut:
    async with session.begin():
        stmt = "SELECT id, product_id, quantity FROM stock_items ORDER BY product_id LIMIT :limit OFFSET :offset"
        res = await session.execute(text(stmt), {"limit": query.limit, "offset": query.offset})
        total = await session.scalar(text("SELECT COUNT(*) FROM stock_items"))
        mappings = res.mappings().all()

    return schemas.ListStockItemsOut(
        items=[schemas.StockItemOut.model_validate(mapping) for mapping in mappings],
        limit=query.limit,
        offset=query.offset,
        total=total
    )
