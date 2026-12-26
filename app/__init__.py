import base64
import os
from datetime import date, timedelta

from dotenv import load_dotenv
from flask import Flask, Response, abort, render_template, request

from . import content, seed_data
from .db import get_db

load_dotenv()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START = date(2023, 6, 1)  # started computer science studies (shown as "years")


def _links():
    # The contact e-mail comes from the CONTACT_EMAIL setting, so it is never hard-coded in the code.
    return {
        "github": "https://github.com/vaibhavsw942",
        "linkedin": "https://www.linkedin.com/in/vaibhavsw942/",
        "instagram": "https://www.instagram.com/vaibhav._suryawanshi",
        "email": os.environ.get("CONTACT_EMAIL", "").strip(),
    }


def create_app():
    app = Flask(__name__, static_folder=os.path.join(ROOT, "public", "static"), static_url_path="/static")
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or "dev-only-change-me",
        MAX_CONTENT_LENGTH=4 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_SECURE=bool(os.environ.get("VERCEL")),
        PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    )

    from .admin import bp as admin_bp, csrf_token
    app.register_blueprint(admin_bp)
    app.jinja_env.globals["csrf_token"] = csrf_token

    def site_url():
        return (os.environ.get("SITE_URL") or request.host_url).rstrip("/")

    @app.after_request
    def headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if request.path.startswith("/admin"):
            resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.get("/")
    def home():
        projects, certs = content.public_content()
        years = max(1, (date.today() - START).days // 365)
        return render_template("index.html", projects=projects, certs=certs, stack=seed_data.TECH_STACK,
                               years=years, links=_links(), site=site_url())

    @app.get("/project/<pid>")
    def project(pid):
        projects, _ = content.public_content()
        p = next((x for x in projects if x["id"] == pid), None)
        if not p:
            abort(404)
        return render_template("project.html", p=p, links=_links(), site=site_url())

    @app.get("/file/<fid>")
    def file(fid):
        if not fid.isalnum() or len(fid) > 40:
            abort(404)
        f = get_db()["files"].find_one({"fid": fid})
        if not f:
            abort(404)
        return Response(base64.b64decode(f["data"]), mimetype=f["type"],
                        headers={"Content-Disposition": "inline", "Cache-Control": "public, max-age=31536000, immutable"})

    @app.get("/robots.txt")
    def robots():
        return Response(f"User-agent: *\nAllow: /\nDisallow: /admin\nSitemap: {site_url()}/sitemap.xml\n", mimetype="text/plain")

    @app.get("/sitemap.xml")
    def sitemap():
        projects, _ = content.public_content()
        urls = [site_url() + "/"] + [f"{site_url()}/project/{p['id']}" for p in projects]
        body = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
        return Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                        + body + "</urlset>", mimetype="application/xml")

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("404.html"), 404

    return app
