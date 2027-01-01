# InWinn Door Designer

Customers log in, choose a door design and color, see the door in a 3D room and send a request. InWinn approves or rejects it.

- `backend/`: FastAPI and PostgreSQL
- `frontend/`: React and three.js
- `docker-compose.dev.yml`: the whole app on your own computer
- `test.sh` and `docker-compose.test.yml`: all automated tests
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

Most commands below need the app to be running. Use a second terminal.

## Settings of the live server

They are in `backend/.env` on the server, never in this repository. `backend/app/config.py` lists all of them. These two are easy to miss:

- `REQUESTS_EMAIL`: the address of InWinn that gets an email for every new request. Without it, no such email is sent.
- `FRONTEND_URL`: the address of the website. It is used for the links in emails, and only this website may use the API. Other websites can be added with `ALLOWED_ORIGINS`.

People stay logged in for 7 days (`LOGIN_DAYS`). The old setting `ACCESS_TOKEN_EXPIRE_MINUTES` is no longer used.

## Make an admin account

```bash
docker compose -f docker-compose.dev.yml exec backend python scripts/create_admin.py
```

## Languages and colors of the website

- `frontend/src/locales/`: every text on the screen, in `en.json`, `ar.json` and `fa.json`. All three files need the same entries.
- `backend/app/locales/`: emails, error messages and the PDF. The English sentence is in the code, and `ar.json` and `fa.json` translate it.
- The names of designs and colors are in the database, one column for each language.
- `frontend/src/theme.css`: all colors of the website in one place.

## Run the tests

One command tests the whole app. It needs Docker Desktop, but the app does not have to be running:

```bash
./test.sh
```

- `backend/tests/` checks every address of the API: accounts, requests, the admin panel, the catalog, the PDF, emails and the database.
- `browser-tests/` opens the finished website in a real browser and clicks through every page, also at phone size. It compares pictures of the 3D view to see that the door really changes.

The last line says "All tests passed." or which part failed. For a failed browser test there is a screenshot in `browser-tests/results/`. To test only one part, use `./test.sh backend-tests` or `./test.sh browser-tests`.

The tests have their own database and no internet, so they never touch your local requests and never send an email. GitHub runs the same command after every push and shows the result on the "Actions" page.

`xfailed` in the result counts the known bugs that are not fixed yet. Each one has a test marked with `@known_bug`. After you fix the bug, its test reports `XPASS(strict)`: delete the `@known_bug` line, and from then on the test makes sure that the bug stays away.

While the app is running, this is the fastest way to test the backend:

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

After a change to a door, calculate its light first: [tools/room](tools/room/README.md).

## Change the hallway

The room behind the door is built in Blender by a Python script: [tools/room](tools/room/README.md).

## Add or change text on the screen

The text is in `frontend/src/locales/`, in one file per language: `en.json`, `ar.json` and `fa.json`. `Login.jsx` and `Designer.jsx` show how a page uses it.

There is no language menu yet. To see the login page and the designer in Arabic, open the browser console, type `localStorage.language = 'ar'`, press Enter and refresh the page. Use `'fa'` for Persian and `'en'` to go back.
