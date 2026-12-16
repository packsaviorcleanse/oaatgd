# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
from uuid import UUID, uuid4
from dataclasses import dataclass
from src.modules.storage.domain.exceptions import InvalidStockItemQuantity
from src.shared.types import DomainModel


@dataclass
class StockItem(DomainModel):
    id: UUID
    product_id: UUID
    quantity: int

    @classmethod
    def register(cls, product_id: UUID) -> "StockItem":
        return cls(
            id=uuid4(),
            product_id=product_id,
            quantity=0
        )

    def replenish(self, quantity: int) -> None:
        if quantity <= 0:
            raise InvalidStockItemQuantity(
                f"Replenishment quantity must be greater than zero, got {quantity} instead"
            )
        self.quantity += quantity

    def reserve(self, quantity: int) -> None:
        if quantity <= 0:
            raise InvalidStockItemQuantity(
                f"Reservation quantity must be greater than zero, got {quantity} instead"
            )
        if self.quantity < quantity:
            raise InvalidStockItemQuantity(
                f"Requested quantity {quantity} exceeds available quantity: {self.quantity}"
            )
        self.quantity -= quantity
