"""One lock and a durable roll-forward journal for repository mutations.

Readers must enter Store before opening ledgers. A committed transaction is
replayed after interruption; staged content is verified before any replacement.
"""
from contextlib import AbstractContextManager
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
from functools import lru_cache

from filelock import FileLock


@lru_cache(maxsize=128)
def writer_lock(path):
    return FileLock(path, timeout=60)


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       indent=2) + "\n").encode("utf-8")


def digest(content):
    return hashlib.sha256(content).hexdigest()


def request(store, key, operation, payload):
    if not key:
        raise ValueError("An idempotency key is required")
    requests = store.read_json("data/idempotency.json", {})
    input_hash = digest(encode([operation, payload]))
    existing = requests.get(key)
    if existing and existing["input_hash"] != input_hash:
        raise ValueError("Idempotency key was already used with different input")
    return requests, input_hash, existing["result"] if existing else None


def csv_bytes(rows, fields):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def atomic(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".tj-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def immutable(path, content):
    """Exclusive creation prevents even concurrent writers overwriting evidence."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("xb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
    except FileExistsError:
        if path.read_bytes() != content:
            raise ValueError(f"Immutable content collision: {path}")
    return path


class Store(AbstractContextManager):
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.control = self.root / ".tj"
        self.control.mkdir(parents=True, exist_ok=True)
        self.lock = writer_lock(str(self.control / "writer.lock"))

    def path(self, name):
        path = (self.root / name).resolve()
        if not path.is_relative_to(self.root) or path.is_relative_to(self.root / ".git"):
            raise ValueError("Path escapes repository data boundary")
        return path

    def __enter__(self):
        self.lock.acquire()
        try:
            self.recover()
        except BaseException:
            self.lock.release()
            raise
        return self

    def __exit__(self, *args):
        self.lock.release()

    def recover(self):
        journal = self.control / "transaction.json"
        if not journal.exists():
            return
        transaction = json.loads(journal.read_text(encoding="utf-8"))
        staged = []
        for entry in transaction:
            content = bytes.fromhex(entry["content"])
            if digest(content) != entry["sha256"]:
                raise ValueError("Recovery journal checksum mismatch")
            staged.append((self.path(entry["path"]), content))
        for path, content in staged:
            atomic(path, content)
        journal.unlink()

    def read_json(self, path, default=None):
        target = self.path(path)
        return json.loads(target.read_text(encoding="utf-8")) if target.exists() else default

    def read_csv(self, path):
        target = self.path(path)
        if not target.exists():
            return [], []
        with target.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            return list(reader.fieldnames or []), list(reader)

    def commit(self, changes, *, dry_run=False):
        transaction = [{"path": str(self.path(path).relative_to(self.root)).replace("\\", "/"),
                        "sha256": digest(content), "content": content.hex()}
                       for path, content in sorted(changes.items())]
        if not dry_run:
            atomic(self.control / "transaction.json", encode(transaction))
            self.recover()
        return {entry["path"]: entry["sha256"] for entry in transaction}
