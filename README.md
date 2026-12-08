# Frame

An open-source, self-hostable cinematic streaming platform in development.

Frontend: Next.js (frontend/). Backend: FastAPI (backend/). API contracts: docs/.

Only use media you are authorized to distribute. The public demo will use authorized content. No third-party provider is bundled yet.

## Backend development

```sh
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs for the implemented API. See docs/api.md for the proposed contract. License pending review.
