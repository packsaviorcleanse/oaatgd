# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
from dishka import Provider, Scope, provide
from src.modules.storage.infrastructure.repo import StockRepo
from src.modules.storage.entrypoints.public import StoragePublicGateway


class StorageProvider(Provider):
    stock_repo = provide(StockRepo, scope=Scope.REQUEST)
    public_gateway = provide(StoragePublicGateway, scope=Scope.REQUEST)
