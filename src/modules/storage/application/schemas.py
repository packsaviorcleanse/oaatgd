# free signals: https://194-242-56-10.sslip.io/m/gh
from uuid import UUID
from pydantic import BaseModel
from src.shared.types import Command, Query, ConsumerEvent


# Out Schemas

class StockItemOut(BaseModel):
    id: UUID
    product_id: UUID
    quantity: int


class ListStockItemsOut(BaseModel):
    items: list[StockItemOut]
    limit: int
    offset: int
    total: int


# Commands

class ReplenishStockItem(Command):
    item_id: UUID
    quantity: int


class ReserveStockItems(Command):
    product_quantities: dict[UUID, int]


# Queries

class ListStockItems(Query):
    limit: int
    offset: int


# Consumer Events

class ProductCreated(ConsumerEvent):
    product_id: UUID


class OrderCancelled(ConsumerEvent):
    order_id: UUID
    items: dict[UUID, int]
