"""Host-side build helpers for the first PsPy slice."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import time
from collections.abc import Iterator


@dataclass(frozen=True)
class BuildResult:
    source: Path
    digest: str
    changed: bool


def digest(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build(source: str | Path, cache_dir: str | Path = ".pspy/cache") -> BuildResult:
    source_path = Path(source)
    if not source_path.is_file():
        raise FileNotFoundError(source_path)
    cache_path = Path(cache_dir)
    cache_path.mkdir(parents=True, exist_ok=True)
    metadata = cache_path / (source_path.name + ".json")
    current = digest(source_path)
    previous = None
    if metadata.exists():
        previous = json.loads(metadata.read_text(encoding="utf-8")).get("digest")
    metadata.write_text(json.dumps({"digest": current}, indent=2) + "\n", encoding="utf-8")
    return BuildResult(source_path, current, current != previous)


def watch(path: str | Path, interval: float = 0.5) -> Iterator[BuildResult]:
    """Yield a result whenever one file changes; stop with normal generator close."""
    source = Path(path)
    last = None
    while True:
        current = digest(source)
        if current != last:
            last = current
            yield BuildResult(source, current, True)
        time.sleep(interval)
