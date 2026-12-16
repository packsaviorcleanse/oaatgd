# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import pytest
from uuid import UUID, uuid4
from src.modules.market.domain.models import Product, Order, OrderItem
from src.modules.market.domain.events import ProductCreated, OrderCancelled
from src.modules.market.domain.value_objects import ProductCategory, OrderStatus
from src.modules.market.domain.exceptions import InvalidProductPrice, InvalidOrderItemQuantity, InvalidOrderStatus
from src.shared.value_objects import Currency, Money


class TestProduct:
    def test_creation(self):
        product = Product.create(
            name="Toaster",
            description="Very good",
            category=ProductCategory.ELECTRONICS,
            price_amount=100,
            price_currency=Currency.UZS
        )
    
        assert isinstance(product.id, UUID)
        assert isinstance(product.price, Money)
        assert product.name == "Toaster"
        assert product.description == "Very good"
        assert product.category == ProductCategory.ELECTRONICS
        assert product.price.amount == 100
        assert product.price.currency == Currency.UZS
        event = product._events["product.created"]
        assert isinstance(event, ProductCreated)

    @pytest.mark.parametrize("price_amount", [0, -100])
    def test_creation_with_invalid_price_raises(self, price_amount):
        with pytest.raises(InvalidProductPrice):
            Product.create(
                name="Toaster",
                description="Very good",
                category=ProductCategory.ELECTRONICS,
                price_amount=price_amount,
                price_currency=Currency.UZS
            )


class TestOrder:
    @pytest.mark.parametrize("quantities", [
        {uuid4(): 1},
        {uuid4(): 5},
        {uuid4(): 100},
    ])
    def test_creation(self, quantities: dict[UUID, int]):
        order = Order.create(product_quantities=quantities)
        assert order.status == OrderStatus.CREATED
        assert len(order.items) == len(quantities)
        for item in order.items:
            assert item.order_id == order.id
            assert item.product_id in quantities
            assert item.quantity == quantities[item.product_id]

    @pytest.mark.parametrize("quantity", [0, -1, -100])
    def test_creation_with_invalid_quantity_raises(self, quantity: int):
        with pytest.raises(InvalidOrderItemQuantity):
            Order.create(product_quantities={uuid4(): quantity})

    def test_cancellation(self):
        order = Order.create(product_quantities={uuid4(): 1})
        order.cancel()
        assert order.status == OrderStatus.CANCELLED

    def test_cancellation_generates_event(self):
        order = Order.create(product_quantities={uuid4(): 1})
        order.cancel()
        event = order._events["order.cancelled"]
        assert isinstance(event, OrderCancelled)

    def test_cancellation_twice_raises(self):
        order = Order.create(product_quantities={uuid4(): 1})
        order.cancel()
        with pytest.raises(InvalidOrderStatus):
            order.cancel()

    def test_item_creation_with_negative_quantity_raises(self):
        with pytest.raises(InvalidOrderItemQuantity):
            OrderItem.create(order_id=uuid4(), product_id=uuid4(), quantity=-1)

    def test_item_creation_with_zero_quantity_raises(self):
        with pytest.raises(InvalidOrderItemQuantity):
            OrderItem.create(order_id=uuid4(), product_id=uuid4(), quantity=0)
