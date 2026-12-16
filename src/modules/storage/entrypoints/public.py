# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
from uuid import UUID
from src.modules.storage.application import schemas, command_handlers
from src.modules.storage.infrastructure.repo import StockRepo
from src.core.sqlalchemy import UnitOfWork


class StoragePublicGateway:
    def __init__(self, uow: UnitOfWork, repo: StockRepo):
        self.uow = uow
        self.repo= repo

    async def reserve_items(self, product_quantities: dict[UUID, int]) -> None:
        await command_handlers.reserve_stock_items(
            uow=self.uow,
            repo=self.repo,
            command=schemas.ReserveStockItems(product_quantities=product_quantities)
        )
