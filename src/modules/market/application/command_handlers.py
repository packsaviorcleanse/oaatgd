from uuid import UUID
from src.modules.storage.entrypoints.public import StoragePublicGateway
from src.modules.market.application import schemas
from src.modules.market.infrastructure.repo import ProductRepo, OrderRepo
from src.modules.market.domain.models import Product, Order
from src.modules.market.domain.exceptions import OrderNotFound
from src.core.sqlalchemy import UnitOfWork
from src.core.message_bus import MessageBus


async def create_product(uow: UnitOfWork, repo: ProductRepo, message_bus: MessageBus, command: schemas.CreateProduct) -> UUID:
    async with uow:
        product = Product.create(
            name=command.name,
            description=command.description,
            category=command.category,
            price_amount=command.price.amount,
            price_currency=command.price.currency
        )
        await repo.save(product)

    await message_bus.publish(product.pop_event("product.created"))
    return product.id


async def create_order(uow: UnitOfWork, repo: OrderRepo, storage_gateway: StoragePublicGateway, command: schemas.CreateOrder) -> UUID:
    product_quantities = {
        item.product_id: item.quantity
        for item in command.items
    }

    async with uow:
        order = Order.create(product_quantities)
        await storage_gateway.reserve_items(product_quantities)
        await repo.save(order)

    return order.id


async def cancel_order(uow: UnitOfWork, repo: OrderRepo, message_bus: MessageBus, command: schemas.CancelOrder) -> None:
    async with uow:
        order = await repo.find_by_id(command.order_id)
        if order is None:
            raise OrderNotFound(f"Order with id {command.order_id} not found")

        order.cancel()

    await message_bus.publish(order.pop_event("order.cancelled"))
