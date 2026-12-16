# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import pytest
from uuid import UUID, uuid4
from unittest.mock import AsyncMock
from src.modules.market.application import schemas, command_handlers
from src.modules.market.domain.models import Order
from src.modules.market.domain.events import ProductCreated, OrderCancelled
from src.modules.market.domain.exceptions import OrderNotFound
from src.modules.market.domain.value_objects import ProductCategory, OrderStatus
from src.shared.value_objects import Currency


class TestCreateProduct:
    async def test_success(self, uow, message_bus):
        repo = AsyncMock()
        command = schemas.CreateProduct(
            name="Lamp",
            description="Fancy lamp",
            category=ProductCategory.FURNITURE,
            price=schemas.Price(amount=100000, currency=Currency.UZS)
        )

        result = await command_handlers.create_product(uow=uow, repo=repo, message_bus=message_bus, command=command)
        repo.save.assert_called_once()
        assert isinstance(result, UUID)
        assert isinstance(message_bus.queue.popleft(), ProductCreated)
        assert uow.commited


class TestCreateOrder:
    async def test_success(self, uow):
        repo = AsyncMock()
        storage_gateway = AsyncMock()
        command = schemas.CreateOrder(items=[schemas.OrderItem(product_id=uuid4(), quantity=1)])

        result = await command_handlers.create_order(uow=uow, repo=repo, storage_gateway=storage_gateway, command=command)
        storage_gateway.reserve_items.assert_called_once()
        repo.save.assert_called_once()
        assert isinstance(result, UUID)
        assert uow.commited


class TestCancelOrder:
    async def test_success(self, uow, message_bus):
        order_id = uuid4()
        repo = AsyncMock()
        repo.find_by_id.return_value = Order(id=order_id, status=OrderStatus.CREATED, items=[])
        command = schemas.CancelOrder(order_id=order_id)

        await command_handlers.cancel_order(uow=uow, repo=repo, message_bus=message_bus, command=command)
        repo.find_by_id.assert_called_once()
        assert isinstance(message_bus.queue.popleft(), OrderCancelled)
        assert uow.commited

    async def test_order_not_found(self, uow, message_bus):
        repo = AsyncMock()
        repo.find_by_id.return_value = None
        command = schemas.CancelOrder(order_id=uuid4())

        with pytest.raises(OrderNotFound):
            await command_handlers.cancel_order(uow=uow, repo=repo, message_bus=message_bus, command=command)

        assert uow.rolled_back
