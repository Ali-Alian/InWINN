# InWinn Door Designer

Customers log in, choose a door design and color, see the door in a 3D room and send a request. InWinn approves or rejects it.

- `backend/`: FastAPI and PostgreSQL
- `frontend/`: React and three.js
- `docker-compose.dev.yml`: the whole app on your own computer
- `docker-compose.yml` and `Caddyfile`: the live server only

## Start the app

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/). In the project folder:

```bash
docker compose -f docker-compose.dev.yml up --build
```

- App: http://localhost:5173
- API: http://localhost:8000/docs

The first start takes a few minutes. After that, changes in the code show up by themselves. Stop the app with Ctrl+C. Your local accounts and requests are kept.

No emails are sent. They are printed in the terminal. New accounts can log in right away, because `docker-compose.dev.yml` switches the email confirmation off (`EMAIL_VERIFICATION`).

The commands below need the app to be running. Use a second terminal.

## Make an admin account

```bash
docker compose -f docker-compose.dev.yml exec backend python scripts/create_admin.py
```

## Run the test

It plays the full customer journey in its own database, so your local requests stay as they are.

```bash
docker compose -f docker-compose.dev.yml exec backend pytest
```

## Change a database table

1. Change `backend/app/models.py`.
2. Create the migration, then read the new file in `backend/migrations/versions/`:

   ```bash
   docker compose -f docker-compose.dev.yml exec backend alembic revision --autogenerate -m "what changed"
   ```

3. Apply it. This also happens at every start.

   ```bash
   docker compose -f docker-compose.dev.yml exec backend alembic upgrade head
   ```

## Add a door or a wood photo

One command makes the small files for the website from the originals: [tools/web-assets](tools/web-assets/README.md).

## Add or change text on the screen

The text is in `frontend/src/locales/`, in one file per language: `en.json`, `ar.json` and `fa.json`. `Login.jsx` shows how a page uses it.

There is no language menu yet. To see the login page in Arabic, open the browser console, type `localStorage.language = 'ar'`, press Enter and refresh the page. Use `'fa'` for Persian and `'en'` to go back.
