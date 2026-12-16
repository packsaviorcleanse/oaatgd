# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
from enum import StrEnum
from src.shared.exceptions import DomainError


class Currency(StrEnum):
    UZS = "uzs"


class InvalidMoneyAmountException(DomainError):
    status = 400
    code = "invalid_money_amount"

class Money:
    def __init__(self, amount: int, currency: Currency):
        if amount <= 0:
            raise InvalidMoneyAmountException(
                f"Money amount must be greater than zero, got {amount} instead"
            )
        self.amount = amount
        self.currency = currency

    def __composite_values__(self):
        return self.amount, self.currency
