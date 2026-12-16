from uuid import UUID
from sqlalchemy import select
from src.modules.storage.domain.models import StockItem
from src.modules.storage.infrastructure.tables import INTEGRITY_MAPPINGS
from src.core.sqlalchemy import AsyncSession, handle_integrity


class StockRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def find_by_id(self, item_id: UUID) -> StockItem | None:
        return await self.session.get(StockItem, item_id)

    async def find_by_product_ids(self, product_ids: list[UUID]) -> list[StockItem]:
        result = await self.session.scalars(select(StockItem).where(StockItem.product_id.in_(product_ids))) # type: ignore[attr-defined, misc]
        return list(result)

    @handle_integrity(INTEGRITY_MAPPINGS)
    async def save(self, item: StockItem) -> None:
        self.session.add(item)
        await self.session.flush()
