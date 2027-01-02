"""Takes a door that was made from a picture (door_101.glb) and makes it fit into the wall of the hallway.

    python add_door.py door_101.glb 17      makes backend/design/doors/door_17.glb, design number 17

The doors from pictures have their own frame, handle and lock, and all of them are 2.10 m high, in
different widths. Here every door becomes 0.80 x 2.05 m with the same outside measures of the frame as
the other designs. Handle and lock keep their size. Afterwards run "build.py door 17".
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix

import build

WIDE, TOP = build.WIDE, build.TOP
CASING = 0.078  # width of the boards around the door, seen from the front
FRONT = -0.0659  # where the front of the frame is, in front of the middle of the room's door wall


def add_threshold(frame, leaf):
    """These doors sit 10 cm deep in the wall, where the room has no floor. A low board fills that place."""
    left, right = CASING * 100 - 0.4, (WIDE - CASING) * 100 - 0.3
    # The floor of the room ends at the wall, 8.1 cm behind the middle of the door wall
    front, back, top = 8.1, max(v.co.y for v in leaf.data.vertices), 0.6
    corners = [(left, front, 0), (right, front, 0), (right, front, top), (left, front, top), (left, back, top), (right, back, top)]
    board = bpy.data.meshes.new("threshold")
    board.from_pydata(corners, [], [(0, 1, 2, 3), (3, 2, 5, 4)])
    grain = board.uv_layers.new(name=frame.data.uv_layers[0].name)
    for loop in board.loops:
        x, y, z = board.vertices[loop.vertex_index].co
        grain.data[loop.index].uv = ((y + z) / (WIDE * 100), x / (TOP * 100))
    made = bpy.data.objects.new("threshold", board)
    bpy.context.collection.objects.link(made)
    build.only(frame, made)
    bpy.context.view_layer.objects.active = frame
    bpy.ops.object.join()


def main(file, number):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=file)
    parts = {made.name: made for made in bpy.data.objects if made.type == "MESH"}
    for made in parts.values():
        made.data.transform(made.matrix_world)
    for made in parts.values():
        made.parent = None
        made.matrix_world = Matrix()
    points = np.array([v.co for v in parts["frame"].data.vertices])
    outside, high, front = points[:, 0].max(), points[:, 2].max(), points[:, 1].min()
    leaf = next(made for name, made in parts.items() if name.startswith("d_") and name[2:].isdigit())
    edge = max(v.co.x for v in leaf.data.vertices) + 0.003
    head = max(v.co.z for v in leaf.data.vertices) + 0.003

    def fit(value, inner, outer, new_inner, new_outer):
        size = abs(value)
        fitted = size / inner * new_inner if size <= inner else new_inner + (size - inner) / (outer - inner) * (new_outer - new_inner)
        return math.copysign(fitted, value)

    across = lambda x: fit(x, edge, outside, WIDE / 2 - CASING, WIDE / 2)
    upwards = lambda y: fit(y, head, high, TOP - CASING, TOP)
    small = [made for name, made in parts.items() if name in ("door_handel", "handle_plate", "lock")]
    plate = np.array([v.co for v in parts["handle_plate"].data.vertices]) if "handle_plate" in parts else points[:1]
    middle = (plate.min(axis=0) + plate.max(axis=0)) / 2
    for made in parts.values():
        for vertex in made.data.vertices:
            p = vertex.co
            if made in small:  # moves with the door but keeps its size
                x, y = p.x - middle[0] + across(middle[0]), p.z - middle[2] + upwards(middle[2])
            else:
                x, y = across(p.x), upwards(p.z)
            # Centimeters from the left edge of the frame, as in new_set.glb
            vertex.co = ((x + 0.474) * 100, (p.y - front - FRONT) * 100, y * 100)
        # Their wood picture covers 120 x 60 cm with the grain lying, ours the whole door with the grain standing
        if made.data.uv_layers:
            for spot in made.data.uv_layers[0].data:
                spot.uv = (spot.uv[1] * 60 / (WIDE * 100), spot.uv[0] * 120 / (TOP * 100))
        made.data.materials.clear()
    add_threshold(parts["frame"], parts[leaf.name])
    names = {"frame": "frame", "lock": "lock"}
    for name, made in parts.items():
        made.name = f"d_{number}" if made is leaf else f"d{number}_{'lines' if name.endswith('_lines') else names.get(name, 'handle')}"
    handle = [made for name, made in parts.items() if name in ("door_handel", "handle_plate")]
    if len(handle) > 1:
        build.only(*handle)
        bpy.ops.object.join()
        bpy.context.view_layer.objects.active.name = f"d{number}_handle"
    folder = build.DESIGN / "doors"
    folder.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(folder / f"door_{number}.glb"), export_materials="NONE", export_animations=False, export_yup=True, export_vertex_color="NONE")
    print([made.name for made in bpy.data.objects])


main(sys.argv[1], int(sys.argv[2]))
