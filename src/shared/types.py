from dataclasses import dataclass, field
from pydantic import BaseModel


class Command(BaseModel):
    pass


class Query(BaseModel):
    pass


class Event(BaseModel):
    def __str__(self):
        return self.__class__.__name__


class DomainEvent(Event):
    pass


class ConsumerEvent(Event):
    @classmethod
    def from_domain_event(cls, event: DomainEvent):
        return cls.model_validate(event, from_attributes=True)


@dataclass
class DomainModel:
    _events: dict[str, DomainEvent] = field(default_factory=dict, init=False)

    def pop_event(self, key: str) -> DomainEvent:
        return self._events.pop(key)

    def pop_events(self) -> dict[str, DomainEvent]:
        events = self._events
        self._events = {}
        return events
