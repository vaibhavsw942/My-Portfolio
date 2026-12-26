import io
import re

import pytest

import app.content as content
import app.db as dbmod


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("MONGO_URI", raising=False)
    monkeypatch.setenv("ADMIN_PASSWORD", "correct horse battery")
    monkeypatch.setenv("SECRET_KEY", "x" * 32)
    monkeypatch.setattr(dbmod, "_ROOT", str(tmp_path))
    dbmod.reset_cache()
    content._seeded = False
    from app import create_app
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def token(c, path="/admin/"):
    return re.search(r'name="csrf" value="(\w+)"', c.get(path).get_data(as_text=True)).group(1)


def login(c):
    t = token(c)
    r = c.post("/admin/login", data={"csrf": t, "password": "correct horse battery"})
    assert r.status_code == 302
    return token(c)


def test_public_pages(client):
    r = client.get("/")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "DPLAC" in html and "Full Stack Data Science" in html
    assert "alarm" not in html.lower()
    assert "/admin" not in html            # admin is not linked anywhere
    assert client.get("/project/dplac").status_code == 200
    assert client.get("/project/nope").status_code == 404
    assert "Disallow: /admin" in client.get("/robots.txt").get_data(as_text=True)
    assert "/project/dplac" in client.get("/sitemap.xml").get_data(as_text=True)


def test_admin_needs_login(client):
    assert "Owner login" in client.get("/admin/").get_data(as_text=True)
    assert client.get("/admin/project/edit").status_code == 302
    assert client.post("/admin/project/save", data={"Title": "x"}).status_code == 400  # no csrf


def test_wrong_password_and_lockout(client):
    t = token(client)
    for _ in range(5):
        client.post("/admin/login", data={"csrf": t, "password": "bad"})
    client.post("/admin/login", data={"csrf": t, "password": "correct horse battery"})
    assert "Owner login" in client.get("/admin/").get_data(as_text=True)  # locked out


def test_add_hide_delete(client):
    t = login(client)
    r = client.post("/admin/certificate/save", data={"csrf": t, "Title": "New Cert", "Issuer": "X", "Date": "Dec 2026",
                    "Img": "javascript:alert(1)", "File": "https://a.com/x.pdf", "visible": "1"})
    assert r.status_code == 302
    html = client.get("/").get_data(as_text=True)
    assert "New Cert" in html and "javascript:" not in html
    client.post("/admin/certificate/toggle", data={"csrf": t, "id": "new-cert"})
    assert "New Cert" not in client.get("/").get_data(as_text=True)          # hidden from visitors
    assert "New Cert" in client.get("/admin/?tab=certificate").get_data(as_text=True)  # still visible to owner
    client.post("/admin/certificate/delete", data={"csrf": t, "id": "new-cert"})
    assert "New Cert" not in client.get("/admin/?tab=certificate").get_data(as_text=True)


def test_edit_keeps_id(client):
    t = login(client)
    client.post("/admin/project/save", data={"csrf": t, "orig_id": "dplac", "Title": "DPLAC renamed", "visible": "1",
                "TechStack": "A, B", "Features": "one\ntwo"})
    assert client.get("/project/dplac").status_code == 200
    assert "DPLAC renamed" in client.get("/project/dplac").get_data(as_text=True)


def test_csv_import_export(client):
    t = login(client)
    csv_text = ("id,Title,Description,Img,Link,Github,TechStack,Features,visible,order\n"
                "p2,Project Two,Desc,,https://x.com,Private,A|B,f1|f2,true,\n"
                ",,,,,,,,,\n"
                "p3,Hidden One,Desc,,,,A,,false,\n")
    r = client.post("/admin/csv/import", data={"csrf": t, "kind": "project", "csv": (io.BytesIO(csv_text.encode()), "p.csv")},
                    content_type="multipart/form-data")
    assert r.status_code == 302
    html = client.get("/").get_data(as_text=True)
    assert "Project Two" in html and "Hidden One" not in html
    exp = client.get("/admin/csv/export/project").get_data(as_text=True)
    assert "Project Two" in exp and "A|B" in exp and "Hidden One" in exp


def test_upload_and_serve(client):
    t = login(client)
    pdf = b"%PDF-1.4 test"
    client.post("/admin/certificate/save", data={"csrf": t, "Title": "With File", "visible": "1",
                "File_file": (io.BytesIO(pdf), "c.pdf", "application/pdf")}, content_type="multipart/form-data")
    url = re.search(r'href="(/file/\w+)"', client.get("/").get_data(as_text=True)).group(1)
    r = client.get(url)
    assert r.status_code == 200 and r.data == pdf and r.mimetype == "application/pdf"
    # fake file (svg / wrong magic bytes) refused
    client.post("/admin/certificate/save", data={"csrf": t, "Title": "Bad File", "visible": "1",
                "File_file": (io.BytesIO(b"<svg onload=alert(1)>"), "x.pdf", "application/pdf")}, content_type="multipart/form-data")
    assert "Bad File" not in client.get("/").get_data(as_text=True)


def test_db_down_falls_back(client, monkeypatch):
    monkeypatch.setattr(content, "get_db", lambda: (_ for _ in ()).throw(RuntimeError("down")))
    r = client.get("/")
    assert r.status_code == 200 and "DPLAC" in r.get_data(as_text=True)
