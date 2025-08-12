from pydantic import BaseModel, Field
from typing import Optional, List

class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=20, description="Full text to summarize")
    max_summary_tokens: Optional[int] = Field(200, ge=50, le=2000)
    style: Optional[str] = Field("concise", description="concise | detailed | bullet")
    include_qa: Optional[bool] = Field(False, description="Also generate 3 QA pairs")

class SubmitResponse(BaseModel):
    task_id: str

class StatusResponse(BaseModel):
    task_id: str
    status: str
    result_ready: bool

class Summary(BaseModel):
    summary: str
    highlights: List[str]
    qa_pairs: Optional[List[dict]] = None

class ResultResponse(BaseModel):
    task_id: str
    status: str
    result: Optional[Summary] = None
