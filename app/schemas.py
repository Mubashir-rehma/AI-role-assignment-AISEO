from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum

class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class JobInput(BaseModel):
    topic: str
    target_word_count: int = 1500
    language: str = "english"

class SerpResult(BaseModel):
    rank: int
    url: str
    title: str
    snippet: str

class JobResult(BaseModel):
    article_html: Optional[str] = None
    seo_metadata: Optional[dict] = None
    keyword_analysis: Optional[dict] = None
    internal_links: Optional[List[dict]] = None
    external_links: Optional[List[dict]] = None
    serp_data: Optional[List[SerpResult]] = None
    serp_analysis: Optional[dict] = None
    outline: Optional[dict] = None
    faq_section: Optional[List[dict]] = None
    logs: Optional[List[str]] = None
    quality_score: Optional[int] = None
    seo_validation_log: Optional[List[str]] = None

class Job(BaseModel):
    id: str
    status: JobStatus
    input: JobInput
    result: Optional[JobResult] = None
    created_at: datetime
    updated_at: datetime
