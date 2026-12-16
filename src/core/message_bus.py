# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import logging
import inspect
from typing import Callable
from collections import deque
from fastapi import Request
from dishka import AsyncContainer
from src.shared.types import DomainEvent, ConsumerEvent


logger = logging.getLogger("app")


class MessageBus:
    def __init__(self, request: Request, di_container: AsyncContainer, event_handlers: dict[type[DomainEvent], list[Callable]]):
        self._request = request
        self._di_container = di_container
        self._event_handlers = event_handlers
        self._queue = deque()
        self._is_publishing = False

    async def publish(self, event: DomainEvent):
        self._queue.append(event)

        if self._is_publishing:
            return

        self._is_publishing = True
        while self._queue:
            event = self._queue.popleft()
            handlers = self._event_handlers.get(type(event), [])

            for handler in handlers:
                try:
                    args = await self._resolve(handler, event)
                    await handler(*args)
                except Exception:
                    logger.error(
                        "Failed to process event '%s'",
                        event,
                        exc_info=True,
                        extra={"request_id": self._request.state.request_id}
                    )

        self._is_publishing = False

    async def _resolve(self, handler: Callable, event: DomainEvent) -> list:
        args = []
        signature = inspect.signature(handler)
        params = signature.parameters

        for val in params.values():
            if issubclass(val.annotation, ConsumerEvent):
                validated_event = val.annotation.from_domain_event(event)
                args.append(validated_event)
            else:
                dependency = await self._di_container.get(val.annotation)
                args.append(dependency)

        return args
