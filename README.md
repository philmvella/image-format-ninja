# Image Format Ninja

A small Flask web app that converts images (including HEIC) to JPEG, PNG and WebP,
optionally stripping metadata, with single-file or zip downloads. Everything is
processed in memory; there is no database and no external service.

## Run it locally

You only need **Python 3.11+**. Node.js is not required (the frontend is a plain
HTML/JS template served by Flask). HEIC support comes from the `pillow-heif` wheel,
so no system image libraries need to be installed on macOS, Windows or Linux.

### Option A: uv (recommended, uses the exact locked versions)

1. Install uv: https://docs.astral.sh/uv/getting-started/installation/

   ```bash
   # macOS / Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   ```powershell
   # Windows (PowerShell)
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

2. Install dependencies. uv reads `.python-version` and downloads Python 3.11 for
   you if it isn't already installed:

   ```bash
   uv sync
   ```

3. Create your local settings file:

   ```bash
   cp .env.example .env
   ```

4. Start the app and open http://localhost:5000:

   ```bash
   uv run python app.py
   ```

### Option B: plain Python + pip

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install flask pillow pillow-heif python-dotenv
cp .env.example .env               # Windows: copy .env.example .env
python app.py
```

## Configuration (`.env`)

Settings are read from environment variables, and from a `.env` file in the project
root if one exists. Real environment variables win over `.env`. `.env` is gitignored;
`.env.example` documents every option.

| Variable | Default | Purpose |
|---|---|---|
| `HOST` | `0.0.0.0` | Interface to bind. `.env.example` uses `127.0.0.1` so only your machine can connect. |
| `PORT` | `5000` | Port to listen on. |
| `MAX_UPLOAD_MB` | `200` | Max total upload size per request (larger requests get HTTP 413). |
| `FLASK_DEBUG` | `false` | Auto-reload and in-browser debugger. Never enable on a public server. |
| `SECRET_KEY` | random per start | Not used by the app today; only needed if Flask sessions are added. |

No API keys or secrets are needed: the app makes no outbound calls.

## Notes

- Converted files are kept in process memory until the server restarts. Restart
  the app occasionally if you process a lot of images in one run.
- `python app.py` uses Flask's development server, which is fine for local use.
