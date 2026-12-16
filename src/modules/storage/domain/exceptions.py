# free signals: https://194-242-56-10.sslip.io/m/gh
from src.shared.exceptions import DomainError


class InvalidStockItemQuantity(DomainError):
    status = 400
    code = "invalid_stock_item_quantity"


class StockItemNotFound(DomainError):
    status = 404
    code = "stock_item_not_found"
