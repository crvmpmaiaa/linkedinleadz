import json
from pathlib import Path
from lib.cache import Cache


def test_miss_then_hit(tmp_path: Path):
    cache = Cache(tmp_path)
    calls = {"n": 0}

    def fetch():
        calls["n"] += 1
        return {"value": 42}

    r1 = cache.get_or_fetch("apollo", {"q": "lee"}, fetch)
    r2 = cache.get_or_fetch("apollo", {"q": "lee"}, fetch)

    assert r1 == {"value": 42}
    assert r2 == {"value": 42}
    assert calls["n"] == 1  # second call hit cache


def test_different_params_different_keys(tmp_path: Path):
    cache = Cache(tmp_path)
    cache.get_or_fetch("apollo", {"q": "a"}, lambda: {"x": 1})
    cache.get_or_fetch("apollo", {"q": "b"}, lambda: {"x": 2})

    files = list(tmp_path.glob("*.json"))
    assert len(files) == 2


def test_disabled_stage_bypasses_read(tmp_path: Path):
    cache = Cache(tmp_path, no_cache_stages={"apollo"})

    cache.get_or_fetch("apollo", {"q": "lee"}, lambda: {"value": 1})
    r = cache.get_or_fetch("apollo", {"q": "lee"}, lambda: {"value": 2})

    assert r == {"value": 2}  # ignored cache hit


def test_disabled_stage_still_writes(tmp_path: Path):
    cache = Cache(tmp_path, no_cache_stages={"apollo"})
    cache.get_or_fetch("apollo", {"q": "lee"}, lambda: {"value": 7})
    files = list(tmp_path.glob("*.json"))
    assert len(files) == 1


def test_no_cache_all(tmp_path: Path):
    cache = Cache(tmp_path, no_cache_all=True)
    cache.get_or_fetch("apollo", {"q": "x"}, lambda: {"v": 1})
    r = cache.get_or_fetch("apollo", {"q": "x"}, lambda: {"v": 2})
    assert r == {"v": 2}
