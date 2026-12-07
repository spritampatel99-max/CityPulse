"""Base class for AI providers."""
from abc import ABC, abstractmethod
from typing import Optional


class BaseAIProvider(ABC):
    name: str = ""
    requires_key: bool = True

    @abstractmethod
    def chat(self, messages: list[dict], api_key: Optional[str] = None, base_url: Optional[str] = None) -> str:
        """Return assistant response text. Raise on failure."""
        raise NotImplementedError
