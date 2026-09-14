import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from shotcheck.core.errors import AppError
from shotcheck.db.database import Database
from shotcheck.db.models import ACTIVE_STATUSES, IndexingJob, JobStatus, Library, Photo, utcnow
from shotcheck.schemas.indexing import JobResponse, JobStarted
from shotcheck.services.scanner import ScanCancelled, scan_photos
from shotcheck.services.thumbnail_service import ThumbnailService

logger = logging.getLogger(__name__)


class IndexingService:
    """One local worker. Durable job records, short transactions, cooperative cancellation."""

    def __init__(self, database: Database, thumbnails: ThumbnailService):
        self.database = database
        self.thumbnails = thumbnails
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="shotcheck-index")
        self.lock = threading.Lock()
        self.cancel_events: dict[str, threading.Event] = {}
        self.closed = False
        with database.session() as session:
            for job in session.scalars(
                select(IndexingJob).where(IndexingJob.status.in_(ACTIVE_STATUSES))
            ):
                job.status = JobStatus.FAILED
                job.completed_at = utcnow()
                job.error_message = (
                    "Indexing was interrupted when ShotCheck stopped. Reindex to resume."
                )

    def start(self, library_id: str) -> JobStarted:
        with self.lock:
            if self.closed:
                raise AppError("ShotCheck is shutting down.", 503)
            try:
                with self.database.session() as session:
                    if session.get(Library, library_id) is None:
                        raise AppError("Library not found.", 404)
                    if session.scalar(
                        select(IndexingJob.id).where(
                            IndexingJob.library_id == library_id,
                            IndexingJob.status.in_(ACTIVE_STATUSES),
                        )
                    ):
                        raise AppError("This library is already being indexed.", 409)
                    job = IndexingJob(library_id=library_id)
                    session.add(job)
                    session.flush()
                    job_id = job.id
            except IntegrityError as exc:
                raise AppError("This library is already being indexed.", 409) from exc
            cancel = threading.Event()
            self.cancel_events[job_id] = cancel
            self.executor.submit(self._run, job_id, cancel)
            return JobStarted(job_id=job_id)

    def get(self, job_id: str) -> JobResponse:
        with self.database.session() as session:
            job = session.get(IndexingJob, job_id)
            if job is None:
                raise AppError("Indexing job not found.", 404)
            return JobResponse.model_validate(job)

    def cancel(self, job_id: str) -> JobResponse:
        job = self.get(job_id)
        with self.lock:
            event = self.cancel_events.get(job_id)
            if event:
                event.set()
        return job

    def close(self) -> None:
        with self.lock:
            self.closed = True
            for event in self.cancel_events.values():
                event.set()
        self.executor.shutdown(wait=True, cancel_futures=False)

    def _run(self, job_id: str, cancel: threading.Event) -> None:
        started = perf_counter()
        try:
            with self.database.session() as session:
                job = session.get(IndexingJob, job_id)
                assert job is not None
                library = session.get(Library, job.library_id)
                assert library is not None
                library_id, folder = library.id, library.folder_path
                job.status, job.started_at = JobStatus.SCANNING, utcnow()
            files = scan_photos(folder, cancel.is_set)
            with self.database.session() as session:
                job = session.get(IndexingJob, job_id)
                assert job is not None
                job.total_files, job.status = len(files), JobStatus.INDEXING
            for metadata in files:
                if cancel.is_set():
                    raise ScanCancelled()
                try:
                    with Image.open(metadata.path) as image:
                        image.load()
                        oriented = ImageOps.exif_transpose(image)
                        width, height = oriented.size
                        thumbnail = self.thumbnails.ensure(library_id, metadata, oriented)
                    with self.database.session() as session:
                        photo = session.scalar(
                            select(Photo).where(
                                Photo.library_id == library_id, Photo.path == str(metadata.path)
                            )
                        )
                        if photo is None:
                            photo = Photo(library_id=library_id, path=str(metadata.path))
                            session.add(photo)
                        photo.filename, photo.extension = metadata.filename, metadata.extension
                        photo.file_size, photo.modified_at = (
                            metadata.file_size,
                            metadata.modified_at,
                        )
                        photo.width, photo.height, photo.indexed_at = width, height, utcnow()
                        photo.thumbnail_path = str(thumbnail)
                        job = session.get(IndexingJob, job_id)
                        assert job is not None
                        job.indexed_files += 1
                        job.processed_files += 1
                except (
                    OSError,
                    ValueError,
                    UnidentifiedImageError,
                    Image.DecompressionBombError,
                ) as exc:
                    logger.warning("Skipping unreadable image %s: %s", metadata.path, exc)
                    with self.database.session() as session:
                        job = session.get(IndexingJob, job_id)
                        assert job is not None
                        job.failed_files += 1
                        job.processed_files += 1
            with self.database.session() as session:
                library = session.get(Library, library_id)
                assert library is not None
                library.last_indexed_at = utcnow()
            self._finish(job_id, JobStatus.COMPLETED, started)
        except ScanCancelled:
            self._finish(job_id, JobStatus.CANCELLED, started)
        except Exception as exc:
            logger.exception("Indexing job failed: %s", job_id)
            self._finish(job_id, JobStatus.FAILED, started, str(exc))
        finally:
            with self.lock:
                self.cancel_events.pop(job_id, None)

    def _finish(
        self, job_id: str, status: JobStatus, started: float, error: str | None = None
    ) -> None:
        with self.database.session() as session:
            job = session.get(IndexingJob, job_id)
            assert job is not None
            job.status, job.completed_at = status, utcnow()
            job.duration_seconds = perf_counter() - started
            job.error_message = error
            logger.info(
                "Job %s %s: %d/%d files in %.3fs",
                job_id,
                status,
                job.processed_files,
                job.total_files,
                job.duration_seconds,
            )
