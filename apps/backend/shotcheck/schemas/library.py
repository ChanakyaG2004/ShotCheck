from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LibraryCreate(BaseModel):
    folder_path: str = Field(min_length=1, max_length=4096)
    name: str | None = Field(default=None, min_length=1, max_length=200)


class LibraryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    folder_path: str
    created_at: datetime
    updated_at: datetime
    last_indexed_at: datetime | None
    photo_count: int = 0
    index_status: str | None = None
    active_job_id: str | None = None
