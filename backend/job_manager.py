"""Thread-safe in-memory job tracking."""

import threading
import uuid
from typing import Dict, Optional

from backend.schemas import JobStatus


class JobManager:
    def __init__(self) -> None:
        self._jobs: Dict[str, JobStatus] = {}
        self._lock = threading.Lock()

    def create_job(self) -> str:
        job_id = str(uuid.uuid4())
        with self._lock:
            self._jobs[job_id] = JobStatus(
                job_id=job_id,
                status="queued",
                phase="Queued",
                progress=0,
            )
        return job_id

    def get_job(self, job_id: str) -> Optional[JobStatus]:
        with self._lock:
            return self._jobs.get(job_id)

    def update_job(self, job_id: str, **kwargs) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return
            for key, value in kwargs.items():
                setattr(job, key, value)

    def delete_job(self, job_id: str) -> bool:
        with self._lock:
            if job_id in self._jobs:
                del self._jobs[job_id]
                return True
            return False

    def all_jobs(self) -> Dict[str, JobStatus]:
        with self._lock:
            return dict(self._jobs)


# Singleton
job_manager = JobManager()
