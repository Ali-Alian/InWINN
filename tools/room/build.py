"""Builds the hallway in Blender and saves its light as pictures, so that the website only has to show them.

    python build.py          everything, about half an hour
    python build.py quick    rough light in a few minutes, to try something out
    python build.py look     only a still picture: look.png
    python build.py door 17  only the light on design 17, in a minute or two

It reads backend/design/new_set.glb and writes backend/design/room/. Afterwards run tools/web-assets,
which makes the files for the website out of it. README.md shows the commands.
"""
import json
import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from PIL import Image

import scene
import textures

DESIGN = Path(__file__).resolve().parents[2] / "backend/design"
ROOM = DESIGN / "room"
MODE = (sys.argv[1:] or ["full"])[0] if __name__ == "__main__" else "full"
SAMPLES = {"full": 64, "door": 64, "quick": 8, "look": 48}[MODE]
SHRINK = {"full": 1, "door": 1, "quick": 2, "look": 1}[MODE]
GRAY = 0.4  # color of the floor and the door while their light is calculated
WIDE, TOP = 0.956, 2.123  # outside measures of the door frame in meters
STANDARD = ("frame", "frame_2")  # for all designs that do not bring their own frame
METAL = ("top_hinges", "center_hinges", "bottom_hinges", "door_handel")
SEEN = 0.8  # the website shows everything brighter than this as white, so the pictures need not go further
strength = {}  # the light value that full white in a picture stands for


def only(*things):
    bpy.ops.object.select_all(action="DESELECT")
    for thing in things:
        thing.select_set(True)
    bpy.context.view_layer.objects.active = things[0]


def finish(parts, name):
    """Turns the parts of a group into one mesh."""
    for part in parts:
        only(part)
        if part.modifiers:
            bpy.ops.object.convert(target="MESH")
        if "place" in part:
            scene.shape_cushion(part)
    only(*parts)
    bpy.ops.object.join()
    parts[0].name = name
    return parts[0]


def unfold(thing, gap):
    """Gives every face its own place in the picture of light."""
    data = thing.data
    light = data.uv_layers.new(name="light")
    data.uv_layers.active = light
    only(thing)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=gap, area_weight=0.5, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def light_picture(name, things, width, height, passes):
    """Calculates the light on things and returns it as a picture of decimal numbers."""
    width, height = width // SHRINK, height // SHRINK
    image = bpy.data.images.new(name, width, height, alpha=True, float_buffer=True)
    image.generated_color = (0, 0, 0, 0)
    for paint in {slot.material for thing in things for slot in thing.material_slots}:
        nodes = paint.node_tree.nodes
        target = nodes.get("target") or nodes.new("ShaderNodeTexImage")
        target.name, target.image = "target", image
        nodes.active = target
        for node in nodes:
            node.select = node == target
    only(*things)
    bpy.ops.object.bake(type="COMBINED", pass_filter=passes, margin=6, margin_type="EXTEND", use_clear=True)
    pixels = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape(height, width, 4)[::-1, :, :3]


def save(name, light, most, quality=88):
    """Saves light as a WebP picture. Full white stands for light as strong as most."""
    value = (light / most).clip(0, 1)
    value = np.where(value <= 0.0031308, value * 12.92, 1.055 * value ** (1 / 2.4) - 0.055)
    ROOM.mkdir(exist_ok=True)
    Image.fromarray((value * 255 + 0.5).astype("uint8")).save(ROOM / f"{name}.webp", quality=quality, method=6)
    strength[name] = round(most, 4)
    print(f"  {name}.webp  {(ROOM / f'{name}.webp').stat().st_size // 1024} KB, white = {most:.2f}", flush=True)


def deepen(light, amount=0.9):
    """Makes the shadows in the grooves clearer, otherwise a white door looks flat on a screen.

    Also takes out most of the blue of the sky, so that the door keeps its own color.
    """
    gray = light.mean(axis=2)
    light = light * 0.35 + gray[..., None] * 0.65
    around = gray
    radius = light.shape[1] // 24
    for _ in range(2):  # the average of the surroundings, first up and down, then sideways
        padded = np.pad(around, ((radius + 1, radius), (0, 0)), mode="edge").cumsum(axis=0)
        around = ((padded[2 * radius + 1:] - padded[:-2 * radius - 1]) / (2 * radius + 1)).T
    return light * ((gray + 1e-4) / (around + 1e-4)).clip(0.3, 1.6)[..., None] ** amount


def export(things, file, colors=False):
    only(*things)
    bpy.ops.export_scene.gltf(filepath=str(file), use_selection=True, export_materials="NONE", export_animations=False,
                              export_vertex_color="ACTIVE" if colors else "NONE", export_all_vertex_colors=False, export_yup=True)


def camera(place, towards, width):
    data = bpy.data.cameras.new("camera")
    data.angle = math.radians(width)
    made = bpy.data.objects.new("camera", data)
    bpy.context.collection.objects.link(made)
    made.location = scene.at(*place)
    made.rotation_euler = (scene.at(*towards) - scene.at(*place)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = made
    return data


def plain_gray():
    made = scene.material("gray", "#000000")
    nodes = made.node_tree
    flat = nodes.nodes.new("ShaderNodeBsdfDiffuse")
    flat.inputs[0].default_value = (GRAY, GRAY, GRAY, 1)
    nodes.links.new(flat.outputs[0], nodes.nodes["Material Output"].inputs[0])
    return made


def photograph(folder, width, height):
    """What the camera sees, as decimal numbers."""
    render = bpy.context.scene.render
    render.resolution_x, render.resolution_y = width, height
    render.image_settings.file_format, render.image_settings.color_depth = "OPEN_EXR", "32"
    render.filepath = str(folder / "photo.exr")
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(render.filepath)
    image.colorspace_settings.name = "Non-Color"
    pixels = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return pixels.reshape(height, width, 4)[::-1, :, :3]


def is_metal(part):
    return part in METAL or part.endswith(("_handle", "_lock"))


def parts_of(design, door):
    """A design from a picture has its own frame and handle, such as d17_frame. The others share one."""
    own = [part for part in door if part.startswith(design.replace("_", "") + "_")]
    return [design, *(own or (*STANDARD, *METAL))]


def light_in_room(folder, groups, door, gray, floor_picture):
    print("Room", flush=True)
    everything = {"EMIT", "DIRECT", "INDIRECT", "DIFFUSE", "TRANSMISSION"}
    unfold(groups["walls"], 0.004)
    save("walls", light_picture("walls", [groups["walls"]], 2048, 2048, everything), SEEN, quality=95)
    unfold(groups["furniture"], 0.002)
    save("furniture", light_picture("furniture", [groups["furniture"]], 2048, 2048, everything), SEEN)
    room_parts = groups["furniture"].data.uv_layers
    room_parts.remove(room_parts["picture"])  # the painting is in the picture of light now
    floor = groups["floor"]
    floor.data.uv_layers.active = floor.data.uv_layers.new(name="light")
    for loop in floor.data.loops:
        place = floor.data.vertices[loop.vertex_index].co
        floor.data.uv_layers["light"].data[loop.index].uv = (
            (place.x - scene.LEFT) / (scene.RIGHT - scene.LEFT), (place.y + scene.BACK) / (scene.BACK - scene.WALL + 0.005))
    floor.data.materials[0] = gray
    save("floor", light_picture("floor", [floor], 1024, 680, everything) / GRAY, SEEN * 2, quality=95)
    floor_picture.save(ROOM / "floor-wood.webp", quality=82, method=6)

    # Curtains and leaves have thousands of small faces, so their light is stored in the corners
    soft = groups["soft"]
    soft.data.color_attributes.active_color = soft.data.color_attributes.new("light", "FLOAT_COLOR", "POINT")
    bpy.context.scene.cycles.samples = SAMPLES * 4
    only(soft)
    bpy.ops.object.bake(type="COMBINED", pass_filter=everything, target="VERTEX_COLORS")
    bpy.context.scene.cycles.samples = SAMPLES
    light = np.empty(len(soft.data.vertices) * 4, dtype=np.float32)
    soft.data.color_attributes["light"].data.foreach_get("color", light)
    light = light.reshape(-1, 4)
    light[:, :3] = (light[:, :3] / SEEN).clip(0, 1)
    light[:, 3] = 1
    soft.data.color_attributes["light"].data.foreach_set("color", light.ravel())
    strength["soft"] = SEEN
    export(list(groups.values()), ROOM / "room.glb", colors=True)

    # What shiny parts of the door and the floor reflect: the whole room, seen from in front of the door
    view = camera((0, 1.2, 0.6), (0, 1.2, 0), 50)
    view.type, view.panorama_type = "PANO", "EQUIRECTANGULAR"
    # three.js expects the right hand side of the room in the middle of the picture
    save("around", np.roll(photograph(folder, 512, 256), -128, axis=1), most=8.0, quality=92)


def light_on_doors(folder, door, designs, most=None):
    print("Doors", flush=True)
    # Straight from the front, so the website can lay the picture on the door without further measures.
    # The metal parts are not in the picture, but their shadow is.
    view = camera((0, TOP / 2, 2), (0, TOP / 2, 0), 50)
    view.type, view.ortho_scale = "ORTHO", TOP
    pictures = {}
    for name in designs:
        shown = parts_of(name, door)
        for part, made in door.items():
            made.hide_render, made.visible_camera = part not in shown, not is_metal(part)
        pictures[name] = deepen(photograph(folder, 578 // SHRINK, 1280 // SHRINK) / GRAY)
    most = most or round(float(max(np.percentile(light, 99.9) for light in pictures.values())), 4)
    for name, light in pictures.items():
        save(f"light-{name}", light, most)
    return most


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    world = bpy.context.scene
    world.render.engine = "CYCLES"
    world.cycles.samples, world.cycles.use_denoising, world.cycles.max_bounces = SAMPLES, True, 10
    world.cycles.sample_clamp_indirect = 6
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        floor_picture = textures.floor(DESIGN / "colors/Wood3.jpg")
        floor_picture.save(folder / "floor.png")
        textures.painting().save(folder / "painting.png")
        groups = {name: finish(parts, name) for name, parts in scene.build(folder).items()}
        door = scene.load_door(DESIGN / "new_set.glb")
        for file in sorted((DESIGN / "doors").glob("*.glb")):
            door |= scene.load_door(file)
        gray, metal = plain_gray(), scene.material("metal", "#C0C0C0", 0.3, 1)
        designs = sorted((name for name in door if name.startswith("d_")), key=lambda name: int(name[2:]))
        for name, part in door.items():
            part.data.materials.clear()
            part.data.materials.append(metal if is_metal(name) else gray)
            part.hide_render = name not in parts_of("d_16", door)
        # The shading of design 6 is broken near the bottom in the original file
        only(door["d_6"])
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))

        if MODE == "look":
            camera((2.0, 1.45, 2.3), (-0.5, 1.0, 0), 74)
            world.render.resolution_x, world.render.resolution_y = 1100, 760
            world.render.filepath = str(Path(__file__).parent / "look.png")
            bpy.ops.render.render(write_still=True)
            return

        if MODE == "door":
            before = json.loads((ROOM / "strength.json").read_text())
            light_on_doors(folder, door, [f"d_{number}" for number in sys.argv[2:]], before["doors"])
            return
        light_in_room(folder, groups, door, gray, floor_picture)
        strength["doors"] = light_on_doors(folder, door, designs)
        (ROOM / "strength.json").write_text(json.dumps({key: strength[key] for key in ("walls", "furniture", "floor", "soft", "around", "doors")}, indent=2) + "\n")


if __name__ == "__main__":
    main()
