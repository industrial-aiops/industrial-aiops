"""Experimental synthetic-only lab evidence checks; no CLI/MCP or real adapter."""

from .contract import ContractError, loads, validate_fixture
from .evaluator import assess

__all__ = ["ContractError", "assess", "loads", "validate_fixture"]
