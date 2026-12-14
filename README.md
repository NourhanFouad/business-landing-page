# Small business landing page

A one-page site for a small business — bakery, salon, workshop, clinic — that
the owner can edit from a login page without touching code. Every word on the
page lives in a small database, so changing the tagline or the opening hours is
a form, not a deploy.

## What it does

- **The page**: hero with the business name, tagline and opening hours, an
  about block, a services grid, and a contact block with phone, email, address,
  a WhatsApp button and a message form.
- **Owner login** at `/admin`: edit the name, tagline, about text, the services
  list (one `Title|Description` per line), phone, WhatsApp number, email,
  address, hours and the brand colour. Saving updates the page immediately.
- **Messages from the site** are stored and listed for the owner, newest first.
- **No build step, no JavaScript framework, no external service.** One Flask
  app, one SQLite file, one template.

## What it does not do

- No CMS pages, no blog, no multi-language, no SEO tooling beyond the title tag.
- The contact form stores messages in the database; it does not email them.
  Adding email means calling your mail provider's API from `contact()`.
- The password is a single shared secret in `ADMIN_PASSWORD`, not per-user
  accounts. Change it before putting this anywhere real.
- No image upload for a gallery; the page is typographic on purpose.
- The business, address and phone number in the demo are sample data.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export ADMIN_PASSWORD=choose-something
python app.py            # http://127.0.0.1:5007
```

The landing page is at `/`, the owner login at `/admin`.

## Tests

```bash
PYTHONPATH=. pytest -q
```

7 tests: the page renders the stored content, the contact form saves a message,
an empty message is refused, the admin login refuses a wrong password, editing
changes the live page, the owner sees the messages, and the health endpoint.

## Layout

```
app/__init__.py          app factory, content helpers, routes
app/templates/landing.html   the page itself
app/templates/admin.html     the edit screen and the message list
app/templates/admin_login.html
tests/test_site.py
```
