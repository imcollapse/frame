# Frame playback configuration

Configure `FRAME_MEDIA_PROVIDER_URL` as a trusted HTTPS endpoint that you operate or are authorized to use. Optional `FRAME_MEDIA_PROVIDER_TOKEN` is a server-only bearer token. The endpoint receives GET query parameters `id` (movie- or tv- followed by TMDB ID), `season`, and `episode`. Return 404 for unavailable content or JSON such as:

```json
{"sources":[{"url":"https://media.example.org/film.mp4","label":"720p"}],"subtitles":[{"url":"https://media.example.org/en.vtt","language":"en","label":"English"}]}
```

Alternatively set `FRAME_AUTHORIZED_MEDIA` to a JSON object keyed by `movie-123` or `tv-123:1:2`, with the same response object as each value. Local entries take precedence. Use browser-playable MP4 sources with CORS enabled for the Frame origin, byte-range support, and WebVTT captions. URLs are exposed to the browser; do not return server credentials. The player saves progress locally, not to an account. HLS.js integration is not included. The public demo is `/player-demo`. Only supply media you are authorized to stream.
