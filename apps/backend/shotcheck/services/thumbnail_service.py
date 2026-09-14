import hashlib
import logging
import os
import tempfile
from pathlib import Path
from time import perf_counter

from PIL import Image, ImageOps

from shotcheck.core.config import Settings
from shotcheck.services.scanner import PhotoMetadata

logger = logging.getLogger(__name__)


class ThumbnailService:
    def __init__(self, settings: Settings):
        self.cache_dir = settings.data_dir / "thumbnails"
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def cache_path(self, library_id: str, source: PhotoMetadata, size: int = 512) -> Path:
        key = hashlib.sha256(
            f"v1:{source.path}:{source.file_size}:{source.modified_at}:{size}".encode()
        ).hexdigest()
        return self.cache_dir / library_id / f"{key}.jpg"

    def ensure(
        self, library_id: str, source: PhotoMetadata, image: Image.Image, size: int = 512
    ) -> Path:
        destination = self.cache_path(library_id, source, size)
        if destination.is_file():
            return destination
        started = perf_counter()
        destination.parent.mkdir(parents=True, exist_ok=True)
        oriented = ImageOps.exif_transpose(image)
        oriented.thumbnail((size, size), Image.Resampling.LANCZOS)
        # Flatten alpha on a neutral background; cache no original EXIF/location metadata.
        if oriented.mode in ("RGBA", "LA") or "transparency" in oriented.info:
            rgba = oriented.convert("RGBA")
            rgb = Image.new("RGB", rgba.size, "#f6f5f2")
            rgb.paste(rgba, mask=rgba.getchannel("A"))
        else:
            rgb = oriented.convert("RGB")
        descriptor, temp_name = tempfile.mkstemp(dir=destination.parent, suffix=".tmp")
        try:
            with os.fdopen(descriptor, "wb") as output:
                rgb.save(output, format="JPEG", quality=85, optimize=True, exif=b"")
            os.replace(temp_name, destination)
        finally:
            Path(temp_name).unlink(missing_ok=True)
        logger.debug("Thumbnail %s created in %.3fs", destination.name, perf_counter() - started)
        return destination
