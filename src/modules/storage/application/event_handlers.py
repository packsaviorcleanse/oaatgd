# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
from src.modules.storage.application import schemas
from src.modules.storage.domain.models import StockItem
from src.modules.storage.infrastructure.repo import StockRepo
from src.core.sqlalchemy import UnitOfWork


async def order_cancellation(uow: UnitOfWork, repo: StockRepo, event: schemas.OrderCancelled) -> None:
    async with uow:
        product_ids = list(event.items.keys())
        stock_items = await repo.find_by_product_ids(product_ids)

        for stock_item in stock_items:
            quantity = event.items.get(stock_item.product_id)
            stock_item.replenish(quantity)


async def product_creation(uow: UnitOfWork, repo: StockRepo, event: schemas.ProductCreated) -> None:
    async with uow:
        item = StockItem.register(product_id=event.product_id)
        await repo.save(item)
