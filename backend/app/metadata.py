"""Server-side TMDB metadata client; never expose the API token."""
import asyncio
import json
import os
from collections import OrderedDict
from time import monotonic
from copy import deepcopy
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError

class MetadataUnavailable(Exception):
    pass

class MetadataNotFound(Exception):
    pass

class TMDB:
    def __init__(self, token: str | None = None):
        self.token = token or os.getenv("TMDB_READ_TOKEN")
        self.cache = OrderedDict()
        self.limit = asyncio.Semaphore(8)
        self.max_entries = 512

    async def request(self, path: str, **params):
        if not self.token:
            raise MetadataUnavailable("Metadata provider not configured")
        key = (path, tuple(sorted(params.items())))
        now = monotonic()
        cached = self.cache.get(key)
        if cached and now - cached[0] < 120:
            self.cache.move_to_end(key)
            return deepcopy(cached[1])
        try:
            async with self.limit:
                result = await asyncio.to_thread(self._request, path, params)
        except MetadataUnavailable:
            if cached and monotonic() - cached[0] < 3600:
                return deepcopy(cached[1])
            raise
        self.cache[key] = (monotonic(), result)
        self.cache.move_to_end(key)
        while len(self.cache) > self.max_entries:
            self.cache.popitem(last=False)
        return deepcopy(result)

    def _request(self, path, params):
        url = "https://api.themoviedb.org/3/" + path + "?" + urlencode(params)
        req = Request(url, headers={"Authorization": "Bearer " + self.token, "Accept": "application/json"})
        try:
            with urlopen(req, timeout=5) as response:
                return json.load(response)
        except HTTPError as exc:
            if exc.code == 404:
                raise MetadataNotFound() from exc
            raise MetadataUnavailable() from exc
        except (URLError, TimeoutError, ValueError) as exc:
            raise MetadataUnavailable() from exc

    async def trending(self, page: int = 1):
        return await self.request("trending/all/week", page=page)

    async def search(self, query: str, page: int = 1):
        return await self.request("search/multi", query=query, page=page, include_adult="false")

    async def detail(self, media_type: str, media_id: int):
        if media_type not in ("movie", "tv") or media_id <= 0:
            raise ValueError("Invalid media identifier")
        return await self.request(f"{media_type}/{media_id}")
