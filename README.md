# InWinn Door Designer

Customers log in, choose a door design and color, see the door in a 3D room and send a request. InWinn approves or rejects it.

- `backend/`: FastAPI and PostgreSQL
- `frontend/`: React and three.js
- `docker-compose.dev.yml`: the whole app on your own computer
- `test.sh` and `docker-compose.test.yml`: all automated tests
- `docker-compose.yml`, `Caddyfile` and `.env.example`: the live server only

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

## Make an admin account

```bash
docker compose -f docker-compose.dev.yml exec backend python scripts/create_admin.py
```

## Languages and colors of the website

- `frontend/src/locales/`: every text on the screen, in `en.json`, `ar.json` and `fa.json`. All three files need the same entries.
- `backend/app/locales/`: emails, error messages and the PDF. The English sentence is in the code, and `ar.json` and `fa.json` translate it.
- The names of designs and colors are in the database, one column for each language.
- `frontend/src/legal/`: the terms and the privacy policy, one file for each language. The official details of InWinn are in `company.json` there.
- `frontend/src/theme.css`: all colors of the website in one place.

## Run the tests

One command tests the whole app. It needs Docker Desktop, but the app does not have to be running:

```bash
./test.sh
```

- `backend/tests/` checks every address of the API: accounts, requests, the admin panel, the catalog, the PDF, emails and the database.
- `browser-tests/` opens the finished website in a real browser and clicks through every page, also at phone size. It compares pictures of the 3D view to see that the door really changes.
- `./test.sh` also starts everything as on the live server, with made-up settings, and `backend/tests/live_setup.py` visits the website there.

The last line says "All tests passed." or which part failed. For a failed browser test there is a screenshot in `browser-tests/results/`. To test only one part, use `./test.sh backend-tests`, `./test.sh browser-tests` or `./test.sh live-setup`.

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

## The live server

InWinn shares the server with other websites. One Caddy in `/opt/shared-caddy` has the ports 80 and 443, takes care of https for all of them, and sends every visitor to the right website. They all meet in the Docker network `inwinn_default`. InWinn made that network before the others came, so never remove it.

InWinn needs Docker 25 or newer and 1 GB of free memory. The address in `.env` must already lead to the server (an A record with its IP address), because the shared Caddy gets the certificate for https in step 4.

### First start

1. Get the code:

   ```bash
   git clone https://github.com/Ali-Alian/InWINN.git && cd InWINN
   ```

2. Make the settings. This fills in two random passwords. Enter the rest yourself, `.env.example` explains each line.

   ```bash
   sed "s/^DB_PASSWORD=/&$(openssl rand -hex 24)/; s/^SECRET_KEY=/&$(openssl rand -hex 32)/" .env.example > .env
   chmod 600 .env
   nano .env
   ```

   All other settings are in `backend/app/config.py`. To change one of them on the live server, add it to `docker-compose.yml`.

3. Start everything. This takes a few minutes and fills the catalog of a new database by itself.

   ```bash
   docker compose up -d --build --wait
   ```

4. Tell the shared Caddy about InWinn. Add this to `/opt/shared-caddy/conf/Caddyfile`, and also to the project where that folder comes from:

   ```
   inwinn.achomi.net {
   	reverse_proxy inwinn-proxy-1:80
   }
   ```

   Then let it read the file. When there is a mistake in it, Caddy says so and keeps the old rules. Correct it right away, because after a restart of the server none of the websites would open.

   ```bash
   docker exec shared-caddy-caddy-1 caddy reload --config /etc/caddy/Caddyfile
   ```

   This looks at the website like a visitor. The last line must be "The live setup works."

   ```bash
   docker compose exec backend python -m tests.live_setup
   ```

5. Make the admin account of InWinn:

   ```bash
   docker compose exec backend python scripts/create_admin.py
   ```

6. Open the website and register with a real email address. If no email arrives, this shows why:

   ```bash
   docker compose logs backend | grep "Email failed"
   ```

### New version

The website is away for a few seconds, and the tables of the database are updated by themselves. These commands also bring the security updates for Python, Node, PostgreSQL and Caddy, so use them about once a month, even when nothing in the app has changed.

```bash
git pull
docker compose build --pull
docker compose pull --ignore-buildable
docker compose up -d --wait
docker image prune -f --filter label=com.docker.compose.project=inwinn  # only the old versions of InWinn
```

### Something does not work

```bash
docker compose ps -a
docker compose logs --tail 50 backend
```

### Backups

Every day the whole database is saved in the folder `backups`, in one file for each day of the week. Copy one to another computer from time to time, because they are lost together with the server.

This puts a backup back. Everything that came later is gone.

```bash
docker compose stop backend
docker compose exec -T db pg_restore -U postgres -d door_designer --clean --if-exists --single-transaction < backups/Friday.dump
docker compose up -d --wait
```

A new server first needs the shared Caddy and its network (`docker network create inwinn_default`). Then make the first start there and put the backup back in the same way.

### New password for the database

A database keeps its old password when `DB_PASSWORD` in `.env` changes. This is also needed once for a database from before `.env` existed.

```bash
docker compose up -d --wait db
docker compose exec db sh -c "psql -U postgres -c \"ALTER USER postgres PASSWORD '\$POSTGRES_PASSWORD'\""
docker compose up -d --build --wait
```
