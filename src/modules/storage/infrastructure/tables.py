from sqlalchemy import event, Table, Column, Integer
from sqlalchemy.dialects.postgresql import UUID
from src.modules.storage.domain.models import StockItem
from src.core.sqlalchemy import metadata, mapper_registry
from src.shared.types import DomainModel


stock_item_table = Table(
    "stock_items",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("product_id", UUID(as_uuid=True), nullable=False, unique=True),
    Column("quantity", Integer, nullable=False),
)


INTEGRITY_MAPPINGS = {
    "stock_items_product_id_key": (["product_id"], "Stock item is already exists"),
}


def map_storage_tables():
    mapper_registry.map_imperatively(
        StockItem,
        stock_item_table,
    )

@event.listens_for(DomainModel, "load", propagate=True)
def on_entity_load(target, context):
    target._events = {}
