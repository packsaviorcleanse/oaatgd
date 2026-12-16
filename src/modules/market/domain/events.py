# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
from uuid import UUID
from src.shared.types import DomainEvent


class ProductCreated(DomainEvent):
    product_id: UUID


class OrderCancelled(DomainEvent):
    order_id: UUID
    items: dict[UUID, int]
