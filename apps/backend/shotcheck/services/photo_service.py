import base64
import binascii
import json
from pathlib import Path

from PIL import Image
from sqlalchemy import and_, func, or_, select

from shotcheck.core.errors import AppError
from shotcheck.db.database import Database
from shotcheck.db.models import Library, Photo
from shotcheck.schemas.photo import PhotoPage, PhotoResponse
from shotcheck.services.image_loader import open_photo
from shotcheck.services.scanner import PhotoMetadata
from shotcheck.services.thumbnail_service import ThumbnailService


def photo_response(photo: Photo) -> PhotoResponse:
    version = f"{photo.modified_at}-{photo.file_size}"
    return PhotoResponse(
        id=photo.id,
        filename=photo.filename,
        original_path=photo.path,
        width=photo.width,
        height=photo.height,
        thumbnail_url=f"/api/photos/{photo.id}/thumbnail?v={version}",
        preview_url=f"/api/photos/{photo.id}/preview?v={version}",
    )


def encode_cursor(photo: Photo) -> str:
    raw = json.dumps([photo.filename, photo.id], ensure_ascii=False).encode()
    return base64.urlsafe_b64encode(raw).decode()


def decode_cursor(cursor: str) -> tuple[str, str]:
    try:
        value = json.loads(base64.urlsafe_b64decode(cursor.encode()))
        if (
            isinstance(value, list)
            and len(value) == 2
            and all(isinstance(part, str) for part in value)
        ):
            return value[0], value[1]
    except (binascii.Error, UnicodeDecodeError, ValueError):
        pass
    raise AppError("Invalid page cursor. Reload the library.", 400)


class PhotoService:
    def __init__(self, database: Database, thumbnails: ThumbnailService):
        self.database, self.thumbnails = database, thumbnails

    def list(
        self, library_id: str, offset: int, limit: int, cursor: str | None = None
    ) -> PhotoPage:
        """Gallery page ordered by (filename, id). A cursor (keyset) takes precedence
        over offset and stays efficient and stable for large libraries."""
        with self.database.session() as session:
            if session.get(Library, library_id) is None:
                raise AppError("Library not found.", 404)
            total = (
                session.scalar(select(func.count(Photo.id)).where(Photo.library_id == library_id))
                or 0
            )
            statement = select(Photo).where(Photo.library_id == library_id)
            if cursor:
                after_name, after_id = decode_cursor(cursor)
                statement = statement.where(
                    or_(
                        Photo.filename > after_name,
                        and_(Photo.filename == after_name, Photo.id > after_id),
                    )
                )
            else:
                statement = statement.offset(offset)
            photos = list(
                session.scalars(statement.order_by(Photo.filename, Photo.id).limit(limit + 1))
            )
            has_more = len(photos) > limit
            photos = photos[:limit]
            return PhotoPage(
                items=[photo_response(photo) for photo in photos],
                total=total,
                offset=offset,
                limit=limit,
                next_cursor=encode_cursor(photos[-1]) if has_more else None,
            )

    def get(self, photo_id: str) -> PhotoResponse:
        return photo_response(self._photo(photo_id))

    def _photo(self, photo_id: str) -> Photo:
        with self.database.session() as session:
            photo = session.get(Photo, photo_id)
            if photo is None:
                raise AppError("Photo not found.", 404)
            return photo

    def image_path(self, photo_id: str, preview: bool = False) -> Path:
        photo = self._photo(photo_id)
        metadata = PhotoMetadata(
            Path(photo.path), photo.filename, photo.extension, photo.file_size, photo.modified_at
        )
        destination = self.thumbnails.cache_path(
            photo.library_id, metadata, 1600 if preview else 512
        )
        if destination.is_file():
            return destination
        try:
            source = self.original_path(photo_id)
            if PhotoMetadata.from_path(source) != metadata:
                raise AppError("This photo changed. Reindex the library to update it.", 409)
            # open_photo renders RAW files; Pillow alone cannot read CR3/NEF/ARW/etc.
            with open_photo(source) as image:
                return self.thumbnails.ensure(
                    photo.library_id, metadata, image, 1600 if preview else 512
                )
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            raise AppError(
                "Cannot read this photo. Reindex or check folder permissions.", 404
            ) from exc

    def original_path(self, photo_id: str) -> Path:
        photo = self._photo(photo_id)
        with self.database.session() as session:
            library = session.get(Library, photo.library_id)
            assert library is not None
            root = Path(library.folder_path).resolve()
        try:
            path = Path(photo.path).resolve(strict=True)
            if not path.is_relative_to(root) or not path.is_file():
                raise AppError("Original photo is no longer inside this library.", 403)
            return path
        except OSError as exc:
            raise AppError("The original photo is unavailable. Check its folder.", 404) from exc
