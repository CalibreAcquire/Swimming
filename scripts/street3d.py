#!/usr/bin/env python3
"""Photoreal 3D renders of a generic Belgravia/Knightsbridge-style street at dusk (27 Dec 2026, Knightsbridge four
flats: Jake, "Can you make more realistic renders?" after the line drawings). Built from scratch in Blender
(pip `bpy`, Cycles on the CPU): white stucco terrace with porticoes on columns, rusticated ground floor, first-floor
balcony, sash windows (some rooms lit), cornice, slate mansard with dormers, chimney stacks, black railings, lamp
posts, wet road, a matching terrace opposite. Not any real building; no door numbers, signs or cars.

  street3d.py <shot> <out_dir> [--frames a-b] [--res 1080x1920] [--samples 32] [--still t [--name n]] [--lit n]
  shots: street, windows, portico, railings, facade, close   (see SHOTS)
Writes PNG frames <out_dir>/<shot>_####.png (30 fps). Join with ffmpeg."""
import math, os, random, sys
import bpy
from mathutils import Vector

FPS = 30
HW = 6.6          # house width (m)
NH = 9            # houses in the terrace
STUCCO = [(0.86, 0.84, 0.79), (0.88, 0.86, 0.80), (0.84, 0.82, 0.77), (0.87, 0.85, 0.81)]


# ---------------------------------------------------------------- materials
def mat(name, base=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None, strength=0.0, spec=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def stucco_mat(i):
    """Painted stucco with a faint noise so walls aren't flat."""
    name = f"stucco{i}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, STUCCO[i % len(STUCCO)], 0.62)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.0; n.inputs["Detail"].default_value = 8
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*[c * 0.9 for c in STUCCO[i % len(STUCCO)]], 1)
    r.color_ramp.elements[1].color = (*STUCCO[i % len(STUCCO)], 1)
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 60
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def glass_mat():
    m = bpy.data.materials.get("glass")
    if m:
        return m
    m = bpy.data.materials.new("glass"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.75, 0.78, 0.78, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.03
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
    mx = nt.nodes.new("ShaderNodeMixShader")
    mf = nt.nodes.new("ShaderNodeMath"); mf.operation = "MAXIMUM"; mf.inputs[1].default_value = 0.18
    nt.links.new(lw.outputs["Fresnel"], mf.inputs[0]); nt.links.new(mf.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def ground_mats():
    road = mat("road", (0.025, 0.025, 0.027), 0.14)
    nt = road.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.5
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = 0.05; r.inputs["To Max"].default_value = 0.45
    nt.links.new(n.outputs["Fac"], r.inputs["Value"]); nt.links.new(r.outputs["Result"], b.inputs["Roughness"])  # puddles
    pave = mat("pave", (0.30, 0.30, 0.29), 0.3)
    nt = pave.node_tree; b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.01
    br.inputs["Brick Width"].default_value = 0.9; br.inputs["Row Height"].default_value = 0.6
    br.inputs["Color1"].default_value = (0.27, 0.27, 0.26, 1); br.inputs["Color2"].default_value = (0.33, 0.32, 0.31, 1)
    br.inputs["Mortar"].default_value = (0.08, 0.08, 0.08, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    return road, pave


# ---------------------------------------------------------------- geometry helpers
# Everything goes into one mesh per material (bpy.ops per object is far too slow for thousands of parts).
GEO = {}  # material -> [verts, faces]


def box(name, x0, x1, y0, y1, z0, z1, m):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    v, f = GEO.setdefault(m.name, [[], []])
    b = len(v)
    v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f += [(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 5, b + 4),
          (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]
    return None


def cyl(name, x, y, z0, z1, r, m, verts=16):
    v, f = GEO.setdefault(m.name, [[], []])
    b = len(v)
    for z in (z0, z1):
        for k in range(verts):
            a = 2 * math.pi * k / verts
            v.append((x + r * math.cos(a), y + r * math.sin(a), z))
    for k in range(verts):
        k2 = (k + 1) % verts
        f.append((b + k, b + k2, b + verts + k2, b + verts + k))
    f.append(tuple(b + k for k in range(verts))[::-1]); f.append(tuple(b + verts + k for k in range(verts)))
    return None


def cone(x, y, z0, z1, r, m, verts=8):
    v, f = GEO.setdefault(m.name, [[], []])
    b = len(v)
    for k in range(verts):
        a = 2 * math.pi * k / verts
        v.append((x + r * math.cos(a), y + r * math.sin(a), z0))
    v.append((x, y, z1))
    for k in range(verts):
        f.append((b + k, b + (k + 1) % verts, b + verts))
    f.append(tuple(b + k for k in range(verts))[::-1])


def poly(pts_a, pts_b, m):
    """A prism between two matching outlines (the mansard)."""
    v, f = GEO.setdefault(m.name, [[], []])
    b = len(v); n = len(pts_a)
    v += list(pts_a) + list(pts_b)
    for k in range(n):
        f.append((b + k, b + (k + 1) % n, b + n + (k + 1) % n, b + n + k))
    f.append(tuple(b + k for k in range(n))[::-1]); f.append(tuple(b + n + k for k in range(n)))


def wall_with_holes(x0, x1, y0, y1, z0, z1, holes, m):
    """A slab with rectangular openings: sliced into boxes between the holes' x edges."""
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b in zip(xs, xs[1:]):
        cover = sorted((h[2], h[3]) for h in holes if h[0] <= a and h[1] >= b)
        z = z0
        for c0, c1 in cover:
            if c0 > z:
                box("w", a, b, y0, y1, z, c0, m)
            z = max(z, c1)
        if z < z1:
            box("w", a, b, y0, y1, z, z1, m)


def light(kind, loc, energy, colour, size=0.1, name="L"):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = colour
    if kind == "AREA":
        d.shape = "RECTANGLE"; d.size = size; d.size_y = size
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); o.location = loc
    bpy.context.scene.collection.objects.link(o)
    return o


def flush():
    """Turn GEO into one object per material."""
    for mname, (v, f) in GEO.items():
        me = bpy.data.meshes.new(mname); me.from_pydata(v, [], f); me.update()
        me.materials.append(bpy.data.materials[mname])
        o = bpy.data.objects.new(mname, me); bpy.context.scene.collection.objects.link(o)
    GEO.clear()


# ---------------------------------------------------------------- one house
FLOORS = [  # (z bottom of window, height, width) per floor; ground floor handled with the door
    (1.55, 2.2, 1.15), (4.75, 2.85, 1.25), (8.95, 2.1, 1.12), (12.15, 1.5, 0.98)]
BAYS = [1.25, 3.3, 5.35]
LIT = {}  # window name -> its light, for animation
LIT_N = None  # --lit n
FOUR = {"h3_w21", "h3_w10", "h3_w32", "h3_w12"}  # the rooms that light up in the windows shot


def window(xc, zb, h, w, name, lit, curtain, rng, mats):
    """A sash window: glass set back, white frame and glazing bars, a room behind (lit or dark)."""
    parts = []
    g = box(name + "_glass", xc - w / 2, xc + w / 2, 0.22, 0.23, zb, zb + h, mats["glass"])
    fr = mats["paint"]
    t = 0.06
    parts += [box(name + "_f1", xc - w / 2, xc + w / 2, 0.18, 0.24, zb, zb + t, fr),
              box(name + "_f2", xc - w / 2, xc + w / 2, 0.18, 0.24, zb + h - t, zb + h, fr),
              box(name + "_f3", xc - w / 2, xc - w / 2 + t, 0.18, 0.24, zb, zb + h, fr),
              box(name + "_f4", xc + w / 2 - t, xc + w / 2, 0.18, 0.24, zb, zb + h, fr),
              box(name + "_m", xc - w / 2, xc + w / 2, 0.17, 0.23, zb + h * 0.5 - 0.035, zb + h * 0.5 + 0.035, fr)]
    for k in (1, 2):  # glazing bars: 3 panes across, 2 high per sash
        x = xc - w / 2 + w * k / 3
        parts.append(box(name + f"_v{k}", x - 0.017, x + 0.017, 0.2, 0.225, zb, zb + h, fr))
    for zz in (zb + h * 0.25, zb + h * 0.75):
        parts.append(box(name + f"_h{zz:.1f}", xc - w / 2, xc + w / 2, 0.2, 0.225, zz - 0.017, zz + 0.017, fr))
    # sill
    parts.append(box(name + "_sill", xc - w / 2 - 0.12, xc + w / 2 + 0.12, -0.12, 0.25, zb - 0.1, zb, mats["stuccoD"]))
    # the room behind
    room_m = mats["room_lit"] if (lit or name in FOUR) else mats["room_dark"]
    # rooms stay inside their own floor's height (they overlapped the floor above and boxed its light in)
    R = 1.0  # half-width of the room seen through the window (bays are 2.05 m apart: rooms must not overlap)
    parts += [box(name + "_back", xc - R, xc + R, 3.8, 3.9, zb - 0.25, zb + h + 0.35, room_m),
              box(name + "_ceil", xc - R, xc + R, 0.5, 3.9, zb + h + 0.25, zb + h + 0.35, room_m),
              box(name + "_flr", xc - R, xc + R, 0.5, 3.9, zb - 0.25, zb - 0.15, mats["floor"]),
              box(name + "_sideL", xc - R, xc - R + 0.04, 0.5, 3.9, zb - 0.25, zb + h + 0.35, room_m),
              box(name + "_sideR", xc + R - 0.04, xc + R, 0.5, 3.9, zb - 0.25, zb + h + 0.35, room_m)]
    if rng.random() < 0.6:  # a picture or mirror on the back wall, a lamp shade: something to read as a room
        box(name + "_pic", xc - 0.35, xc + 0.35, 3.75, 3.8, zb + h * 0.45, zb + h * 0.75, mats["frame"])
    if curtain:
        cw = w * rng.uniform(0.25, 0.4)
        for s in (-1, 1):
            x0 = xc + s * (w / 2 - cw / 2) - cw / 2
            parts.append(box(name + f"_cur{s}", x0, x0 + cw, 0.55, 0.62, zb - 0.1, zb + h + 0.2, mats["curtain"]))
    if lit:  # a warm ceiling light
        LIT[name] = light("AREA", (xc, 2.0, zb + h + 0.15), rng.uniform(380, 650), (1.0, 0.7, 0.42), 1.2, name)
    return []


def house(i, x0, rng, mats):
    st = stucco_mat(i)
    mats = dict(mats, stucco=st)
    parts, cutters = [], []
    # facade slab, cut later for the windows and door
    door_x = x0 + BAYS[0]
    holes = [(door_x - 0.62, door_x + 0.62, 0.95, 4.0)]
    holes += [(x0 + b - 0.6, x0 + b + 0.6, 1.55, 3.75) for b in BAYS[1:]]
    holes += [(x0 + b - w / 2, x0 + b + w / 2, zb, zb + h) for zb, h, w in FLOORS[1:] for b in BAYS]
    wall_with_holes(x0, x0 + HW, 0.0, 0.5, 0.0, 15.6, holes, st)
    # rusticated ground floor: horizontal grooves
    for k in range(14):  # grooves stop at the door and window openings
        z = 0.3 * k + 0.3
        if z > 4.1:
            break
        cuts = sorted((h[0], h[1]) for h in holes if h[2] - 0.05 <= z <= h[3] + 0.05)
        a = x0
        for c0, c1 in cuts + [(x0 + HW, x0 + HW)]:
            if c0 > a:
                box("g", a, c0, -0.012, 0.0, z - 0.012, z + 0.012, mats["groove"])
            a = max(a, c1)
    # string courses, window hoods, cornice, parapet
    for z, d in ((4.25, 0.12), (8.55, 0.08), (11.75, 0.08)):
        parts.append(box(f"h{i}_sc{z}", x0, x0 + HW, -d, 0.0, z - 0.1, z + 0.08, st))
    for b in BAYS:  # first-floor window cornices on brackets
        parts.append(box(f"h{i}_hood{b}", x0 + b - 0.85, x0 + b + 0.85, -0.3, 0.0, 7.75, 7.9, st))
        parts.append(box(f"h{i}_hood2{b}", x0 + b - 0.8, x0 + b + 0.8, -0.22, 0.0, 7.6, 7.75, st))
        parts.append(box(f"h{i}_arch{b}", x0 + b - 0.8, x0 + b + 0.8, -0.08, 0.0, 4.7, 7.6, mats["stuccoD"]) if False else
                     box(f"h{i}_archL{b}", x0 + b - 0.8, x0 + b - 0.64, -0.08, 0.0, 4.7, 7.6, st))
        parts.append(box(f"h{i}_archR{b}", x0 + b + 0.64, x0 + b + 0.8, -0.08, 0.0, 4.7, 7.6, st))
    for k, (z0, z1, d) in enumerate(((14.35, 14.55, 0.2), (14.55, 14.75, 0.38), (14.75, 14.9, 0.5))):
        parts.append(box(f"h{i}_cor{k}", x0, x0 + HW, -d, 0.0, z0, z1, st))
    for k in range(22):  # dentils / modillions under the cornice
        x = x0 + 0.15 + k * HW / 22
        parts.append(box(f"h{i}_mod{k}", x, x + 0.12, -0.32, 0.0, 14.2, 14.35, st))
    parts.append(box(f"h{i}_par", x0, x0 + HW, -0.05, 0.4, 14.9, 15.6, st))
    # balcony across the first floor, with railings
    parts.append(box(f"h{i}_bal", x0, x0 + HW, -0.75, 0.0, 4.32, 4.48, st))
    iron = mats["iron"]
    for k in range(int(HW / 0.13)):
        x = x0 + 0.06 + k * 0.13
        parts.append(box(f"h{i}_bp{k}", x - 0.012, x + 0.012, -0.7, -0.676, 4.48, 5.4, iron))
    parts.append(box(f"h{i}_brail", x0, x0 + HW, -0.73, -0.65, 5.38, 5.45, iron))
    # windows
    for f, (zb, h, w) in enumerate(FLOORS):
        for bi, b in enumerate(BAYS):
            if f == 0 and bi == 0:
                continue
            lit = rng.random() < (0.45 if f else 0.35)
            if i == 3:  # the windows shot's house: dark except the four rooms, which light up in turn
                lit = False
            parts += window(x0 + b, zb, h, w, f"h{i}_w{f}{bi}", lit, rng.random() < 0.55, rng, mats)
    # portico on two columns, steps, door
    dx = door_x
    for s in (-1, 1):
        parts.append(cyl(f"h{i}_col{s}", dx + s * 0.86, -1.05, 0.95, 3.95, 0.16, st))
        parts.append(box(f"h{i}_cap{s}", dx + s * 0.86 - 0.22, dx + s * 0.86 + 0.22, -1.27, -0.83, 3.83, 3.97, st))
        parts.append(box(f"h{i}_base{s}", dx + s * 0.86 - 0.22, dx + s * 0.86 + 0.22, -1.27, -0.83, 0.95, 1.1, st))
        parts.append(box(f"h{i}_pil{s}", dx + s * 0.86 - 0.16, dx + s * 0.86 + 0.16, -0.12, 0.0, 0.95, 3.95, st))
    parts.append(box(f"h{i}_ent", dx - 1.15, dx + 1.15, -1.35, 0.0, 3.97, 4.32, st))
    parts.append(box(f"h{i}_plat", dx - 1.15, dx + 1.15, -1.35, 0.0, 0.8, 0.95, mats["stone"]))
    for k in range(3):
        parts.append(box(f"h{i}_step{k}", dx - 0.95, dx + 0.95, -1.35 - 0.3 * (k + 1), -1.35, 0.8 - 0.27 * (k + 1),
                         0.8 - 0.27 * k, mats["stone"]))
    door = box(f"h{i}_door", dx - 0.55, dx + 0.55, 0.32, 0.36, 0.95, 3.25, mats["door"])
    for zz in (1.15, 2.25):  # raised panels
        for s in (-1, 1):
            parts.append(box(f"h{i}_dp{zz}{s}", dx + s * 0.27 - 0.2, dx + s * 0.27 + 0.2, 0.3, 0.32, zz, zz + 0.9,
                             mats["door"]))
    parts.append(door)
    parts.append(box(f"h{i}_fan", dx - 0.55, dx + 0.55, 0.3, 0.31, 3.35, 3.95, mats["fanlight"]))
    parts.append(box(f"h{i}_fanbar", dx - 0.55, dx + 0.55, 0.28, 0.32, 3.25, 3.35, mats["paint"]))
    for k in range(12):  # the knocker ring, as small segments
        a = 2 * math.pi * k / 12
        box("kn", dx + 0.07 * math.cos(a) - 0.012, dx + 0.07 * math.cos(a) + 0.012, 0.25, 0.28,
            2.25 + 0.07 * math.sin(a) - 0.012, 2.25 + 0.07 * math.sin(a) + 0.012, mats["brass"])
    parts.append(box(f"h{i}_letter", dx - 0.16, dx + 0.16, 0.27, 0.3, 1.75, 1.83, mats["brass"]))
    parts.append(box(f"h{i}_knob", dx + 0.38, dx + 0.44, 0.26, 0.3, 2.0, 2.06, mats["brass"]))
    # a lantern in the portico
    light("POINT", (dx, -0.7, 3.7), 25, (1.0, 0.75, 0.5), 0.08)
    parts.append(box(f"h{i}_lantern", dx - 0.09, dx + 0.09, -0.79, -0.61, 3.6, 3.85, mats["lamp_glass"]))
    # mansard roof with dormers, chimney on the party wall
    pts = [(0.35, 15.6), (1.6, 18.6), (6.0, 18.6), (6.0, 15.6)]
    poly([(x0 - 0.1, y, z) for y, z in pts], [(x0 + HW + 0.1, y, z) for y, z in pts], mats["slate"])
    for b in BAYS:
        xc = x0 + b
        parts.append(box(f"h{i}_dor{b}", xc - 0.6, xc + 0.6, 0.55, 1.8, 15.6, 17.6, mats["paint"]))
        parts.append(box(f"h{i}_dorr{b}", xc - 0.7, xc + 0.7, 0.45, 1.9, 17.6, 17.75, mats["lead"]))
        dl = rng.random() < 0.2
        parts.append(box(f"h{i}_dorg{b}", xc - 0.42, xc + 0.42, 0.5, 0.53, 15.85, 17.4,
                         mats["room_win_lit"] if dl else mats["dark_glass"]))
    parts.append(box(f"h{i}_chim", x0 - 0.5, x0 + 0.5, 0.6, 3.0, 15.6, 20.2, st))
    parts.append(box(f"h{i}_chimc", x0 - 0.58, x0 + 0.58, 0.52, 3.08, 20.2, 20.35, st))
    for k in range(4):
        parts.append(cyl(f"h{i}_pot{k}", x0 - 0.3 + 0.2 * k, 1.8, 20.35, 20.9, 0.08, mats["pot"], 12))
    return parts


def street(seed=7):
    rng = random.Random(seed)
    mats = {"glass": glass_mat(), "paint": mat("paint", (0.9, 0.9, 0.88), 0.35),
            "stuccoD": mat("stuccoD", (0.8, 0.78, 0.73), 0.6), "groove": mat("groove", (0.45, 0.44, 0.41), 0.8),
            "iron": mat("iron", (0.012, 0.012, 0.012), 0.35, 0.6), "door": mat("door", (0.008, 0.008, 0.009), 0.18),
            "brass": mat("brass", (0.8, 0.6, 0.3), 0.22, 1.0), "stone": mat("stone", (0.55, 0.54, 0.5), 0.5),
            "fanlight": mat("fanlight", (0.1, 0.1, 0.1), 0.2, 0, (1.0, 0.7, 0.42), 1.6),
            "lamp_glass": mat("lamp_glass", (1, 0.8, 0.55), 0.2, 0, (1.0, 0.6, 0.28), 5),
            "room_lit": mat("room_lit", (0.7, 0.58, 0.44), 0.8), "room_dark": mat("room_dark", (0.12, 0.11, 0.1), 0.8),
            "floor": mat("floor", (0.25, 0.15, 0.08), 0.4), "curtain": mat("curtain", (0.75, 0.66, 0.52), 0.9),
            "slate": mat("slate", (0.07, 0.075, 0.085), 0.45), "lead": mat("lead", (0.18, 0.19, 0.2), 0.5, 0.3),
            "dark_glass": mat("dark_glass", (0.01, 0.01, 0.012), 0.05),
            "room_win_lit": mat("room_win_lit", (0.2, 0.15, 0.1), 0.3, 0, (1.0, 0.7, 0.4), 3),
            "pot": mat("pot", (0.35, 0.18, 0.1), 0.7), "frame": mat("frame", (0.3, 0.22, 0.12), 0.3, 0.5)}
    for i in range(NH):
        house(i, i * HW, rng, mats)
    # the rooms of the four flats in the windows shot are built dark; their lights fade up

    L = NH * HW
    # area railings along the front, with spear tops, gaps at the steps (part of each house)
    iron = mats["iron"]
    for i in range(NH):
        dx = i * HW + BAYS[0]
        x = i * HW + 0.05
        while x < (i + 1) * HW:
            if not (dx - 1.05 < x < dx + 1.05):
                cyl("rail", x, -1.6, 0.0, 1.05, 0.011, iron, 8)
                cone(x, -1.6, 1.05, 1.13, 0.025, iron)
            x += 0.12
        for z in (0.12, 0.95):
            for a, b in ((i * HW, dx - 1.05), (dx + 1.05, (i + 1) * HW)):
                box("rr", a, b, -1.62, -1.58, z, z + 0.03, iron)
        box("area", i * HW, (i + 1) * HW, -1.6, 0.5, -0.15, 0.0, mats["stone"])
    flush()
    # the terrace as a collection: placed again opposite (turned round) and across the end of the street
    col = bpy.data.collections.new("terrace")
    bpy.context.scene.collection.children.link(col)
    for o in list(bpy.context.scene.collection.objects):
        bpy.context.scene.collection.objects.unlink(o); col.objects.link(o)
    for name, loc, rot in (("opposite", (L - 3.0, -22.25, 0), math.pi),
                           ("end", (L + 15.0, L / 2 - 14.0, 0), -math.pi / 2)):
        inst = bpy.data.objects.new(name, None)
        inst.instance_type = "COLLECTION"; inst.instance_collection = col
        inst.location = loc; inst.rotation_euler = (0, 0, rot)
        bpy.context.scene.collection.objects.link(inst)
    # the street itself: pavements both sides, kerbs, a wet road, lamp posts both sides
    road, pave = ground_mats()
    X0, X1 = -40, L + 13.4
    for y0, y1 in ((-6.0, -1.6), (-20.65, -16.25)):
        box("pavement", X0, X1, y0, y1, -0.15, 0.0, pave)
    box("kerb", X0, X1, -6.25, -6.0, -0.15, 0.0, mats["stone"])
    box("kerb2", X0, X1, -16.25, -16.0, -0.15, 0.0, mats["stone"])
    box("road", X0, L + 40, -16.0, -6.25, -0.3, -0.15, road)
    box("pave_end", L + 10, L + 15, -60, 40, -0.15, 0.0, pave)
    lampm = mats["lamp_glass"]
    for y in (-5.6, -16.65):
        for x in range(-8 if y > -10 else -1, int(L) + 10, 15):
            cyl("lp", x, y, 0.0, 0.5, 0.13, iron, 16)
            cyl("lp2", x, y, 0.5, 4.3, 0.06, iron, 16)
            box("lantern", x - 0.2, x + 0.2, y - 0.2, y + 0.2, 4.3, 4.85, lampm)
            box("lantop", x - 0.26, x + 0.26, y - 0.26, y + 0.26, 4.85, 4.95, iron)
            light("POINT", (x, y, 4.55), 900, (1.0, 0.66, 0.36), 0.15)
    flush()


def world():
    w = bpy.data.worlds.new("dusk"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.32, 0.17, 0.12, 1)     # warm last light at the horizon
    e[1].position = 0.35; e[1].color = (0.018, 0.03, 0.085, 1)  # deep blue overhead
    m = ramp.color_ramp.elements.new(0.12); m.color = (0.08, 0.075, 0.13, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    # Generated Z for the world runs from -1 (down) to 1 (up): remap so 0 is the horizon
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0
    nt.links.remove(nt.links[-1]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.6
    nt.links.new(bg.outputs[0], out.inputs["Surface"])


# ---------------------------------------------------------------- shots
def cam(name, lens, fstop, focus):
    c = bpy.data.cameras.new(name); c.lens = lens
    c.dof.use_dof = fstop is not None
    if fstop:
        c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def look(o, frm, to):
    o.location = Vector(frm)
    d = Vector(to) - Vector(frm)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def keyed_move(o, a_from, a_to, b_from, b_to, n):
    look(o, a_from, a_to); o.keyframe_insert("location", frame=1); o.keyframe_insert("rotation_euler", frame=1)
    look(o, b_from, b_to); o.keyframe_insert("location", frame=n); o.keyframe_insert("rotation_euler", frame=n)
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"


X2 = 2 * HW + BAYS[0]  # the door of the third house
SHOTS = {  # name: (seconds, lens, fstop, focus m, from_a, to_a, from_b, to_b)
    "street": (5.0, 24, 4.0, 14, (-9, -8.5, 1.55), (30, 2, 7.0), (-7.2, -8.3, 1.6), (32, 2, 7.2)),
    "windows": (4.5, 55, None, 0, (3 * HW + 3.3, -17, 7.5), (3 * HW + 3.3, 0, 9.3), (3 * HW + 3.3, -16.2, 7.6),
                (3 * HW + 3.3, 0, 9.35)),
    "portico": (4.5, 45, 2.8, 4.2, (X2 - 1.9, -5.2, 1.5), (X2, 0, 2.2), (X2 - 1.55, -4.7, 1.55), (X2, 0, 2.25)),
    "railings": (4.5, 35, 2.0, 1.1, (4 * HW + 0.5, -2.35, 0.95), (4 * HW + 8, -1.4, 1.2), (4 * HW + 1.6, -2.35, 1.0),
                 (4 * HW + 9, -1.4, 1.25)),
    "facade": (4.5, 22, None, 0, (4 * HW + 3.3, -9.5, 1.2), (4 * HW + 3.3, 0, 10.5), (4 * HW + 3.3, -9.5, 1.2),
               (4 * HW + 3.3, 0, 13)),
    "close": (5.0, 30, 5.6, 20, (-6, -10.5, 2.2), (28, 1, 8.5), (-4.6, -10.1, 2.35), (28, 1, 8.6)),
    "end": (5.0, 26, 8.0, 22, (-5, -10.8, 1.8), (30, -2, 5.5), (-7.5, -11.5, 5.0), (30, -2, 4.2)),  # rising crane
}


def lights_on_sequence(n):
    """windows shot: four rooms of the framed house light up one after another (the four flats)."""
    h = 3
    order = [f"h{h}_w21", f"h{h}_w10", f"h{h}_w32", f"h{h}_w12"]
    for k, name in enumerate(order):
        L = LIT.get(name)
        if L is None:  # make sure it exists: switch on a light in that room
            f, b = int(name[-2]), int(name[-1])
            zb, hh, w = FLOORS[f]
            L = light("AREA", (h * HW + BAYS[b], 2.0, zb + hh + 0.15), 0, (1.0, 0.7, 0.42), 1.2, name)
        if LIT_N is not None:  # a still with the first LIT_N rooms on
            L.data.energy = 520 if k < LIT_N else 0
            continue
        on = 18 + k * 14
        L.data.energy = 0; L.data.keyframe_insert("energy", frame=on)
        L.data.energy = 520; L.data.keyframe_insert("energy", frame=on + 8)
        L.data.energy = 0; L.data.keyframe_insert("energy", frame=1)


def setup(res, samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
    sc.cycles.light_sampling_threshold = 0.01
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = "PNG"
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.render.use_overwrite = False; sc.render.use_placeholder = True  # resumable: frames already done are skipped


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    shot, out = a[0], a[1]
    opt = {k: a[i + 1] for i, k in enumerate(a) if k.startswith("--") and i + 1 < len(a)}
    res = tuple(int(v) for v in opt.get("--res", "1080x1920").split("x"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    street(); world()
    secs, lens, fstop, focus, fa, ta, fb, tb = SHOTS[shot]
    n = int(secs * FPS)
    c = cam(shot, lens, fstop, focus)
    keyed_move(c, fa, ta, fb, tb, n)
    global LIT_N
    if "--lit" in opt:
        LIT_N = int(opt["--lit"])
    if shot == "windows":
        lights_on_sequence(n)
    setup(res, int(opt.get("--samples", 32)))
    sc = bpy.context.scene
    os.makedirs(out, exist_ok=True)
    if "--still" in opt:
        f = max(1, int(float(opt["--still"]) * FPS))
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, opt.get("--name", f"{shot}_still") + ".png")
        bpy.ops.render.render(write_still=True)
        return
    f0, f1 = (int(v) for v in opt.get("--frames", f"1-{n}").split("-"))
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.filepath = os.path.join(out, f"{shot}_")
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
