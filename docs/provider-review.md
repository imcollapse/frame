# Provider review

## MovieBox-API

Source: https://github.com/faisaljs/Moviebox-API
License: MIT, copyright (c) 2026 Shah Faisal. Verified upstream LICENSE (blob bb0c825449c9e81370afd4fc6dab8392fdcdfa90). Retain the full upstream notice if code is incorporated.

The README describes an unofficial private API, shared upstream across mirrors, guest authentication, and debug routes exposing tokens. These are documentation findings, not a runtime security audit. Content distribution authorization has not been established. Do not enable this provider in the public preview without authorization.

## Frame provider requirements

Use independent adapters with normalized catalog and playback models. Accept only authorized media sources. Keep credentials server-side, do not expose upstream debug endpoints, restrict network destinations, and avoid arbitrary URL proxies. Use authorized demo media for preview. Provider failures must not prevent metadata browsing. No upstream code has been copied or installed in this change.
