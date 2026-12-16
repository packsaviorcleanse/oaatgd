from src.shared.exceptions import DomainError


class InvalidProductPrice(DomainError):
    status = 400
    code = "invalid_product_price"


class InvalidOrderStatus(DomainError):
    status = 400
    code = "invalid_order_status"


class InvalidOrderItemQuantity(DomainError):
    status = 400
    code = "invalid_order_item_quantity"


class OrderNotFound(DomainError):
    status = 404
    code = "order_not_found"
