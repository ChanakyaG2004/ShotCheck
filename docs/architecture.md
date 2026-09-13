# ShotCheck architecture

ShotCheck is a desktop product with a local backend. Native UI access stays in Electron; application behavior lives in Python services.

```mermaid
flowchart TD
  Electron[Electron main process] --> Preload[Restricted preload API]
  Preload --> React[React renderer]
  React -->|HTTP over loopback| API[FastAPI routes]
  API --> Services[Application services]
  Services --> SQLite[(SQLite)]
  Services --> Files[Local filesystem and thumbnail cache]
  Services --> Embeddings[EmbeddingService]
  Embeddings --> CLIP[OpenCLIP inference]
```

## Responsibilities

- Electron creates a sandboxed window with context isolation and no Node integration. It will own folder selection, Finder reveal, and the bundled backend process.
- React renders library, progress and photo state. It calls REST endpoints; it does not access the filesystem or embedding math.
- FastAPI validates requests and delegates to services. A lifespan context creates and closes the database.
- SQLite stores persistent state. WAL mode, foreign keys and a busy timeout are enabled on every connection. Sessions are short, transactional units of work.

## Initial schema

`libraries` stores a UUID, display name, unique normalized folder path, creation/update timestamps, and last successful indexing timestamp.

Later phases add photos, embeddings and indexing jobs with foreign-key relationships and deletion cascades.

## Planned indexing and search lifecycles

Indexing will create a durable job, recursively scan supported files, compare metadata, generate cached thumbnails, and call a batch-oriented embedding service. A local worker serializes jobs; the renderer polls progress. Search will call `EmbeddingService.embed_text`, rank normalized stored vectors, and return photo records.

Only `ml/openclip_model.py` will depend on OpenCLIP. Other services will use the embedding abstraction. No training or remote inference is planned.

## Process lifecycle and privacy

In development FastAPI and Electron run separately. The backend binds explicitly to `127.0.0.1`. Vite also binds to loopback. Database files live under the platform application-data directory, configurable using `SHOTCHECK_DATA_DIR`.

Production packaging will bundle Python with PyInstaller; Electron will launch it, wait for readiness, and stop it on exit. Photos will always be processed locally. Downloading pretrained model weights is separate from photo processing.

## Reference documentation

Implementation follows [Electron context isolation](https://www.electronjs.org/docs/latest/tutorial/context-isolation), [FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/), and the [OpenCLIP inference API](https://github.com/mlfoundations/open_clip).
