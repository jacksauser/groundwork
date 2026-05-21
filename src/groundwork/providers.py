"""A swappable model-provider interface.

The reusable pattern: the expensive external model sits behind a tiny interface,
so swapping vendors or models is a new implementation rather than a refactor; and
token usage rides back in the *same* return type, so cost tracking is centralized
and free. Parameterized over the output type ``T`` (a parsed result model, raw
text, whatever the caller wants).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class TokenUsage:
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class ProviderResult(Generic[T]):
    output: T
    usage: TokenUsage = field(default_factory=TokenUsage)


class ModelProvider(ABC, Generic[T]):
    @abstractmethod
    def invoke(self, *, prompt: str, image: bytes | None = None) -> ProviderResult[T]:
        """Call the model and return its parsed output plus token usage."""
        ...
