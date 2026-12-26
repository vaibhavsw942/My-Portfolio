"""Hidden owner area: /admin. Visitors never see it; every change needs the admin password."""
import base64
import csv
import hashlib
import hmac
import io
import os
import secrets
import time
import uuid
from functools import wraps

from flask import (Blueprint, Response, abort, flash, redirect, render_template, request,
                   session, url_for)

from . import content
from .db import get_db

bp = Blueprint("admin", __name__, url_prefix="/admin")

MAX_FAILS, LOCK_SECONDS = 5, 15 * 60
FILE_TYPES = {"image/jpeg": b"\xff\xd8\xff", "image/png": b"\x89PNG", "image/webp": b"RIFF", "application/pdf": b"%PDF"}
MAX_FILE = 3 * 1024 * 1024  # Vercel request limit is about 4.5 MB


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


@bp.before_request
def _csrf_check():
    if request.method == "POST":
        sent = request.form.get("csrf", "")
        if not sent or not hmac.compare_digest(sent, session.get("csrf", "")):
            abort(400, "Bad or expired form. Go back, refresh the page and try again.")


def login_required(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        if not session.get("admin"):
            return redirect(url_for("admin.home"))
        return fn(*a, **kw)
    return wrapper


def _ip():
    return (request.headers.get("X-Forwarded-For") or request.remote_addr or "unknown").split(",")[0].strip()


def _digest(v):
    return hashlib.sha256(str(v).encode()).hexdigest()


def _check_password(pw):
    real = os.environ.get("ADMIN_PASSWORD", "")
    if not real:
        return False
    return hmac.compare_digest(_digest(pw), _digest(real))  # hashes: length of the real password is not leaked


# ---------- pages ----------
@bp.get("/")
def home():
    if not session.get("admin"):
        return render_template("admin/login.html", csrf=csrf_token(), configured=bool(os.environ.get("ADMIN_PASSWORD")))
    db = get_db()
    projects, certs = content.admin_content(db)
    tab = request.args.get("tab", "project")
    if tab not in ("project", "certificate", "csv"):
        tab = "project"
    return render_template("admin/home.html", csrf=csrf_token(), tab=tab, projects=projects, certs=certs, cols=content.COLS)


@bp.post("/login")
def login():
    db = get_db()
    ip = _ip()
    rec = db["login_fails"].find_one({"ip": ip})
    now = time.time()
    if rec and rec.get("count", 0) >= MAX_FAILS and now - rec.get("last", 0) < LOCK_SECONDS:
        flash("Too many wrong attempts. Try again in 15 minutes.", "err")
        return redirect(url_for("admin.home"))
    if _check_password(request.form.get("password", "")):
        db["login_fails"].delete_one({"ip": ip})
        session.clear()
        session["admin"] = True
        session.permanent = True
        return redirect(url_for("admin.home"))
    fresh = (not rec) or now - rec.get("last", 0) >= LOCK_SECONDS
    db["login_fails"].update_one({"ip": ip}, {"$set": {"count": 1 if fresh else rec["count"] + 1, "last": now}}, upsert=True)
    flash("Wrong password.", "err")
    return redirect(url_for("admin.home"))


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("admin.home"))


# ---------- edit forms ----------
def _kind(kind):
    if kind not in content.KINDS:
        abort(404)
    return kind


@bp.get("/<kind>/edit")
@login_required
def edit(kind):
    _kind(kind)
    db = get_db()
    item = {}
    iid = request.args.get("id", "")
    if iid:
        item = db[content.KINDS[kind]].find_one({"id": iid}) or {}
        item.pop("_id", None)
    return render_template(f"admin/{kind}_form.html", csrf=csrf_token(), item=item)


def _store_upload(field):
    """Save an uploaded file in the database and return its public URL ('' if none chosen)."""
    f = request.files.get(field)
    if not f or not f.filename:
        return ""
    data = f.read(MAX_FILE + 1)
    ctype = f.mimetype
    if ctype not in FILE_TYPES or not data.startswith(FILE_TYPES[ctype]):
        raise ValueError("Only JPG, PNG, WEBP or PDF files are allowed.")
    if len(data) > MAX_FILE:
        raise ValueError("File must be under 3 MB (or paste a link instead).")
    fid = uuid.uuid4().hex
    get_db()["files"].insert_one({"fid": fid, "type": ctype, "name": f.filename[:120],
                                  "data": base64.b64encode(data).decode(), "created": content._now()})
    return url_for("file", fid=fid)


@bp.post("/<kind>/save")
@login_required
def save(kind):
    _kind(kind)
    form = request.form.to_dict()
    if kind == "project":
        form["TechStack"] = [x.strip() for x in form.get("TechStack", "").split(",")]
        form["Features"] = form.get("Features", "").splitlines()
    form["visible"] = "true" if form.get("visible") else "false"
    try:
        for field in ("Img", "File"):
            up = _store_upload(field + "_file")
            if up:
                form[field] = up
    except ValueError as e:
        flash(str(e), "err")
        return redirect(request.referrer or url_for("admin.home"))
    doc, order = content.CLEANERS[kind](form)
    if doc is None:
        flash(order, "err")
        return redirect(request.referrer or url_for("admin.home"))
    db = get_db()
    content.ensure_seed(db)
    original = form.get("orig_id", "")
    if original:  # editing keeps the original id even if the title changed
        doc["id"] = original
    res = content.upsert(db, kind, doc, order)
    content.mark_seeded(db)
    flash("Saved." if res == "updated" else "Added.", "ok")
    return redirect(url_for("admin.home", tab=kind))


@bp.post("/<kind>/toggle")
@login_required
def toggle(kind):
    _kind(kind)
    col = get_db()[content.KINDS[kind]]
    item = col.find_one({"id": request.form.get("id", "")})
    if item:
        col.update_one({"id": item["id"]}, {"$set": {"visible": item.get("visible") is False}})
    return redirect(url_for("admin.home", tab=kind))


@bp.post("/<kind>/delete")
@login_required
def delete(kind):
    _kind(kind)
    get_db()[content.KINDS[kind]].delete_one({"id": request.form.get("id", "")})
    flash("Deleted.", "ok")
    return redirect(url_for("admin.home", tab=kind))


# ---------- CSV ----------
def _cell(v):
    return "|".join(v) if isinstance(v, list) else ("" if v is None else v)


@bp.get("/csv/export/<kind>")
@login_required
def csv_export(kind):
    _kind(kind)
    projects, certs = content.admin_content(get_db())
    rows = projects if kind == "project" else certs
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(content.COLS[kind])
    for r in rows:
        w.writerow([_cell(r.get(c)) for c in content.COLS[kind]])
    return Response("\ufeff" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={kind}s-export.csv"})


@bp.get("/csv/template/<kind>")
@login_required
def csv_template(kind):
    _kind(kind)
    return Response("\ufeff" + ",".join(content.COLS[kind]) + "\n", mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={kind}-template.csv"})


@bp.post("/csv/import")
@login_required
def csv_import():
    kind = _kind(request.form.get("kind", ""))
    f = request.files.get("csv")
    if not f or not f.filename:
        flash("Choose a CSV file first.", "err")
        return redirect(url_for("admin.home", tab="csv"))
    try:
        text = f.read(2_000_000).decode("utf-8-sig")
    except UnicodeDecodeError:
        flash("Save the CSV as UTF-8 and try again.", "err")
        return redirect(url_for("admin.home", tab="csv"))
    rows = list(csv.DictReader(io.StringIO(text)))[:500]
    if not rows:
        flash("No rows found. The first line must be the column names.", "err")
        return redirect(url_for("admin.home", tab="csv"))
    db = get_db()
    content.ensure_seed(db)
    out = {"added": 0, "updated": 0, "skipped": 0}
    errors = []
    for i, r in enumerate(rows, 1):
        r = {(k or "").strip(): (v or "").strip() for k, v in r.items()}
        doc, order = content.CLEANERS[kind](r)
        if doc is None:
            errors.append(f"row {i}: {order}")
            continue
        out[content.upsert(db, kind, doc, order)] += 1
    content.mark_seeded(db)
    msg = f"Import done: {out['added']} added, {out['updated']} updated."
    if errors:
        msg += f" {len(errors)} row(s) skipped ({errors[0]})."
    flash(msg, "ok")
    return redirect(url_for("admin.home", tab=kind))
