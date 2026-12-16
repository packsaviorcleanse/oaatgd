# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import pytest
from uuid import uuid4
from unittest.mock import AsyncMock
from src.modules.storage.application import schemas, command_handlers
from src.modules.storage.domain.models import StockItem
from src.modules.storage.domain.exceptions import StockItemNotFound


class TestReplenishStockItem:
    async def test_successful(self, uow):
        item_id = uuid4()
        repo = AsyncMock()
        repo.find_by_id.return_value = StockItem(id=item_id, product_id=uuid4(), quantity=1)
        command = schemas.ReplenishStockItem(item_id=item_id, quantity=1)

        await command_handlers.replenish_stock_item(uow=uow, repo=repo, command=command)
        repo.find_by_id.assert_called_once()
        assert uow.commited

    async def test_item_not_found(self, uow):
        repo = AsyncMock()
        repo.find_by_id.return_value = None
        command = schemas.ReplenishStockItem(item_id=uuid4(), quantity=1)

        with pytest.raises(StockItemNotFound):
            await command_handlers.replenish_stock_item(uow=uow, repo=repo, command=command)

        assert uow.rolled_back


class TestReserveStockItems:
    @pytest.mark.parametrize("product_quantities", [{uuid4(): 1}])
    async def test_successful(self, uow, product_quantities):
        repo = AsyncMock()
        repo.find_by_product_ids.return_value = [
            StockItem(id=uuid4(), product_id=product_id, quantity=quantity + 1)
            for product_id, quantity in product_quantities.items()
        ]
        command = schemas.ReserveStockItems(product_quantities=product_quantities)

        await command_handlers.reserve_stock_items(uow=uow, repo=repo, command=command)
        repo.find_by_product_ids.assert_called_once()
        assert uow.commited

    @pytest.mark.parametrize("product_quantities", [{uuid4(): 1}])
    async def test_item_not_found(self, uow, product_quantities):
        repo = AsyncMock()
        repo.find_by_product_ids.return_value = []
        command = schemas.ReserveStockItems(product_quantities=product_quantities)

        with pytest.raises(StockItemNotFound):
            await command_handlers.reserve_stock_items(uow=uow, repo=repo, command=command)

        assert uow.rolled_back
