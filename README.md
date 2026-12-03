<!-- @format -->

# SouqSmart (backend)

AI shopping assistant API for Egyptian shoppers: FastAPI + SQLite + Chroma (RAG) + LangGraph + Groq + Redis.

## Important: the catalog is SAMPLE DATA

`backend/data/catalog.csv` has real product names, but prices, specs and review excerpts are
**unverified placeholders** (the reviews were written for this project). Replace them with
verified data before real use, and update `source` / `last_updated`.

## Run locally

```bash
# Add your Groq API key to the project-root .env (or copy .env.example first)
cd backend
python -m venv .venv
venv\Scripts\activate
pip install -r requirements.txt
python -m app.database.seed          # load catalog.csv into SQLite
python -m app.tools.semantic         # build the Chroma index (downloads a ~90 MB model once)
uvicorn app.main:app --reload        # API on http://localhost:8000  (docs: /docs)
```

Set `ADMIN_PASSWORD` and a long random `JWT_SECRET` in the project-root `.env`. Follow the Google sign-in setup below to configure `GOOGLE_CLIENT_ID` and `VITE_GOOGLE_CLIENT_ID`. Add `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` to enable optional tracing. Keep both `.env` files local; never commit secrets.

Redis is optional locally (without it, no caching): `docker run -p 6379:6379 redis:7-alpine`.
The app loads `.env` from the project root. Run everything with Docker instead: `docker compose up --build`.
After editing the catalog, re-run both the seed and the index commands.

## Google sign-in setup

The frontend uses Google Identity Services to obtain an ID token, and the backend verifies it
against the same OAuth client ID. Create a Google OAuth client as follows:

1. Open the [Google Cloud Console](https://console.cloud.google.com/) and select an existing
   project or create a new one.
2. Open **Google Auth Platform**. Under **Branding**, enter the app name and required contact
   details, then save the configuration.
3. Under **Audience**, choose **External** for users outside your Google Workspace, or **Internal**
   if the app should only be available to accounts in your Workspace. If the app is in testing
   mode, add your Google account under **Test users**.
4. Open **Clients**, choose **Create client**, and select **Web application**.
5. In **Authorized JavaScript origins**, add `http://localhost:5173`. If you also open the
   frontend using `127.0.0.1`, add `http://127.0.0.1:5173` as another origin.
6. Create the client and copy its **Client ID**. This app uses the browser-based ID-token flow;
   it does not require an authorized redirect URI.
7. Add that same Client ID in both places:

   Project-root `.env`:

   ```env
   GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
   ```

   `frontend/.env.local`:

   ```env
   VITE_GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
   ```

8. Set a long, random `JWT_SECRET` in the project-root `.env`, then restart the backend and
   frontend so they load the new environment values.

The OAuth Client ID is an identifier, not a private key. Keep `JWT_SECRET`, `GROQ_API_KEY`, and
any Langfuse secret key private, and do not commit local `.env` files.

## Endpoints (`/api/v1`)

| Method | Path         | Purpose                                                  |
| ------ | ------------ | -------------------------------------------------------- |
| GET    | `/health`    | Is the API up? Is Redis / the AI key ready?              |
| POST   | `/auth/google` | Exchange a Google ID token for a signed API session      |
| GET    | `/auth/me`   | Return the signed-in user                                |
| GET    | `/products`  | Browse the catalog (`category`, `max_price`, `brand`)    |
| POST   | `/recommend` | Recommendation without AI (filters + score + comparison) |
| POST   | `/chat`      | The signed-in agent: `{"session_id": "...", "message": "..."}` |
| GET    | `/analytics` | Dashboard numbers (admin password required)              |
| GET    | `/monitoring` | Service status, recent requests and Langfuse status (admin password required) |
| GET    | `/monitoring/langfuse/check` | Test the configured Langfuse credentials (admin password required) |

## How a chat message flows

`routes/chat.py` -> cache check (`cache.py`) -> LangGraph agent (`agent/`): **understand** (AI -> JSON)
-> **search** (`tools/`: SQL filters + Chroma shortlist + score + compare) -> **answer** (AI, facts only,
then a price check) -> log (`monitoring.py`).

## Tests

`python -m pytest` runs 106 tests. They use a temporary database, a fake Redis, a fake AI and fake
embeddings, so they need no internet, key or server.
`python scripts/measure_cache.py` measures the cache speed-up against a running API.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

- Catalog: `http://localhost:5173/`
- Google sign-in is required to open chat: `http://localhost:5173/#/chat`
- Monitoring: `http://localhost:5173/#/admin`
- Admin dashboard: `http://localhost:5173/#/admin`

Architecture exports: [diagram source](docs/architecture.md), [HTML](docs/architecture.html),
[SVG image](docs/architecture.svg), and [PNG image](docs/architecture.png).
# test
