# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
from uuid import UUID
from src.modules.market.domain.models import Product, Order
from src.modules.market.infrastructure.tables import INTEGRITY_MAPPINGS
from src.core.sqlalchemy import AsyncSession, handle_integrity


class ProductRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def find_by_id(self, product_id: UUID) -> Product | None:
        return await self.session.get(Product, product_id)

    @handle_integrity(INTEGRITY_MAPPINGS)
    async def save(self, product: Product) -> None:
        self.session.add(product)
        await self.session.flush()


class OrderRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def find_by_id(self, order_id: UUID) -> Order | None:
        return await self.session.get(Order, order_id)

    @handle_integrity(INTEGRITY_MAPPINGS)
    async def save(self, order: Order) -> None:
        self.session.add(order)
        await self.session.flush()
