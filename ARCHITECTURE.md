# Curiosity Matters website architecture

Curiosity Matters is a server-rendered Django website for a digital product studio. It presents services, portfolio work, and team information, and accepts project inquiries. Staff manage most dynamic content and review inquiries through Django admin. This document describes the repository configuration. Live hosting and production overrides were outside the scope of verification.

## System overview

```mermaid
flowchart LR
    Visitor[Site visitor] --> Web[Gunicorn WSGI entry point]
    Staff[Staff browser] --> Web
    Web --> Django[Django URL routing and middleware]
    Django --> Agency[Agency views and templates]
    Django --> Admin[Django admin]
    Agency --> DB[(SQLite)]
    Admin --> DB
    Agency --> Console[Console email backend]
    Visitor --> CDN[Tailwind CDN and Google Fonts]
```

- [`core/`](core/) owns project settings, top-level routes, and server entry points. The deployment command uses `core.wsgi:application`.
- [`agency/`](agency/) owns public routes, views, templates, models, the contact form, and admin registrations.
- [`base.html`](agency/templates/agency/base.html) provides the shared layout and navigation. Page templates add markup, CSS, and browser-side JavaScript. The English/Swedish switch translates template strings marked for translation. Database records have no per-language fields.
- [`core/settings.py`](core/settings.py) configures Django middleware and a single SQLite database at `db.sqlite3`. The same database holds site content, inquiries, and Django authentication and session data.

## Routes and content

| Route | Behavior and data |
| --- | --- |
| `/` | Renders the first `HeroContent` row, ordered `ValueProposition` rows, and up to two featured `PortfolioProject` rows. |
| `/services/` | Renders `Service` rows, including descriptions and starting prices. |
| `/work/` | Renders all `PortfolioProject` rows. Browser-side JavaScript filters the rendered cards by Web, App, or E-commerce. |
| `/about/` | Renders `TeamMember` and `Stat` rows, both ordered by their `order` fields. |
| `/contact/` | Renders the inquiry form and reads the first `ContactPageSettings` row when present. The template provides fallback copy. |
| `/contact/success/` | Renders the confirmation page targeted by a successful form submission. |
| `/admin/` | Uses Django authentication and permissions to manage registered content and view inquiries. |

The eight agency models are independent tables without foreign-key relationships. The home and contact views read the first row of their settings tables. The schema permits multiple rows in both tables. `HeroContent` is registered in admin, while `ContactPageSettings` currently has no admin registration. [Models](agency/models.py) · [Views](agency/views.py) · [Admin](agency/admin.py)

## Contact submission

1. A visitor opens the contact page. The HTML form includes a CSRF token.
2. On POST, `ContactForm` validates the name, email, phone number, project type, and message. Invalid submissions render the contact template again with the bound form.
3. A valid submission saves a `ContactMessage` row with a creation timestamp.
4. The view builds an email addressed to `CONTACT_EMAIL`, with the visitor’s email in `Reply-To`. The default backend writes the message to process output, including the submitted contact details.
5. If the email call returns successfully, the view redirects to the confirmation page. SMTP or network failures are logged against the saved inquiry ID, and the visitor still receives confirmation.

[Form](agency/forms.py) · [Contact view](agency/views.py) · [Email settings](core/settings.py)

## Build and runtime

| Concern | Repository configuration |
| --- | --- |
| Dependencies | `requirements.txt` pins Django, Gunicorn, and other Python packages. |
| Build | `build.sh` installs dependencies, collects static files into `staticfiles/`, and applies database migrations. |
| Web process | `Procfile` declares `gunicorn core.wsgi:application`. Settings reference Render hostnames. |
| Static assets | Django collects app assets and Django admin assets. WhiteNoise serves the collected files, including the header logo, under `/static/`. |
| Database | Settings point to a repository-relative SQLite file. The file must persist across deployments to retain runtime content and inquiries. |
| Schema changes | Django migrations under `agency/migrations/` define the schema, including the contact phone number added in migration `0006`. |

For local development, install the pinned dependencies in a compatible Python environment, then run these commands from the repository root. The migration command applies schema changes to the configured database.

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Production configuration gaps

- On Render, set `SECRET_KEY` in the service environment before building or starting the app. Local development loads the repository-root `.env`. Hosted debug mode defaults to off. Set `ALLOWED_HOSTS` to override the default host list. Rotate previously committed secrets before deployment.
- Git tracks `.env` and `db.sqlite3`. The database can contain inquiries and staff account data. Keep runtime data and secrets outside version control and verify the deployed database has persistent storage and backups.
- The console email backend records inquiry contents in process output. Configure delivery and verify that a successful submission reaches the intended inbox before relying on email notifications.

[Project settings](core/settings.py) · [Build script](build.sh) · [Process declaration](Procfile)
