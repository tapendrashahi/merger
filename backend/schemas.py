"""Pydantic request / response models."""

from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    file_ids: List[str]


class MergeRequest(BaseModel):
    file_ids: List[str]
    trim: Optional[List[Optional[str]]] = None   # e.g. ["0:05,1:20", null]
    transition: Literal["none", "crossfade", "fade_to_black"] = "none"
    transition_duration: float = Field(default=0.5, ge=0.1, le=5.0)
    output_filename: str = "merged_output.mp4"


class MergeResponse(BaseModel):
    job_id: str


class JobStatus(BaseModel):
    job_id: str
    status: Literal["queued", "running", "done", "error", "cancelled"]
    phase: str
    progress: int  # 0–100
    download_url: Optional[str] = None
    error: Optional[str] = None
