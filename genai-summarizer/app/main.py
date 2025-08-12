from fastapi import FastAPI, HTTPException
from .schemas import SummarizeRequest, SubmitResponse, StatusResponse, ResultResponse, Summary
from .utils import stable_hash
from .cache import cache_get
from .config import settings
import logging

app = FastAPI(title="GenAI Summarizer", version="0.1.0")
log = logging.getLogger(__name__)

@app.post("/submit", response_model=SubmitResponse)
def submit_async(req: SummarizeRequest):
    from .tasks import run_summary_task  # <-- moved here
    payload = req.dict()
    task = run_summary_task.apply_async(args=[payload])
    return SubmitResponse(task_id=task.id)

@app.get("/status/{task_id}", response_model=StatusResponse)
def get_status(task_id: str):
    from .celery_app import celery
    res = celery.AsyncResult(task_id)
    return StatusResponse(task_id=task_id, status=res.status, result_ready=(res.status == "SUCCESS"))

@app.get("/result/{task_id}", response_model=ResultResponse)
def get_result(task_id: str):
    from .celery_app import celery
    res = celery.AsyncResult(task_id)
    if res.status in ("PENDING", "STARTED"):
        return ResultResponse(task_id=task_id, status=res.status, result=None)
    if res.status == "SUCCESS":
        payload = res.result
        return ResultResponse(task_id=task_id, status=res.status, result=Summary(**payload["result"]))
    raise HTTPException(status_code=400, detail=f"Task status: {res.status}, info: {res.result}")

@app.post("/summarize", response_model=Summary)
def sync_summarize(req: SummarizeRequest):
    from .tasks import run_summary_task  # <-- moved here
    payload = req.dict()
    key = stable_hash({"op": "summarize", **payload})
    cached = cache_get(key)
    if cached:
        return Summary(**cached)

    task_res = run_summary_task.apply(args=[payload])
    if task_res.successful():
        out = task_res.result["result"]
        return Summary(**out)
    else:
        raise HTTPException(status_code=500, detail="Summarization failed")
