# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
from enum import StrEnum


class ProductCategory(StrEnum):
    FURNITURE = "furniture"
    ELECTRONICS = "electronics"
    HEALTH = "health"


class OrderStatus(StrEnum):
    CREATED = "created"
    CANCELLED = "cancelled"
