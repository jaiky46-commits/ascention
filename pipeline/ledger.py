"""Content-addressed asset cache, keyed by a hash of the spec that produced
the asset. Re-running a stage on an unchanged brief is then a no-op; changing
one cue's text or voice only re-synthesises/re-renders that cue.

Mirrors the za-murem pipeline's ledger idea, scoped down: one JSON index
under work/<slug>/index.json, atomic writes (tmp + rename) so a killed
process cannot leave a truncated file.
"""
import hashlib
import json
import os
import tempfile


def spec_hash(spec: dict) -> str:
    canonical = json.dumps(spec, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


class Ledger:
    def __init__(self, index_path: str):
        self.path = index_path
        self.data = {}
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as f:
                self.data = json.load(f)

    def get(self, spec: dict):
        key = spec_hash(spec)
        entry = self.data.get(key)
        if entry and os.path.exists(entry["path"]):
            return entry
        return None

    def put(self, spec: dict, path: str, meta: dict | None = None):
        key = spec_hash(spec)
        self.data[key] = {"path": path, "meta": meta or {}}
        self._save()

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(self.path), suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)
