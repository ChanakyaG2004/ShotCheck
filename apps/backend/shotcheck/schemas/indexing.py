from datetime import datetime

from pydantic import BaseModel, ConfigDict

from shotcheck.db.models import JobStatus


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    library_id: str
    status: JobStatus
    total_files: int
    processed_files: int
    indexed_files: int
    skipped_files: int
    failed_files: int
    new_files: int
    updated_files: int
    deleted_files: int
    started_at: datetime | None
    completed_at: datetime | None
    error_message: str | None
    duration_seconds: float | None


class JobStarted(BaseModel):
    job_id: str
    status: JobStatus = JobStatus.QUEUED
