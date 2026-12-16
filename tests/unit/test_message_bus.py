from unittest.mock import Mock, AsyncMock
from src.core.message_bus import MessageBus
from src.shared.types import DomainEvent, ConsumerEvent


class SomeDependency:
    pass


class EventA(DomainEvent):
    pass


class ConsumerEventA(ConsumerEvent):
    pass


class EventB(DomainEvent):
    pass


def make_bus(event_handlers, di_container = None, di_get_return = None):
    request = Mock()
    request.state.request_id = "req-1"
    di_container = di_container or AsyncMock()
    di_container.get.return_value = di_get_return or SomeDependency()
    bus = MessageBus(request=request, di_container=di_container, event_handlers=event_handlers)
    return bus


class TestMessageBus:
    async def test_handler_called_with_resolved_args(self):
        called_with = {}

        async def succeeding_handler(dependency: SomeDependency, event: ConsumerEventA):
            called_with["dependency"] = dependency
            called_with["event"] = event

        bus = make_bus(event_handlers={EventA: [succeeding_handler]})
        await bus.publish(EventA())
        assert isinstance(called_with["dependency"], SomeDependency)
        assert isinstance(called_with["event"], ConsumerEventA)

    async def test_handler_exception_is_caught(self):
        async def failing_handler(dependency: SomeDependency):
            raise Exception("Test")

        bus = make_bus({EventA: [failing_handler]})
        await bus.publish(EventA())

    async def test_other_handler_run_even_if_one_fails(self):
        calls = []

        async def failing_handler(dependency: SomeDependency):
            raise ValueError("boom")

        async def succeeding_handler(dependency: SomeDependency):
            calls.append(True)

        bus = make_bus(event_handlers={EventA: [failing_handler, succeeding_handler]})
        await bus.publish(EventA())
        assert calls == [True]

    async def test_no_handlers_executed_for_unregistered_event(self):
        di_container = AsyncMock()
        bus = make_bus(event_handlers={}, di_container=di_container)
        await bus.publish(EventA())
        di_container.get.assert_not_called()

    async def test_reentrant_publish_processes_via_queue_not_recursion(self):
        order = []

        async def handler_a(dependency: SomeDependency):
            order.append("a-start")
            await bus.publish(EventB())
            order.append("a-end")

        async def handler_b(dependency: SomeDependency):
            order.append("b")

        bus = make_bus({EventA: [handler_a], EventB: [handler_b]})
        await bus.publish(EventA())

        assert order == ["a-start", "a-end", "b"]
