from dishka import Provider, Scope, provide
from src.modules.market.infrastructure.repo import ProductRepo, OrderRepo


class MarketProvider(Provider):
    product_repo = provide(ProductRepo, scope=Scope.REQUEST)
    order_repo = provide(OrderRepo, scope=Scope.REQUEST)
