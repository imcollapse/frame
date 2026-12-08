# API contract (draft)

Base path: `/api/v1`. JSON responses. Movie and TV identifiers are TMDB IDs; use media type alongside ID. Public catalog endpoints require no account. Private endpoints will require authenticated profile ownership.

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Liveness (implemented) |
| GET | /home | Curated shelves |
| GET | /trending | Trending titles |
| GET | /search?q=&page=1 | Search |
| GET | /discover | Filtered catalog |
| GET | /movies/{id} | Movie details |
| GET | /tv/{id} | Series details |
| GET | /tv/{id}/seasons/{season} | Episodes |
| GET | /sources/{type}/{id} | Authorized playback sources; season and episode query parameters for TV |
| GET | /profiles | User profiles |
| GET | /profiles/{id}/watchlist | Saved titles |
| GET | /profiles/{id}/progress | Continue watching |
| PUT | /profiles/{id}/progress | Playback position |

Catalog item proposal: `id` (integer), `media_type` (movie or tv), `title`, `overview`, `poster_url`, `backdrop_url`, `release_date`, `rating`. Nullable metadata fields are permitted. List responses use `items`, `page`, `total_pages`. Home uses `featured` and `shelves` (each with `id`, `title`, `items`). Playback sources include `url`, `format` (hls, dash, mp4), and optional subtitles. No arbitrary URL proxy. All routes except health are planned, not implemented.
