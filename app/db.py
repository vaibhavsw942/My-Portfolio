"""Database layer.

MONGO_URI set  -> real MongoDB (pymongo).
MONGO_URI empty -> tiny JSON-file database with the same few methods, so the site runs locally with zero setup.
(On Vercel the disk is read-only, so there MONGO_URI is required.)
"""
import json
import os
import threading
import uuid

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _match(doc, flt):
    for k, v in (flt or {}).items():
        val = doc.get(k)
        if isinstance(v, dict) and "$ne" in v:
            if val == v["$ne"]:
                return False
        elif val != v:
            return False
    return True


class _FileStore:
    def __init__(self, path):
        self.path, self.lock, self.data = path, threading.Lock(), {}
        try:
            with open(path, encoding="utf-8") as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            self.data = {}

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, default=str)
        except OSError:
            pass  # read-only disk: keep data in memory only


class _FileCollection:
    def __init__(self, store, name):
        self.s, self.name = store, name

    @property
    def docs(self):
        return self.s.data.setdefault(self.name, {})

    def find(self, flt=None, sort=None):
        res = [dict(d) for d in self.docs.values() if _match(d, flt)]
        for key, direction in reversed(sort or []):
            res.sort(key=lambda d: (d.get(key) is None, d.get(key) if d.get(key) is not None else 0), reverse=direction < 0)
        return res

    def find_one(self, flt=None):
        r = self.find(flt)
        return r[0] if r else None

    def insert_one(self, doc):
        doc = dict(doc)
        doc.setdefault("_id", uuid.uuid4().hex)
        with self.s.lock:
            self.docs[doc["_id"]] = doc
            self.s.save()

    def update_one(self, flt, update, upsert=False):
        with self.s.lock:
            for d in self.docs.values():
                if _match(d, flt):
                    d.update(update.get("$set", {}))
                    self.s.save()
                    return
            if upsert:
                d = dict(flt)
                d.update(update.get("$set", {}))
                d["_id"] = uuid.uuid4().hex
                self.docs[d["_id"]] = d
                self.s.save()

    def delete_one(self, flt):
        with self.s.lock:
            for k, d in list(self.docs.items()):
                if _match(d, flt):
                    del self.docs[k]
                    self.s.save()
                    return

    def count_documents(self, flt=None):
        return len(self.find(flt))


class _FileDB:
    def __init__(self, path):
        self.store = _FileStore(path)

    def __getitem__(self, name):
        return _FileCollection(self.store, name)


_cached = None


def get_db():
    global _cached
    if _cached is not None:
        return _cached
    uri = os.environ.get("MONGO_URI", "").strip()
    if uri:
        from pymongo import MongoClient
        client = MongoClient(uri, maxPoolSize=5, serverSelectionTimeoutMS=6000)
        _cached = client[os.environ.get("MONGO_DB", "portfolio") or "portfolio"]
    else:
        _cached = _FileDB(os.path.join(_ROOT, "data", "local_db.json"))
    return _cached


def reset_cache():  # used by tests
    global _cached
    _cached = None
