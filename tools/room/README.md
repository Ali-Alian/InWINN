# The hallway

These scripts build the hallway of the designer page in Blender: walls, window, floor and furniture. Blender calculates how the daylight falls into the room and on every door, and saves that light as pictures. The website only shows the pictures, so the room looks real and still runs smoothly on a phone.

- `scene.py`: what is in the room and where. Change colors, furniture and light here.
- `textures.py`: draws the wooden floor and the painting.
- `build.py`: calculates the light and saves everything in `backend/design/room/`.

Blender does not have to be installed, it comes as a Python package for Python 3.13. It is not run in Docker, because the package does not exist for Docker on a Mac with an Apple chip. In the project folder:

```bash
python3.13 -m venv ~/inwinn-room
~/inwinn-room/bin/pip install bpy==5.3.1 pillow
~/inwinn-room/bin/python tools/room/build.py look
```

The word at the end decides what happens:

- `build.py look` saves one still picture as `tools/room/look.png`, to see a change after about a minute.
- `build.py quick` calculates everything roughly, in about two minutes.
- `build.py door 17` calculates only the light on door 17, in about a minute.
- `build.py` calculates everything in full quality, in about half an hour.

## Add a door that was made from a picture

These doors are one file each, with their own frame, handle and lock. `add_door.py` makes such a file fit into the wall and saves it in `backend/design/doors/`:

```bash
~/inwinn-room/bin/python tools/room/add_door.py door_101.glb 17
~/inwinn-room/bin/python tools/room/build.py door 17
```

The number is the number of the new design. The new design also needs a row with this number as its id in the table `door_designs`, see `backend/migrations/versions/0004_natural_wood.py`.

After `quick`, `door` or the full version, run the command in [tools/web-assets](../web-assets/README.md). It makes the files for the website out of the result.
