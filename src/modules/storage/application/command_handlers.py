# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
from src.modules.storage.application import schemas
from src.modules.storage.domain.exceptions import StockItemNotFound
from src.modules.storage.infrastructure.repo import StockRepo
from src.core.sqlalchemy import UnitOfWork


async def replenish_stock_item(uow: UnitOfWork, repo: StockRepo, command: schemas.ReplenishStockItem) -> None:
    async with uow:
        item = await repo.find_by_id(command.item_id)
        if item is None:
            raise StockItemNotFound(f"Stock item with id {command.item_id} not found")

        item.replenish(quantity=command.quantity)


async def reserve_stock_items(uow: UnitOfWork, repo: StockRepo, command: schemas.ReserveStockItems) -> None:
    async with uow:
        product_ids = list(command.product_quantities.keys())
        stock_items = await repo.find_by_product_ids(product_ids)
        stock_items_by_product = {item.product_id: item for item in stock_items}

        for product_id, quantity in command.product_quantities.items():
            stock_item = stock_items_by_product.get(product_id)
            if stock_item is None:
                raise StockItemNotFound(f"Stock item with product id {product_id} not found")

            stock_item.reserve(quantity)
