# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
from uuid import UUID
from pydantic import BaseModel
from src.modules.market.domain.value_objects import ProductCategory, OrderStatus
from src.shared.types import Command, Query
from src.shared.value_objects import Currency


# Common

class Price(BaseModel):
    amount: int
    currency: Currency


class OrderItem(BaseModel):
    product_id: UUID
    quantity: int


# Out Schemas

class ProductIdOut(BaseModel):
    product_id: UUID


class ProductOut(BaseModel):
    id: UUID
    name: str
    description: str
    category: ProductCategory
    price: Price


class ListProductsOut(BaseModel):
    products: list[ProductOut]
    total: int
    limit: int
    offset: int


class OrderIdOut(BaseModel):
    order_id: UUID

class OrderOut(BaseModel):
    id: UUID
    status: OrderStatus
    items: list[OrderItem]


class ListOrdersOut(BaseModel):
    orders: list[OrderOut]
    limit: int
    offset: int
    total: int


# Queries

class ListProducts(Query):
    limit: int
    offset: int


class ListOrders(Query):
    limit: int
    offset: int


# Commands

class CreateProduct(Command):
    name: str
    description: str
    category: ProductCategory
    price: Price


class CreateOrder(Command):
    items: list[OrderItem]


class CancelOrder(Command):
    order_id: UUID
