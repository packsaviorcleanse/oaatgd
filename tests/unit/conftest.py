# free signals: https://194-242-56-10.sslip.io/m/gh
import pytest
from collections import deque
from src.shared.types import DomainEvent


class FakeUnitOfWork:
    def __init__(self):
        self.depth = 0
        self.commited: bool = False
        self.rolled_back: bool = False

    async def __aenter__(self):
        self.depth += 1
        return

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self.depth -= 1

        if self.depth == 0:
            if exc_type is None:
                self.commited = True
            else:
                self.rolled_back = True


class FakeMessageBus:
    def __init__(self):
        self.queue = deque()

    async def publish(self, event: DomainEvent):
        self.queue.append(event)


@pytest.fixture
def uow() -> FakeUnitOfWork:
    return FakeUnitOfWork()

@pytest.fixture
def message_bus() -> FakeMessageBus:
    return FakeMessageBus()

