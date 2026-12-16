import pytest
from uuid import uuid4, UUID
from src.modules.storage.domain.models import StockItem
from src.modules.storage.domain.exceptions import InvalidStockItemQuantity


class TestStockItem:
    def test_register_creates_with_zero_quantity(self):
        product_id = uuid4()
        stock_item = StockItem.register(product_id=product_id)
        assert stock_item.quantity == 0
        assert isinstance(stock_item.id, UUID)
        assert stock_item.product_id == product_id
    
    
    def test_replenish_increases_quantity(self):
        stock_item = StockItem.register(product_id=uuid4())
        stock_item.replenish(10)
        assert stock_item.quantity == 10
    
    
    def test_replenish_multiple_times(self):
        stock_item = StockItem.register(product_id=uuid4())
        stock_item.replenish(5)
        stock_item.replenish(3)
        assert stock_item.quantity == 8
    
    
    def test_replenish_zero_raises(self):
        stock_item = StockItem.register(product_id=uuid4())
        with pytest.raises(InvalidStockItemQuantity):
            stock_item.replenish(0)
    
    
    def test_replenish_negative_raises(self):
        stock_item = StockItem.register(product_id=uuid4())
        with pytest.raises(InvalidStockItemQuantity):
            stock_item.replenish(-1)
    
    
    def test_reserve_decreases_quantity(self):
        stock_item = StockItem.register(product_id=uuid4())
        stock_item.replenish(10)
        stock_item.reserve(3)
        assert stock_item.quantity == 7
    
    
    def test_reserve_exact_amount(self):
        stock_item = StockItem.register(product_id=uuid4())
        stock_item.replenish(5)
        stock_item.reserve(5)
        assert stock_item.quantity == 0
    
    
    def test_reserve_zero_raises(self):
        stock_item = StockItem.register(product_id=uuid4())
        stock_item.replenish(5)
        with pytest.raises(InvalidStockItemQuantity):
            stock_item.reserve(0)
    
    
    def test_reserve_negative_raises(self):
        stock_item = StockItem.register(product_id=uuid4())
        stock_item.replenish(5)
        with pytest.raises(InvalidStockItemQuantity):
            stock_item.reserve(-1)
    
    
    def test_reserve_exceeds_available_raises(self):
        stock_item = StockItem.register(product_id=uuid4())
        stock_item.replenish(5)
        with pytest.raises(InvalidStockItemQuantity):
            stock_item.reserve(10)
