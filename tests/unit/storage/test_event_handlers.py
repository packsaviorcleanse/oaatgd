# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
from uuid import uuid4
from unittest.mock import AsyncMock
from src.modules.storage.application import schemas, event_handlers
from src.modules.storage.domain.models import StockItem


class TestOrderCancellation:
    async def test_success(self, uow):
        order_items = {uuid4(): 1}

        repo = AsyncMock()
        repo.find_by_product_ids.return_value = [
            StockItem(id=uuid4(), product_id=product_id, quantity=10)
            for product_id in order_items.keys()
        ]
        event = schemas.OrderCancelled(order_id=uuid4(), items=order_items)

        await event_handlers.order_cancellation(uow=uow, repo=repo, event=event)
        repo.find_by_product_ids.assert_called_once()
        assert uow.commited


class TestProductCreation:
    async def test_success(self, uow):
        repo = AsyncMock()
        event = schemas.ProductCreated(product_id=uuid4())

        await event_handlers.product_creation(uow=uow, repo=repo, event=event)
        repo.save.assert_called_once()
        assert uow.commited
