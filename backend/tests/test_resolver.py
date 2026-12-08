import asyncio
import unittest
from app.resolver import Media, Source, Resolver, TemporaryFailure

class Fake:
    def __init__(self, name, result):
        self.name, self.result, self.calls = name, result, 0
    async def resolve(self, media):
        self.calls += 1
        if isinstance(self.result, Exception):
            raise self.result
        return self.result

class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_fallback(self):
        a = Fake("a", TemporaryFailure())
        b = Fake("b", [Source("https://example.org/demo.mp4", "mp4")])
        result = await Resolver([a,b]).resolve(Media("1","movie"))
        self.assertEqual(result.provider, "b")

    async def test_missing(self):
        result = await Resolver([Fake("a", [])]).resolve(Media("1","movie"))
        self.assertEqual(result.status, "not_available")

    async def test_breaker(self):
        a = Fake("a", TemporaryFailure())
        resolver = Resolver([a])
        for _ in range(4):
            result = await resolver.resolve(Media("1","movie"))
            self.assertEqual(result.status, "temporarily_unavailable")
        self.assertEqual(a.calls, 3)

    async def test_timeout(self):
        class Slow:
            name = "slow"
            async def resolve(self, media):
                await asyncio.sleep(1)
                return []
        result = await Resolver([Slow()], timeout=.01).resolve(Media("1","movie"))
        self.assertEqual(result.status, "temporarily_unavailable")
