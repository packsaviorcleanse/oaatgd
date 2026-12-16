# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
from uuid import UUID
from fastapi import APIRouter, Query
from dishka.integrations.fastapi import inject, FromDishka
from src.modules.storage.entrypoints.public import StoragePublicGateway
from src.modules.market.application import schemas, command_handlers, query_handlers
from src.modules.market.infrastructure.repo import ProductRepo, OrderRepo
from src.core.sqlalchemy import AsyncSession, UnitOfWork
from src.core.message_bus import MessageBus


router = APIRouter()


@router.get("/products", status_code=200, response_model=schemas.ListProductsOut)
@inject
async def list_products(
        session: FromDishka[AsyncSession],
        limit: int = Query(20, gt=0, le=100),
        offset: int = Query(0, ge=0),
):
    return await query_handlers.list_products(session=session, query=schemas.ListProducts(limit=limit, offset=offset))


@router.post("/products", status_code=201, response_model=schemas.ProductIdOut)
@inject
async def create_product(
        uow: FromDishka[UnitOfWork],
        repo: FromDishka[ProductRepo],
        message_bus: FromDishka[MessageBus],
        command: schemas.CreateProduct,
):
    product_id = await command_handlers.create_product(uow=uow, repo=repo, message_bus=message_bus, command=command)
    return schemas.ProductIdOut(product_id=product_id)


@router.get("/orders", status_code=200, response_model=schemas.ListOrdersOut)
@inject
async def list_orders(
        session: FromDishka[AsyncSession],
        limit: int = Query(20, gt=0, le=100),
        offset: int = Query(0, ge=0),
):
    return await query_handlers.list_orders(session=session, query=schemas.ListOrders(limit=limit, offset=offset))


@router.post("/orders", status_code=201, response_model=schemas.OrderIdOut)
@inject
async def create_order(
        uow: FromDishka[UnitOfWork],
        repo: FromDishka[OrderRepo],
        storage_gateway: FromDishka[StoragePublicGateway],
        command: schemas.CreateOrder,
):
    order_id = await command_handlers.create_order(uow=uow, repo=repo, storage_gateway=storage_gateway, command=command)
    return schemas.OrderIdOut(order_id=order_id)


@router.post("/orders/{order_id}/cancel", status_code=204)
@inject
async def cancel_order(
        uow: FromDishka[UnitOfWork],
        repo: FromDishka[OrderRepo],
        message_bus: FromDishka[MessageBus],
        order_id: UUID,
):
    return await command_handlers.cancel_order(
        uow=uow,
        repo=repo,
        message_bus=message_bus,
        command=schemas.CancelOrder(order_id=order_id)
    )
