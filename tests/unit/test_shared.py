# free signals: https://194-242-56-10.sslip.io/m/gh
import pytest
from pydantic import BaseModel, ValidationError
from src.shared.types import DomainEvent, ConsumerEvent, DomainModel
from src.shared.value_objects import Money, InvalidMoneyAmountException, Currency
from src.shared.exceptions import ApplicationError, DomainError, InfrastructureError


class EventA(DomainEvent):
    value: int


class ConsumerEventA(ConsumerEvent):
    value: int


class InvalidEventA(DomainEvent):
    value: dict


class TestEvents:
    def test_valid_serialization_from_domain_to_consumer(self):
        domain_event = EventA(value=1)
        consumer_event = ConsumerEventA.from_domain_event(domain_event)
        assert domain_event.value == consumer_event.value

    def test_invalid_serialization_from_domain_to_consumer(self):
        domain_event = InvalidEventA(value={})
        with pytest.raises(ValidationError):
            ConsumerEventA.from_domain_event(domain_event)


class TestDomainModel:
    def test_pop_events_returns_and_clears_events(self):
        model = DomainModel()
        model._events = {"event": DomainEvent()}
        events = model.pop_events()
        assert "event" in events
        assert model._events == {}

    def test_pop_events_on_empty_model_returns_empty_dict(self):
        model = DomainModel()
        events = model.pop_events()
        assert events == {}

    def test_pop_events_multiple_events(self):
        model = DomainModel()
        model._events = {
            "event1": DomainEvent(),
            "event2": DomainEvent(),
            "event3": DomainEvent(),
        }
        events = model.pop_events()
        assert "event1" in events
        assert "event2" in events
        assert "event3" in events
        assert len(events) == 3
        assert model._events == {}

    def test_pop_events_twice_second_returns_empty(self):
        model = DomainModel()
        model._events = {"event": DomainEvent()}
        first = model.pop_events()
        assert len(first) == 1
        second = model.pop_events()
        assert second == {}

    def test_pop_event_returns_and_removes_event(self):
        model = DomainModel()
        model._events = {"event": DomainEvent()}
        event = model.pop_event("event")
        assert isinstance(event, DomainEvent)
        assert "event" not in model._events

    def test_domain_event_is_pydantic_model(self):
        assert issubclass(DomainEvent, BaseModel)


class TestMoney:
    @pytest.mark.parametrize("amount", [100])
    def test_money_with_valid_amount(self, amount):
        money = Money(amount=amount, currency=Currency.UZS)
        assert money.amount == amount
        assert money.currency == Currency.UZS

    @pytest.mark.parametrize("amount", [0, -100])
    def test_money_with_invalid_amount(self, amount):
        with pytest.raises(InvalidMoneyAmountException) as exc_info:
            Money(amount=amount, currency=Currency.UZS)

        assert exc_info.value.code == "invalid_money_amount"
        assert exc_info.value.status == 400

    def test_money_composite_value_return(self):
        money = Money(amount=100, currency=Currency.UZS)
        assert money.__composite_values__() == (100, Currency.UZS)


class TestExceptions:
    def test_default_code_and_status(self):
        error = ApplicationError("Test error")

        assert error.message == "Test error"
        assert error.code == "unexpected_error"
        assert error.status == 500

    def test_override_code_and_status(self):
        error = ApplicationError(message="Test error", code="test_error", status=501)

        assert error.message == "Test error"
        assert error.code == "test_error"
        assert error.status == 501

    @pytest.mark.parametrize("subclass", [DomainError, InfrastructureError])
    def test_subclass_inherit_default_code_and_status(self, subclass):
        error = subclass("Test error")

        assert error.message == "Test error"
        assert error.code == "unexpected_error"
        assert error.status == 500
