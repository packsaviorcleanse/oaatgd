# free signals: https://194-242-56-10.sslip.io/m/gh
from datetime import datetime, timezone
from sqlalchemy import event, Table, Column, String, Text, Integer, BigInteger, PrimaryKeyConstraint, ForeignKey, DateTime
from sqlalchemy.orm import relationship, composite
from sqlalchemy.dialects.postgresql import UUID
from src.modules.market.domain.models import Product, Order, OrderItem
from src.core.sqlalchemy import metadata, mapper_registry
from src.shared.types import DomainModel
from src.shared.value_objects import Money


product_table = Table(
    "products",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("name", String(200), nullable=False),
    Column("description", Text, nullable=False),
    Column("category", String, nullable=False),
    Column("price_amount", BigInteger, nullable=False),
    Column("price_currency", String, nullable=False),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True
    ),
)

order_table = Table(
    "orders",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("status", String, nullable=False),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True
    ),
)

order_item_table = Table(
    "order_items",
    metadata,
    Column(
        "order_id",
        UUID(as_uuid=True),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False
    ),
    Column(
        "product_id",
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False
    ),
    Column("quantity", Integer, nullable=False),
    PrimaryKeyConstraint("order_id", "product_id", name="pk_order_item"),
)


INTEGRITY_MAPPINGS = {
    "pk_order_item": (["order_id", "product_id"], "Order item is already exists"),
}


def map_market_tables():
    mapper_registry.map_imperatively(
        Product,
        product_table,
        properties={
            "price": composite(
                Money,
                product_table.c.price_amount,
                product_table.c.price_currency
            )
        }
    )

    mapper_registry.map_imperatively(
        Order,
        order_table,
        properties={
            "items": relationship("OrderItem", lazy="selectin", uselist=True, cascade="all, delete-orphan")
        }
    )

    mapper_registry.map_imperatively(
        OrderItem,
        order_item_table,
    )

@event.listens_for(DomainModel, "load", propagate=True)
def on_entity_load(target, context):
    target._events = {}
