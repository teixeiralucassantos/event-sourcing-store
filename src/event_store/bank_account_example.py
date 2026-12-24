"""Exemplo concreto de agregado reconstruido via event sourcing: uma
conta bancaria cujo saldo e inferido inteiramente a partir dos eventos
AccountOpened/MoneyDeposited/MoneyWithdrawn, nunca armazenado
diretamente."""
from __future__ import annotations

from .event import Event


class InsufficientFundsError(ValueError):
    pass


def apply_bank_account_event(state: dict, event: Event) -> dict:
    new_state = dict(state)
    if event.event_type == "AccountOpened":
        new_state["owner"] = event.data["owner"]
        new_state["balance"] = 0.0
    elif event.event_type == "MoneyDeposited":
        new_state["balance"] = new_state.get("balance", 0.0) + event.data["amount"]
    elif event.event_type == "MoneyWithdrawn":
        new_state["balance"] = new_state.get("balance", 0.0) - event.data["amount"]
    return new_state


def validate_withdrawal(state: dict, amount: float) -> None:
    if state.get("balance", 0.0) < amount:
        raise InsufficientFundsError(f"saldo {state.get('balance', 0.0)} insuficiente para sacar {amount}")
