# Vaibhav Suryawanshi - Portfolio (Python Flask + MongoDB + HTML/CSS)

Visitors see the portfolio. Only you can open `/admin` (password) to add / edit / hide / delete
projects and certificates, upload files, or import / export CSV. Data lives in MongoDB.

## Run on your laptop (PowerShell)
```
pip install -r requirements.txt
copy .env.example .env        # then fill the values (see below)
python run.py                 # open http://127.0.0.1:5000   admin: http://127.0.0.1:5000/admin/
python -m pytest              # 8 tests
```
Without MONGO_URI the site uses a small local JSON file, so it works with zero setup.

## .env values
| Name | What |
|---|---|
| SECRET_KEY | any long random text (32+ characters), signs the login cookie |
| ADMIN_PASSWORD | your admin password (long, only you know it) |
| MONGO_URI / MONGO_DB | MongoDB Atlas connection string / database name (`portfolio`) |
| SITE_URL | final site address, used in sitemap.xml (e.g. https://yourname.vercel.app) |
| CONTACT_EMAIL | e-mail shown in the Contact section (hidden if empty) |

## Deploy on Vercel
1. Push this folder to a GitHub repo, import it in Vercel (Framework: Other). Python is detected from `index.py`.
2. Vercel > Settings > Environment Variables: add the 5 values above.
3. Atlas > Network Access: allow `0.0.0.0/0`.
4. First visit loads the starting data (DPLAC project + 18 certificates) into MongoDB automatically.

## Daily use (/admin)
- **Projects / Certificates**: `+ Add`, Edit, Hide (kept in the database, invisible to visitors), Delete.
- Choose a file to upload a certificate image / PDF or project screenshot (JPG, PNG, WEBP, PDF; under 3 MB), or paste a link.
- **CSV tab**: download blank template, fill in Excel, Import. Same id/title = update, new = add.
  `TechStack` and `Features` use `|` between values. `visible` = true/false. Examples in `csv-samples/`.
- 5 wrong passwords = 15 minute lock.

## Files
- `app/` - Flask code (`__init__.py` public pages, `admin.py` owner area, `content.py` rules + seeding, `db.py` MongoDB / local file)
- `app/templates/` - HTML, `public/static/` - CSS, JS, images, certificates, CV
- `app/seed_data.py` - starting data and tech stack list (tech stack chips are edited here)

Never put the password, SECRET_KEY or MongoDB string in screenshots, GitHub or chat.
