import hashlib
import json
from typing import Any

def stable_hash(obj: Any) -> str:
    """
    Create a stable SHA256 hex digest from a JSON-serializable object.
    Normalizes keys & whitespace to ensure repeat requests map to same key.
    """
    j = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(j.encode("utf-8")).hexdigest()
