import os
import json
import hashlib
from pathlib import Path
from typing import Any, Dict

def cache_key(*args, **kwargs) -> str:
    """Gera chave de cache a partir de argumentos."""
    key = hashlib.md5(json.dumps((args, kwargs), sort_keys=True).encode()).hexdigest()
    return key

def save_cache(data: Any, key: str, cache_dir: str = "data/cache"):
    Path(cache_dir).mkdir(parents=True, exist_ok=True)
    with open(os.path.join(cache_dir, key), "w") as f:
        json.dump(data, f)

def load_cache(key: str, cache_dir: str = "data/cache") -> Any:
    path = os.path.join(cache_dir, key)
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return None