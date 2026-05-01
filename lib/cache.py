"""Disk-backed JSON cache keyed by sha256(stage + params)."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from typing import Any, Callable


class Cache:
    def __init__(
        self,
        cache_dir: Path,
        no_cache_stages: set[str] | None = None,
        no_cache_all: bool = False,
    ) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.no_cache_stages = no_cache_stages or set()
        self.no_cache_all = no_cache_all

    def _key(self, stage: str, params: dict) -> str:
        payload = json.dumps({"stage": stage, "params": params}, sort_keys=True)
        return hashlib.sha256(payload.encode()).hexdigest()

    def _path(self, key: str) -> Path:
        return self.cache_dir / f"{key}.json"

    def _read_disabled(self, stage: str) -> bool:
        return self.no_cache_all or stage in self.no_cache_stages

    def get_or_fetch(
        self,
        stage: str,
        params: dict,
        fetch: Callable[[], Any],
    ) -> Any:
        key = self._key(stage, params)
        path = self._path(key)
        if path.exists() and not self._read_disabled(stage):
            return json.loads(path.read_text())
        value = fetch()
        path.write_text(json.dumps(value, indent=2))
        return value
