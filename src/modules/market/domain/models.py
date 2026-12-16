# free signals: https://194-242-56-10.sslip.io/m/gh
from uuid import UUID, uuid4
from dataclasses import dataclass
from src.modules.market.domain.value_objects import ProductCategory, OrderStatus
from src.modules.market.domain.exceptions import InvalidOrderStatus, InvalidOrderItemQuantity, InvalidProductPrice
from src.modules.market.domain.events import ProductCreated, OrderCancelled
from src.shared.types import DomainModel
from src.shared.value_objects import Money, Currency


@dataclass
class Product(DomainModel):
    id: UUID
    name: str
    description: str
    category: ProductCategory
    price: Money

    @classmethod
    def create(cls, name: str, description: str, category: ProductCategory, price_amount: int, price_currency: Currency) -> "Product":
        if price_amount <= 0:
            raise InvalidProductPrice(
                f"Product price must be greater than zero, got {price_amount} instead"
            )

        product = cls(
            id=uuid4(),
            name=name,
            description=description,
            category=category,
            price=Money(amount=price_amount, currency=price_currency)
        )
        product._events["product.created"] = ProductCreated(product_id=product.id)
        return product


@dataclass
class Order(DomainModel):
    id: UUID
    status: OrderStatus
    items: list["OrderItem"]

    @classmethod
    def create(cls, product_quantities: dict[UUID, int]) -> "Order":
        order_id = uuid4()
        return cls(
            id=order_id,
            status=OrderStatus.CREATED,
            items=[
                OrderItem.create(order_id=order_id, product_id=product_id, quantity=quantity)
                for product_id, quantity in product_quantities.items()
            ]
        )

    def cancel(self) -> None:
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStatus(
                f"Order must have status '{OrderStatus.CREATED}' to cancel, current status: '{self.status}'"
            )
        self.status = OrderStatus.CANCELLED
        self._events["order.cancelled"] = OrderCancelled(
            order_id=self.id,
            items={item.product_id: item.quantity for item in self.items}
        )


@dataclass
class OrderItem(DomainModel):
    order_id: UUID
    product_id: UUID
    quantity: int

    @classmethod
    def create(cls, order_id: UUID, product_id: UUID, quantity: int) -> "OrderItem":
        if quantity <= 0:
            raise InvalidOrderItemQuantity(
                f"Order item quantity must be greater than zero, got {quantity} instead"
            )
        return cls(
            order_id=order_id,
            product_id=product_id,
            quantity=quantity
        )
