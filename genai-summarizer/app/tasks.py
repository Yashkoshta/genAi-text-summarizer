from .celery_app import celery
from .utils import stable_hash
from .cache import cache_get, cache_set
from .config import settings
import openai, time, logging
from celery import shared_task
from .tasks import run_summary_task


log = logging.getLogger(__name__)

if settings.AI_MODE == "openai" and settings.OPENAI_API_KEY:
    openai.api_key = settings.OPENAI_API_KEY

def make_prompt(text: str, style: str, include_qa: bool, max_tokens: int) -> str:
    instructions = [
        "You are a helpful assistant that summarizes text.",
        f"Produce a JSON object with keys: 'summary' (string), 'highlights' (list of 3-6 bullets).",
    ]
    if include_qa:
        instructions.append("Also produce 'qa_pairs' which is a list of objects {question, answer}.")
    instructions.append(f"Summary style: {style}. Max summary tokens approx: {max_tokens}.")
    instructions.append("Return only JSON (no leading explanation).")
    return "\n".join(instructions) + f"\n\nInput Text:\n{text}"

@celery.task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={'max_retries':3})
def run_summary_task(self, payload: dict):
    """
    payload: {text, style, include_qa, max_summary_tokens}
    """
    key = stable_hash({"op":"summarize", **payload})
    cached = cache_get(key)
    if cached:
        log.info("cache hit for task")
        return {"cached": True, "result": cached}

    prompt = make_prompt(payload["text"], payload.get("style","concise"), payload.get("include_qa", False), payload.get("max_summary_tokens",200))

    if settings.AI_MODE == "openai":
        result = {
            "summary": payload["text"][:200] + ("..." if len(payload["text"])>200 else ""),
            "highlights": [payload["text"][:80]],
            "qa_pairs": [{"question":"What is this about?", "answer":"Short mock answer"}] if payload.get("include_qa") else None
        }
    else:
      
        resp = openai.ChatCompletion.create( # type: ignore
            model=settings.MODEL_NAME,
            messages=[{"role":"user","content":prompt}],
            max_tokens=payload.get("max_summary_tokens", 200),
            temperature=0.2,
            n=1,
            timeout=30,
        )
        text = resp["choices"][0]["message"]["content"]
     
        import json
        try:
            result = json.loads(text)
        except Exception as e:
 
            try:
                start = text.index('{')
                end = text.rindex('}') + 1
                result = json.loads(text[start:end])
            except Exception:
                raise RuntimeError(f"Failed to parse model output. Raw: {text[:300]}") from e

    cache_set(key, result)
    return {"cached": False, "result": result}
