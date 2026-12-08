import unittest
from unittest.mock import patch
from app.metadata import TMDB, MetadataUnavailable, MetadataNotFound

class MetadataTests(unittest.IsolatedAsyncioTestCase):
    async def test_cache(self):
        client = TMDB("test")
        with patch.object(client, "_request", return_value={"results":[]}) as upstream:
            await client.trending()
            await client.trending()
            self.assertEqual(upstream.call_count, 1)

    async def test_stale_recovery(self):
        client = TMDB("test")
        with patch.object(client, "_request", return_value={"results":[1]}):
            await client.trending()
        key = next(iter(client.cache))
        stamp, data = client.cache[key]
        client.cache[key] = (stamp-121, data)
        with patch.object(client, "_request", side_effect=MetadataUnavailable):
            self.assertEqual(await client.trending(), {"results":[1]})

    async def test_missing_not_masked(self):
        client = TMDB("test")
        with patch.object(client, "_request", side_effect=MetadataNotFound):
            with self.assertRaises(MetadataNotFound):
                await client.detail("movie", 1)
