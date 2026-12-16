# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
from fastapi import Request
from dishka import AsyncContainer, Provider, Scope, provide, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from src.core.sqlalchemy import AsyncSessionFactory, AsyncSession
from src.core.sqlalchemy import UnitOfWork
from src.core.message_bus import MessageBus

from src.modules.market.bootstrap import MarketProvider
from src.modules.market.domain import events as market_events
from src.modules.storage.bootstrap import StorageProvider
from src.modules.storage.application import event_handlers as storage_event_handlers


event_handlers = {
    market_events.ProductCreated: [
        storage_event_handlers.product_creation,
    ],
    market_events.OrderCancelled: [
        storage_event_handlers.order_cancellation,
    ]
}


class CoreProvider(Provider):
    unit_of_work = provide(UnitOfWork, scope=Scope.REQUEST)

    @provide(scope=Scope.REQUEST)
    def sqlalchemy_async_session(self) -> AsyncSession:
        return AsyncSessionFactory()
    
    @provide(scope=Scope.REQUEST)
    def dispatcher(self, request: Request, di_container: AsyncContainer) -> MessageBus:
        return MessageBus(request=request, di_container=di_container, event_handlers=event_handlers)


container = make_async_container(
    FastapiProvider(),
    CoreProvider(),
    MarketProvider(),
    StorageProvider()
)
