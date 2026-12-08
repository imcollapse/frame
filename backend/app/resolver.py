"""Bounded playback resolution for trusted, authorized provider adapters."""
import asyncio
from dataclasses import dataclass
from typing import Protocol
from time import monotonic

@dataclass(frozen=True)
class Media:
    id: str
    media_type: str
    season: int | None = None
    episode: int | None = None

@dataclass(frozen=True)
class Source:
    url: str
    format: str

class Provider(Protocol):
    name: str
    async def resolve(self, media: Media) -> list[Source]: ...

class TemporaryFailure(Exception):
    pass

@dataclass(frozen=True)
class Resolution:
    status: str
    sources: tuple[Source, ...] = ()
    provider: str | None = None

class Resolver:
    def __init__(self, providers: list[Provider], timeout: float = 3):
        self.providers = tuple(providers)
        self.timeout = timeout
        self.failures: dict[str, int] = {}
        self.blocked_until: dict[str, float] = {}

    async def resolve(self, media: Media) -> Resolution:
        unavailable = False
        for provider in self.providers:
            name = provider.name
            if self.blocked_until.get(name, 0) > monotonic():
                unavailable = True
                continue
            try:
                sources = await asyncio.wait_for(provider.resolve(media), self.timeout)
            except (TimeoutError, TemporaryFailure, OSError):
                unavailable = True
                self.failures[name] = self.failures.get(name, 0) + 1
                if self.failures[name] >= 3:
                    self.blocked_until[name] = monotonic() + 60
                    self.failures[name] = 0
                continue
            self.failures[name] = 0
            if sources:
                return Resolution("available", tuple(sources), name)
        return Resolution("temporarily_unavailable" if unavailable or not self.providers else "not_available")
