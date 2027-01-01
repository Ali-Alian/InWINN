"""The hallway: walls, daylight and furniture, built in Blender.

Positions are given as on the website: x to the right, y up, z out of the door wall
towards the visitor, in meters. The middle of the door is x = 0.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

LEFT, RIGHT, WALL, BACK, HEIGHT = -2.6, 2.9, -0.081, 3.6, 2.7  # inside of the hallway
HOLE = (-0.435, 0.435, 2.08)  # opening for the door: left, right, top
WINDOW = (0.95, 2.95, 0.02, 2.35)  # in the left wall: from z, to z, from y, to y
DOOR_MIDDLE = 0.474  # the door model starts at the left edge of the frame


def at(x, y, z):
    """From website to Blender, where up is z."""
    return Vector((x, -z, y))


def material(name, color, rough=0.6, metal=0.0, image=None, glow=None):
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    main = nodes["Principled BSDF"]
    color = [((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92 for c in bytes.fromhex(color[1:])]
    main.inputs["Base Color"].default_value = (*color, 1)
    main.inputs["Roughness"].default_value = rough
    main.inputs["Metallic"].default_value = metal
    if glow:
        main.inputs["Emission Color"].default_value = (*color, 1)
        main.inputs["Emission Strength"].default_value = glow
    if image:
        picture = nodes.new("ShaderNodeTexImage")
        picture.image = bpy.data.images.load(str(image))
        uv = nodes.new("ShaderNodeUVMap")
        uv.uv_map = "picture"
        links.new(uv.outputs[0], picture.inputs[0])
        links.new(picture.outputs[0], main.inputs["Base Color"])
    return made


def mesh(name, points, faces, paint, smooth=False, uv=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata([at(*p) for p in points], [], faces)
    if uv:
        layer = data.uv_layers.new(name="picture")
        for loop in data.loops:
            layer.data[loop.index].uv = uv[loop.vertex_index]
    data.materials.append(paint)
    if smooth:
        data.shade_smooth()
    else:
        data.shade_flat()
    made = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(made)
    return made


def box(name, x, y, z, paint, round=0.0, steps=2, skip=()):
    """A box from (x0, x1), (y0, y1) and (z0, z1) with rounded edges. skip leaves out sides nobody sees."""
    points = [(a, b, c) for a in x for b in y for c in z]
    sides = {"left": (0, 1, 3, 2), "right": (4, 6, 7, 5), "bottom": (0, 4, 5, 1), "top": (2, 3, 7, 6), "back": (0, 2, 6, 4), "front": (1, 5, 7, 3)}
    made = mesh(name, points, [side for key, side in sides.items() if key not in skip], paint)
    if not skip:
        face_outwards(made)
    if round:
        bevel(made, round, steps)
    return made


def face_outwards(made):
    work = bmesh.new()
    work.from_mesh(made.data)
    bmesh.ops.recalc_face_normals(work, faces=work.faces)
    work.to_mesh(made.data)
    work.free()


def bevel(made, width, steps):
    change = made.modifiers.new("round", "BEVEL")
    change.width, change.segments, change.limit_method, change.harden_normals = width, steps, "ANGLE", True
    made.data.shade_smooth()


def turned(name, outline, paint, place=(0, 0, 0), steps=40):
    """A round thing such as a vase: outline is a list of (radius, height)."""
    points = [(place[0] + r * math.cos(a), place[1] + h, place[2] + r * math.sin(a))
              for r, h in outline for a in np.linspace(0, math.tau, steps, endpoint=False)]
    faces = [(i * steps + k, i * steps + (k + 1) % steps, (i + 1) * steps + (k + 1) % steps, (i + 1) * steps + k)
             for i in range(len(outline) - 1) for k in range(steps)]
    made = mesh(name, points, faces, paint, smooth=True)
    face_outwards(made)
    return made


def tube(name, path, radius, paint, sides=6):
    """A branch or a rod along a list of points. It gets thinner if radius is (start, end)."""
    start, end = radius if isinstance(radius, tuple) else (radius, radius)
    path = [Vector(p) for p in path]
    points, faces = [], []
    for i, p in enumerate(path):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        one = way.cross(Vector((0.3, 0.1, 1))).normalized()
        two = way.cross(one)
        r = start + (end - start) * i / (len(path) - 1)
        points += [tuple(p + one * r * math.cos(a) + two * r * math.sin(a)) for a in np.linspace(0, math.tau, sides, endpoint=False)]
        if i:
            faces += [((i - 1) * sides + k, (i - 1) * sides + (k + 1) % sides, i * sides + (k + 1) % sides, i * sides + k) for k in range(sides)]
    made = mesh(name, points, faces, paint, smooth=True)
    face_outwards(made)
    return made


def leaves(name, places, paint, bend=0.35, wide=0.5):
    """Many leaves as one thing. Every place is (foot, direction, length)."""
    points, faces = [], []
    shape = [(0.0, 0.06), (0.25, 0.75), (0.55, 1.0), (0.82, 0.6), (1.0, 0.03)]
    for foot, way, length in places:
        foot, way = Vector(foot), Vector(way).normalized()
        side = way.cross(Vector((0, 1, 0))).normalized()
        up = side.cross(way)
        first = len(points)
        for along, width in shape:
            middle = foot + way * along * length - Vector((0, 1, 0)) * bend * length * along ** 2
            half = side * width * length * wide / 2
            points += [tuple(middle - half + up * 0.12 * length * width * wide), tuple(middle), tuple(middle + half + up * 0.12 * length * width * wide)]
        for i in range(len(shape) - 1):
            for k in range(2):
                faces.append((first + i * 3 + k, first + i * 3 + k + 1, first + i * 3 + k + 4, first + i * 3 + k + 3))
    return mesh(name, points, faces, paint, smooth=True)


def grid(name, across, up, hole, place, paint):
    """A wall with a hole. across and up are the lines between its parts, hole says which parts are missing."""
    points = [place(a, u) for u in up for a in across]
    n = len(across)
    faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i)
             for j in range(len(up) - 1) for i in range(n - 1) if (i, j) not in hole]
    return mesh(name, points, faces, paint)


def build(pictures):
    """Returns the parts by group: every group gets its own picture of light."""
    groups = {"walls": [], "floor": [], "furniture": [], "soft": []}
    walls, furniture, soft = groups["walls"], groups["furniture"], groups["soft"]
    plaster = material("plaster", "#E3E0DA", 0.9)
    white = material("white", "#F3F1EC", 0.5)
    black = material("black", "#2E2C2A", 0.45)
    oak = material("oak", "#A98F72", 0.5)
    linen = material("linen", "#CFC4B2", 0.95)
    clay = material("clay", "#96705A", 0.9)
    ceramic = material("ceramic", "#E9E2D6", 0.5)
    stone = material("stone", "#77736C", 0.9)
    green = material("green", "#4A5B38", 0.6)
    bark = material("bark", "#6B5440", 0.9)
    dry = material("dry", "#B79B74", 0.9)

    # Floor, walls and ceiling
    floor = mesh("floor", [(LEFT, 0, WALL - 0.005), (LEFT, 0, BACK), (RIGHT, 0, BACK), (RIGHT, 0, WALL - 0.005)], [(0, 1, 2, 3)],
                 material("floor", "#999999", 0.45, image=pictures / "floor.png"))
    layer = floor.data.uv_layers.new(name="picture")
    for loop in floor.data.loops:
        p = floor.data.vertices[loop.vertex_index].co
        layer.data[loop.index].uv = ((p.x + p.y) / math.sqrt(2) / 1.2, (p.y - p.x) / math.sqrt(2) / 1.2)
    groups["floor"].append(floor)
    z0, z1, y0, y1 = WINDOW
    walls += [
        grid("door wall", [LEFT, HOLE[0], HOLE[1], RIGHT], [0, HOLE[2], HEIGHT], [(1, 0)], lambda x, y: (x, y, WALL), plaster),
        grid("left wall", [BACK, z1, z0, WALL], [0, y0, y1, HEIGHT], [(1, 1)], lambda z, y: (LEFT, y, z), plaster),
        grid("right wall", [WALL, BACK], [0, HEIGHT], [], lambda z, y: (RIGHT, y, z), plaster),
        grid("back wall", [RIGHT, LEFT], [0, HEIGHT], [], lambda x, y: (x, y, BACK), plaster),
        grid("ceiling", [LEFT, RIGHT], [WALL, BACK], [], lambda x, z: (x, HEIGHT, z), white),
    ]
    board = dict(paint=white, round=0.004, steps=1)
    for name, x, z in [
        ("skirting left", (LEFT, -0.478), (WALL, WALL + 0.014)), ("skirting right", (0.478, RIGHT), (WALL, WALL + 0.014)),
        ("skirting side", (RIGHT - 0.014, RIGHT), (WALL, BACK)), ("skirting window 1", (LEFT, LEFT + 0.014), (WALL, z0)),
        ("skirting window 2", (LEFT, LEFT + 0.014), (z1, BACK)),
    ]:
        walls.append(box(name, x, (0, 0.09), z, skip=("bottom",), **board))

    # Window: reveal, dark metal frame, curtains and the daylight outside
    deep = LEFT - 0.22
    walls += [
        mesh("reveal", [(LEFT, y0, z0), (deep, y0, z0), (LEFT, y1, z0), (deep, y1, z0), (LEFT, y0, z1), (deep, y0, z1), (LEFT, y1, z1), (deep, y1, z1)],
             [(0, 2, 3, 1), (4, 5, 7, 6), (2, 6, 7, 3), (0, 1, 5, 4)], white)]
    middle = (z0 + z1) / 2
    for name, y, z in [("sill", (y0, y0 + 0.05), (z0, z1)), ("lintel", (y1 - 0.05, y1), (z0, z1)), ("post 1", (y0, y1), (z0, z0 + 0.05)),
                       ("post 2", (y0, y1), (z1 - 0.05, z1)), ("post 3", (y0, y1), (middle - 0.035, middle + 0.035))]:
        furniture.append(box(f"window {name}", (deep + 0.02, deep + 0.08), y, z, black, 0.004, 1))
    furniture.append(tube("curtain rail", [(LEFT + 0.1, 2.52, 0.3), (LEFT + 0.1, 2.52, BACK - 0.05)], 0.011, black, 8))
    curtain = material("curtain", "#EFE8DC", 1.0)
    nodes = curtain.node_tree
    thin = nodes.nodes.new("ShaderNodeBsdfTranslucent")
    thin.inputs[0].default_value = (0.85, 0.81, 0.74, 1)
    mix = nodes.nodes.new("ShaderNodeMixShader")
    nodes.links.new(nodes.nodes["Principled BSDF"].outputs[0], mix.inputs[1])
    nodes.links.new(thin.outputs[0], mix.inputs[2])
    nodes.links.new(mix.outputs[0], nodes.nodes["Material Output"].inputs[0])
    for name, a, b in [("curtain 1", 0.36, 1.05), ("curtain 2", 2.88, 3.53)]:
        across, up = np.linspace(0, 1, 90), np.linspace(0, 1, 10)
        points = [(LEFT + 0.1 + (0.028 + 0.012 * (1 - v)) * math.sin(u * 9 * math.tau + 0.5 * math.sin(v * 3)) + 0.008 * math.sin(u * 31), 0.015 + v * 2.5, a + (b - a) * u)
                  for v in up for u in across]
        faces = [(j * 90 + i, j * 90 + i + 1, (j + 1) * 90 + i + 1, (j + 1) * 90 + i) for j in range(9) for i in range(89)]
        soft.append(mesh(name, points, faces, curtain, smooth=True))

    # Spots in the ceiling
    lamp = material("lamp", "#FFF1DC", glow=14)
    for x in (-1.55, 0, 1.55):
        furniture.append(turned("lamp ring", [(0.037, HEIGHT - 0.001), (0.039, HEIGHT - 0.006), (0.05, HEIGHT - 0.006), (0.052, HEIGHT)], white, (x, 0, 0.42), 24))
        furniture.append(turned("lamp", [(0.0005, HEIGHT - 0.002), (0.037, HEIGHT - 0.002)], lamp, (x, 0, 0.42), 24))
        light = bpy.data.lights.new("spot", "SPOT")
        light.energy, light.color, light.spot_size, light.spot_blend, light.shadow_soft_size = 9, (1, 0.93, 0.84), 1.75, 0.9, 0.035
        spot = bpy.data.objects.new("spot", light)
        spot.location = at(x, HEIGHT - 0.03, 0.42)
        bpy.context.collection.objects.link(spot)

    # Light switch beside the handle
    furniture.append(box("switch", (-0.665, -0.585), (1.03, 1.11), (WALL, WALL + 0.009), white, 0.003))
    furniture.append(box("switch key", (-0.653, -0.597), (1.042, 1.098), (WALL + 0.006, WALL + 0.012), white, 0.002))

    # Console table, right of the door
    x0, x1, top, front = 1.0, 2.3, 0.80, WALL + 0.36
    furniture.append(box("table top", (x0, x1), (top - 0.035, top), (WALL + 0.02, front), oak, 0.005))
    for x in (x0 + 0.06, x1 - 0.085):
        for z in (WALL + 0.045, front - 0.05):
            furniture.append(box("table leg", (x, x + 0.025), (0, top - 0.035), (z, z + 0.025), black, 0.002, 1))
        furniture.append(box("table bar", (x, x + 0.025), (0.16, 0.185), (WALL + 0.06, front - 0.04), black, 0.002, 1))
    furniture.append(box("table shelf", (x0 + 0.05, x1 - 0.05), (0.185, 0.205), (WALL + 0.045, front - 0.025), oak, 0.003))
    vase = [(0.001, 0), (0.055, 0), (0.06, 0.004), (0.085, 0.05), (0.102, 0.11), (0.1, 0.16), (0.078, 0.21), (0.046, 0.245), (0.036, 0.27), (0.041, 0.295),
            (0.036, 0.296), (0.03, 0.27), (0.035, 0.2)]
    vx, vz = 1.32, WALL + 0.19
    furniture.append(turned("vase", vase, ceramic, (vx, top, vz), 48))
    random = np.random.default_rng(3)
    twigs = []
    for i in range(9):
        lean = Vector((random.uniform(-0.28, 0.28), 1, random.uniform(-0.05, 0.24)))
        length = random.uniform(0.34, 0.62)
        path = [Vector((vx, top + 0.2, vz)) + Vector((lean.x * t * t, t, lean.z * t * t)) * length for t in np.linspace(0, 1, 8)]
        soft.append(tube("twig", path, (0.0022, 0.001), dry, 4))
        for t in np.linspace(0.45, 1, 13):
            foot = Vector((vx, top + 0.2, vz)) + Vector((lean.x * t * t, t, lean.z * t * t)) * length
            turn = random.uniform(0, math.tau)
            twigs.append((foot, (math.cos(turn), random.uniform(0.5, 1.3), math.sin(turn) * 0.8), random.uniform(0.035, 0.06)))
    soft.append(leaves("dry leaves", twigs, dry, 0.15, 0.42))
    height = top
    for i, (w, d, h, paint) in enumerate([(0.27, 0.2, 0.03, stone), (0.25, 0.185, 0.022, ceramic), (0.21, 0.16, 0.026, clay)]):
        bx, bz = 1.86 + 0.01 * i, WALL + 0.19
        furniture.append(box("book", (bx - w / 2, bx + w / 2), (height, height + h), (bz - d / 2, bz + d / 2), paint, 0.002, 1))
        height += h
    furniture.append(turned("bowl", [(0.001, 0), (0.03, 0), (0.033, 0.006), (0.062, 0.03), (0.078, 0.055), (0.075, 0.056), (0.058, 0.033), (0.02, 0.012), (0.001, 0.011)],
                            black, (1.88, height, WALL + 0.19), 36))
    ribs = [(0.001, 0.0), (0.13, 0)] + [(0.14 + 0.02 * math.sin(h / 0.26 * 2.6) + 0.004 * (i % 2), h) for i, h in enumerate(np.linspace(0.005, 0.26, 25))] + [(0.135, 0.262), (0.125, 0.2), (0.001, 0.19)]
    furniture.append(turned("basket", ribs, dry, (1.98, 0.205, WALL + 0.19), 40))

    # Painting above the table
    px, py, w, h = 1.66, 1.62, 0.62, 0.80
    for name, x, y in [("left", (px - w / 2, px - w / 2 + 0.018), (py - h / 2, py + h / 2)), ("right", (px + w / 2 - 0.018, px + w / 2), (py - h / 2, py + h / 2)),
                       ("top", (px - w / 2 + 0.018, px + w / 2 - 0.018), (py + h / 2 - 0.018, py + h / 2)), ("bottom", (px - w / 2 + 0.018, px + w / 2 - 0.018), (py - h / 2, py - h / 2 + 0.018))]:
        furniture.append(box(f"painting {name}", x, y, (WALL, WALL + 0.03), oak, 0.002, 1))
    a, b, c, d = px - w / 2 + 0.017, px + w / 2 - 0.017, py - h / 2 + 0.017, py + h / 2 - 0.017
    furniture.append(mesh("painting", [(a, c, WALL + 0.015), (b, c, WALL + 0.015), (b, d, WALL + 0.015), (a, d, WALL + 0.015)], [(0, 1, 2, 3)],
                          material("painting", "#FFFFFF", 0.9, image=pictures / "painting.png"), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))

    # Bench, left of the door
    x0, x1 = -1.92, -0.86
    furniture.append(box("bench seat", (x0, x1), (0.37, 0.475), (WALL + 0.03, WALL + 0.43), linen, 0.035, 5))
    furniture.append(box("bench frame", (x0 + 0.03, x1 - 0.03), (0.33, 0.37), (WALL + 0.05, WALL + 0.41), oak, 0.004, 1))
    for x in (x0 + 0.05, x1 - 0.09):
        for z in (WALL + 0.06, WALL + 0.36):
            furniture.append(box("bench leg", (x, x + 0.04), (0, 0.33), (z, z + 0.04), oak, 0.006, 1))
    cushion = box("cushion", (-0.21, 0.21), (-0.21, 0.21), (-0.06, 0.06), clay)
    squares = cushion.modifiers.new("squares", "SUBSURF")
    squares.levels, squares.render_levels, squares.subdivision_type = 4, 4, "SIMPLE"
    furniture.append(cushion)
    cushion["place"] = (-1.66, 0.475 + 0.2, WALL + 0.15)

    # Plant in the corner beside the window
    plant = (-2.2, 0, WALL + 0.36)
    furniture.append(turned("pot", [(0.001, 0), (0.12, 0), (0.13, 0.01), (0.165, 0.34), (0.165, 0.352), (0.15, 0.352), (0.147, 0.31)], stone, plant, 48))
    furniture.append(turned("soil", [(0.001, 0.312), (0.149, 0.31)], bark, plant, 24))
    random = np.random.default_rng(8)
    places = []
    for sx, sz, high in [(-0.10, 0.10, 1.62), (0.13, -0.04, 1.4), (0.03, 0.16, 1.12)]:
        path = [(plant[0] + sx * t + 0.02 * math.sin(t * 5 + sx * 20), 0.3 + (high - 0.3) * t, plant[2] + sz * t) for t in np.linspace(0, 1, 10)]
        soft.append(tube("stem", path, (0.012, 0.006), bark, 6))
        for i, t in enumerate(np.linspace(0.34, 1, 17)):
            turn = i * 2.4 + sx * 9
            foot = (plant[0] + sx * t, 0.3 + (high - 0.3) * t, plant[2] + sz * t)
            way = Vector((math.cos(turn), 0.35 + 0.9 * t ** 3, math.sin(turn)))
            length = random.uniform(0.2, 0.3) * (1.1 - 0.35 * t)
            # Leaves that would grow through a wall turn away from it
            if foot[2] + way.z * length < WALL + 0.06:
                way.z = abs(way.z) * 0.3
            if foot[0] + way.x * length < LEFT + 0.06:
                way.x = abs(way.x) * 0.4
            places.append((foot, way, length))
    soft.append(leaves("leaves", places, green, 0.3, 0.62))

    # Dark room behind the gap around the door
    box("behind", (-0.45, 0.45), (0, 2.1), (WALL - 0.4, WALL - 0.005), material("dark", "#050505", 1), skip=("front",))
    daylight()
    return groups


def shape_cushion(made):
    """Turns a flat box of many small squares into a soft cushion that leans on the wall."""
    x0, y0, z0 = made["place"]
    for vertex in made.data.vertices:
        x, y, z = vertex.co.x / 0.21, vertex.co.z / 0.21, -vertex.co.y / 0.06
        puff = max(0.0, (1 - x ** 4) * (1 - y ** 4)) ** 0.5
        pull = 1 - 0.09 * (1 - min(1, x * x)) * y * y
        pull2 = 1 - 0.09 * (1 - min(1, y * y)) * x * x
        px, py, pz = x * 0.21 * pull2, y * 0.21 * pull, z * (0.008 + 0.062 * puff)
        lean, turn = -0.24, 0.10
        py, pz = py * math.cos(lean) - pz * math.sin(lean), py * math.sin(lean) + pz * math.cos(lean)
        px, py = px * math.cos(turn) - py * math.sin(turn), px * math.sin(turn) + py * math.cos(turn)
        vertex.co = at(x0 + px, y0 + py, z0 + pz)
    made.data.shade_smooth()


def daylight():
    """A clear late morning: the sun comes in from the left and lies on the floor, the sky fills the room."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new("sky")
    scene.world = world
    world.use_nodes = True
    sky = world.node_tree.nodes["Background"]
    sky.inputs[0].default_value, sky.inputs[1].default_value = (0.80, 0.90, 1, 1), 5.5
    light = bpy.data.lights.new("sun", "SUN")
    light.energy, light.color, light.angle = 10, (1, 0.90, 0.76), 0.02
    sun = bpy.data.objects.new("sun", light)
    way = at(0.78, -0.72, 0.16)  # into the room, down, and away from the door wall
    sun.rotation_euler = way.to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(sun)
    # Helps the calculation to find the window
    z0, z1, y0, y1 = WINDOW
    portal = bpy.data.lights.new("window", "AREA")
    portal.shape, portal.size, portal.size_y = "RECTANGLE", z1 - z0, y1 - y0
    portal.cycles.is_portal = True
    place = bpy.data.objects.new("window", portal)
    place.location = at(LEFT - 0.23, (y0 + y1) / 2, (z0 + z1) / 2)
    place.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    bpy.context.collection.objects.link(place)


def load_door(door_file):
    """The door model in its place. Returns its parts by name."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(door_file))
    parts = {}
    for made in list(set(bpy.data.objects) - before):
        if made.type != "MESH":
            continue
        made.data = made.data.copy()
        made.data.transform(made.matrix_world)
        made.parent = None
        made.matrix_world.identity()
        for vertex in made.data.vertices:  # the file is in centimeters
            vertex.co = vertex.co * 0.01 - Vector((DOOR_MIDDLE, 0, 0))
        parts[made.name.split(".")[0]] = made
    for made in set(bpy.data.objects) - before:
        if made.type != "MESH":
            bpy.data.objects.remove(made)
    return parts
