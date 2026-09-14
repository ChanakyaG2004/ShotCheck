from pathlib import Path

import numpy as np
from conftest import FakeEmbeddings
from fastapi.testclient import TestClient
from PIL import Image
from test_indexing import wait_for_job

from shotcheck.core.config import Settings
from shotcheck.main import create_app
from shotcheck.services.search_service import rank_vectors


def test_ranking_math() -> None:
    matrix = np.array([[1, 0], [0, 1], [-1, 0]], dtype=np.float32)
    indices, scores = rank_vectors(matrix, np.array([1, 0], dtype=np.float32), 3)
    assert indices == [0, 1, 2]
    assert scores == [1, 0, -1]


def test_search_returns_ranked_photos_and_validates_query(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    for color in ("red", "blue"):
        Image.new("RGB", (40, 20), color).save(folder / f"{color}.png")
    with TestClient(create_app(Settings(data_dir=tmp_path / "state"), FakeEmbeddings())) as client:
        library = client.post("/api/libraries", json={"folder_path": str(folder)}).json()
        prefix = f"/api/libraries/{library['id']}"
        job = client.post(f"{prefix}/index").json()
        assert wait_for_job(client, job["job_id"])["status"] == "completed"
        result = client.post(f"{prefix}/search", json={"query": "red", "limit": 1})
        assert result.status_code == 200
        assert result.json()["results"][0]["filename"] == "red.png"
        assert result.json()["searched_photos"] == 2
        assert result.json()["duration_ms"] > 0
        assert client.post(f"{prefix}/search", json={"query": "   "}).status_code == 422
        assert client.post(f"{prefix}/search", json={"query": "red", "limit": 0}).status_code == 422
