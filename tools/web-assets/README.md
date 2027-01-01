# Small files for the website

The originals in `backend/design` are large, 41 MB for the doors alone. This script makes the small versions that the website loads: one file with the shapes of all doors, the wood photos, a picture of every design, and the hallway with its light from `backend/design/room` (made by [tools/room](../room/README.md)).

Run it after changing a door or a wood photo. You need Docker Desktop. In the main project folder:

```bash
docker run --rm -v "$PWD":/app -w /app/tools/web-assets node:22-alpine sh -c "npm ci && npm run build"
```

It takes about a minute. Then commit `backend/design/web` and `frontend/src/webAssets.json` together.

## Add a wood photo

1. Save the photo in `backend/design/colors`. The grain must run up and down.
2. Run the command above.
3. In the admin panel, open Colors and add the color with the address `/design/colors/` and the name of the file.

## Add a door

For a door that was made from a picture and has its own frame, see [tools/room](../room/README.md). For all others:

1. Add the door to `backend/design/new_set.glb`, in the same place and size as the other doors, and call it `d_18`.
2. Calculate its light with [tools/room](../room/README.md), then run the command above.
3. Add the design to the database: open http://localhost:8000/docs, log in as admin and send `{"name": "D17 Name"}` with `POST /api/designs/door`.

## Where the other files in `frontend/public` come from

- `draco/`: unpacks the door file. From three.js 0.158, Apache License 2.0.
- `fonts/`: Vazirmatn from Fontsource 6.0.2, for English, Arabic and Persian. SIL Open Font License.

To replace one of these, give the new file a new name, because browsers keep the old one for a month.
