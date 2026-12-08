"""Server-side TMDB metadata client; never expose the API token."""
import asyncio
import json
import os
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

    async def request(self, path: str, **params):
        if not self.token:
            raise MetadataUnavailable("Metadata provider not configured")
        return await asyncio.to_thread(self._request, path, params)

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
