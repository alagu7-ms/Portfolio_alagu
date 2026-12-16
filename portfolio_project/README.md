# Django Developer Portfolio

A dark, glassmorphism developer portfolio built with **Django 5/6, Bootstrap 5, Font Awesome, vanilla JS and SQLite**.
All content (profile, skills, projects, resume, certificates...) is editable from the Django admin.

**Sections:** Home, About, Skills, Education, Experience, Projects, Services, Resume, Certifications, Achievements, Testimonials, Contact.

## Project structure

```
portfolio_project/
├── manage.py
├── requirements.txt
├── .env.example            # environment variables for production
├── config/                 # settings.py, urls.py, wsgi.py, asgi.py
├── core/                   # Profile, Skill, Education, Experience, Service,
│   │                       # Certification, Achievement, Testimonial + home & resume views
│   └── management/commands/seed_demo.py   # sample content generator
├── projects/               # Project model (managed in admin)
├── contact/                # ContactMessage model, ContactForm, submit view
├── templates/
│   ├── base.html, home.html, 404.html, 500.html
│   └── includes/           # _navbar, _hero, _about, _skills, ... _contact (one per section)
├── static/
│   ├── css/style.css
│   ├── js/main.js, particles.js
│   └── images/
└── media/                  # uploads (created automatically, not in Git)
```

## Run locally (step by step)

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate            # Windows
source venv/bin/activate         # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create the database tables
python manage.py migrate

# 4. (Recommended) load sample content: profile, skills, 3 projects, sample resume PDF...
python manage.py seed_demo

# 5. Create your admin login
python manage.py createsuperuser

# 6. Start the server
python manage.py runserver
```

* Website: http://127.0.0.1:8000/
* Admin: http://127.0.0.1:8000/admin/

`python manage.py seed_demo --reset` wipes portfolio content and re-creates the samples.

## Make it yours (Django admin)

| Admin page | What to do |
|---|---|
| **Core > Profile** | Your name, role, intro, photo, About text, **resume PDF**, email, phone, social links |
| **Core > Skills** | Add/edit skills. Icon = Font Awesome classes, e.g. `fa-brands fa-python` |
| **Core > Education / Experience / Services** | Timeline, work/internship/freelance entries, services |
| **Projects > Projects** | Image, description, technologies (comma-separated), GitHub and live URLs. Untick *Is published* to hide |
| **Core > Certifications / Achievements / Testimonials** | Certificate image or PDF, achievements, client feedback with photo |
| **Contact > Contact messages** | Messages sent from the website. Use the actions to mark read/unread |

The sample data uses `Your Name`, `example.com` and generic `github.com` links. Replace them with your own.
The "Download Resume" buttons appear only after a resume PDF is uploaded.

## Tests

```bash
python manage.py check
python manage.py test
```

Covers the home page, every section, database-driven content, resume download, the contact form
(valid, empty, invalid, short, honeypot, CSRF, optional email), custom 404 and all admin pages.

## Optional: email notification for each contact message

Messages are always saved to the database. To also receive an email, set `CONTACT_NOTIFY_EMAIL`
and the SMTP variables from `.env.example`. Without them, nothing is emailed.

## Deployment guide

The project is production-ready: WhiteNoise serves static files, Gunicorn runs the app, and security
settings switch on automatically when `DEBUG=False`.

### Environment variables

| Variable | Example |
|---|---|
| `SECRET_KEY` | long random string: `python -c "import secrets; print(secrets.token_urlsafe(60))"` |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `yourdomain.com,www.yourdomain.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://yourdomain.com,https://www.yourdomain.com` |

With `DEBUG=False` the app refuses to start without a custom `SECRET_KEY`.

### Option A: Render / Railway (simplest)

1. Push to GitHub (see below).
2. Create a new **Web Service** from the repo.
3. Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
4. Start command: `gunicorn config.wsgi:application`
5. Add the environment variables above, then create an admin: open the service shell and run `python manage.py createsuperuser`.

> **Important:** these platforms have an ephemeral disk. Uploaded files (photo, resume, project images) and the
> SQLite database are lost on redeploy unless you attach a **persistent disk** (mount it for `media/` and `db.sqlite3`)
> or move to PostgreSQL + cloud storage (e.g. S3 via `django-storages`).
> Also, `MEDIA_URL` files are only served by Django while `DEBUG=True`. In production serve them with Nginx
> (below) or cloud storage. The resume download button works either way because it is served by a Django view.

### Option B: PythonAnywhere (free tier friendly)

1. Upload the code (`git clone`), create a virtualenv, `pip install -r requirements.txt`.
2. Run `migrate`, `collectstatic`, `createsuperuser` in a Bash console.
3. Web tab: set the WSGI file to use `config.settings`, add the environment variables, and add static mappings:
   `/static/` -> `.../staticfiles`, `/media/` -> `.../media`.

### Option C: Your own Linux server (Ubuntu + Nginx + Gunicorn)

```bash
sudo apt install python3-venv nginx
git clone <your-repo> && cd portfolio_project
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY=... DEBUG=False ALLOWED_HOSTS=yourdomain.com
python manage.py migrate && python manage.py collectstatic --noinput
gunicorn config.wsgi:application --bind 127.0.0.1:8000
```

Nginx server block (serve media directly; proxy the rest to Gunicorn; add HTTPS with `certbot --nginx`):

```nginx
location /media/ { alias /path/to/portfolio_project/media/; }
location / {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

Run Gunicorn under `systemd` so it restarts automatically.

## Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit: Django portfolio"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo>.git
git push -u origin main
```

`.gitignore` already excludes `db.sqlite3`, `media/`, `venv/` and `.env`.
