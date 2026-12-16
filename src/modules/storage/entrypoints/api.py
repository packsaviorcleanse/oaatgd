# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
from uuid import UUID
from fastapi import APIRouter, Query, Body
from dishka.integrations.fastapi import inject, FromDishka
from src.modules.storage.application import schemas, command_handlers, query_handlers
from src.modules.storage.infrastructure.repo import StockRepo
from src.core.sqlalchemy import AsyncSession, UnitOfWork


router = APIRouter()


@router.get("/stock/items", status_code=200, response_model=schemas.ListStockItemsOut)
@inject
async def list_stock_items(
        session: FromDishka[AsyncSession],
        limit: int = Query(20, gt=0, le=100),
        offset: int = Query(0, ge=0),
):
    return await query_handlers.list_stock_items(session=session, query=schemas.ListStockItems(limit=limit, offset=offset))


@router.post("/stock/items/{item_id}/replenish", status_code=204)
@inject
async def replenish_stock_item(
uow: FromDishka[UnitOfWork],
        repo: FromDishka[StockRepo],
        item_id: UUID,
        quantity: int = Body(embed=True),
):
    await command_handlers.replenish_stock_item(
        uow=uow,
        repo=repo,
        command=schemas.ReplenishStockItem(item_id=item_id, quantity=quantity)
    )
