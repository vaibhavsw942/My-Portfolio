"""Projects and certificates: cleaning/validation, seeding, reading for visitors."""
import re
from datetime import datetime, timezone

from .db import get_db
from . import seed_data

KINDS = {"project": "projects", "certificate": "certificates"}
_seeded = False


# ---------- validation ----------
def clean_url(v, allow_private=False):
    """Only http(s) links or site paths. Blocks javascript:, data: etc."""
    s = str(v or "").strip()[:500]
    if not s:
        return ""
    if allow_private and s.lower() == "private":
        return "Private"
    if re.match(r"^https?://", s, re.I):
        return s
    if s.startswith("/") and not s.startswith("//"):
        return s
    return ""


def _text(v, n):
    return re.sub(r"\s+", " ", str(v or "")).strip()[:n]


def _list(v):
    items = v if isinstance(v, list) else str(v or "").split("|")
    return [str(x).strip()[:300] for x in items if str(x).strip()][:30]


def _bool(v, default=True):
    if v is None or v == "":
        return default
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() not in ("false", "0", "no", "n", "hide", "hidden", "off")


def _num(v):
    try:
        return float(v) if str(v).strip() != "" else None
    except (TypeError, ValueError):
        return None


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")[:60]


def clean_project(x):
    title = _text(x.get("Title"), 160)
    if not title:
        return None, "Title is required"
    return {
        "id": slugify(x.get("id")) or slugify(title) or "project",
        "Title": title,
        "Description": _text(x.get("Description"), 2000),
        "Img": clean_url(x.get("Img")),
        "Link": clean_url(x.get("Link")),
        "Github": clean_url(x.get("Github"), True),
        "TechStack": _list(x.get("TechStack")),
        "Features": _list(x.get("Features")),
        "visible": _bool(x.get("visible")),
    }, _num(x.get("order"))


def clean_certificate(x):
    title = _text(x.get("Title"), 160)
    if not title:
        return None, "Title is required"
    return {
        "id": slugify(x.get("id")) or slugify(title) or "certificate",
        "Title": title,
        "Issuer": _text(x.get("Issuer"), 160),
        "Date": _text(x.get("Date"), 40),
        "Img": clean_url(x.get("Img")),
        "File": clean_url(x.get("File")),
        "visible": _bool(x.get("visible")),
    }, _num(x.get("order"))


CLEANERS = {"project": clean_project, "certificate": clean_certificate}
COLS = {
    "project": ["id", "Title", "Description", "Img", "Link", "Github", "TechStack", "Features", "visible", "order"],
    "certificate": ["Title", "Issuer", "Date", "Img", "File", "visible", "order"],
}


# ---------- database ----------
def _now():
    return datetime.now(timezone.utc).isoformat()


def upsert(db, kind, doc, order, only_if_missing=False):
    col = db[KINDS[kind]]
    existing = col.find_one({"id": doc["id"]})
    if existing and only_if_missing:
        return "skipped"
    if existing:
        upd = dict(doc, updated=_now())
        if order is not None:
            upd["order"] = order
        col.update_one({"id": doc["id"]}, {"$set": upd})
        return "updated"
    if order is None:  # new items go to the top
        first = col.find({}, sort=[("order", 1)])
        order = (first[0].get("order", 0) - 1) if first else 0
    col.insert_one(dict(doc, order=order, created=_now(), updated=_now()))
    return "added"


def mark_seeded(db):
    db["meta"].update_one({"key": "seeded"}, {"$set": {"key": "seeded"}}, upsert=True)


def ensure_seed(db):
    """First run only: copy the starting data into the database."""
    global _seeded
    if _seeded:
        return
    if not db["meta"].find_one({"key": "seeded"}):
        for kind, rows in (("project", seed_data.PROJECTS), ("certificate", seed_data.CERTIFICATES)):
            for i, row in enumerate(rows):
                doc, _ = CLEANERS[kind](row)
                upsert(db, kind, doc, float(i), only_if_missing=True)
        mark_seeded(db)
    _seeded = True


def _strip(d):
    return {k: v for k, v in d.items() if k not in ("_id", "visible", "order", "created", "updated")}


def public_content():
    """What visitors see: only visible items. Falls back to the built-in data if the database is down."""
    try:
        db = get_db()
        ensure_seed(db)
        flt = {"visible": {"$ne": False}}
        sort = [("order", 1)]
        return ([_strip(d) for d in db["projects"].find(flt, sort=sort)],
                [_strip(d) for d in db["certificates"].find(flt, sort=sort)])
    except Exception:  # noqa: BLE001 - never show a blank/500 page to visitors
        return ([_strip(dict(p)) for p in seed_data.PROJECTS], [_strip(dict(c)) for c in seed_data.CERTIFICATES])


def admin_content(db):
    ensure_seed(db)
    sort = [("order", 1)]
    clean = lambda rows: [{k: v for k, v in d.items() if k != "_id"} for d in rows]  # noqa: E731
    return clean(db["projects"].find({}, sort=sort)), clean(db["certificates"].find({}, sort=sort))
