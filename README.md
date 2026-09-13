# ShotCheck

A local desktop photo-search application for macOS. Electron hosts a React interface; a Python service owns the library database and local image processing.

## Development

Requires macOS, Node.js 22.12+ and Python 3.11.

```sh
npm install
python3.11 -m venv .venv
.venv/bin/python -m pip install -e 'apps/backend[dev]'
```

Terminal 1:

```sh
npm run backend
```

Terminal 2:

```sh
npm run dev
```

The backend listens on `127.0.0.1:8765`; Vite on `127.0.0.1:5173`. The Electron window opens automatically. SQLite is created under `~/Library/Application Support/ShotCheck/`. Override with `SHOTCHECK_DATA_DIR` when testing.

## Checks

```sh
npm run test:backend
npm run check:backend
npm run typecheck
npm run build
```

## Structure

```text
apps/desktop/   Electron, preload, React, Vite
apps/backend/   FastAPI, SQLAlchemy, services, tests
docs/           Architecture and engineering notes
scripts/        Development and distribution tooling
```

See [architecture](docs/architecture.md). Photos remain on the local filesystem; the application does not upload them.

## Implementation status

Foundation implemented. Library management, indexing, thumbnails, embeddings, search, incremental updates, and packaging are the next validated phases.

## Screenshots

Screenshots will be captured once the library and search interface is implemented.
