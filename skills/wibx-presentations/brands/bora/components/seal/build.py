"""Selo de missão Bora em 3D, girando em laço. Roda DENTRO do Blender (5.x):

  blender -b --factory-startup --python build.py -- --logo ../../assets/logo.svg \
      --blend seal.blend [--frames <pasta>] [--still <pose.png>] [--size 480]

Monta a cena do zero (o símbolo da seta no círculo vem do logo oficial, último path do SVG), grava o .blend
e, com --frames, renderiza o laço (120 quadros = 4 s a 30 fps, quadro 121 = quadro 1) com fundo transparente.
--still grava uma pose parada em 2x para o PDF. A montagem do WebP fica no make.sh.
Referência visual: o selo recortado do botão Play no app Bora.Club (roseta verde com miolo escuro).
"""
import argparse
import math
import os
import sys

import addon_utils
import bpy
from mathutils import Vector

a = argparse.ArgumentParser()
a.add_argument("--logo", required=True)
a.add_argument("--blend", required=True)
a.add_argument("--frames")
a.add_argument("--still")
a.add_argument("--size", type=int, default=480)
args = a.parse_args(sys.argv[sys.argv.index("--") + 1:])

R, LOBES, WAVE = 1.0, 16, 0.05      # roseta: raio, número de lóbulos, fundura da onda
FRAMES, FPS = 120, 30

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def srgb(h):
    """HEX do brand.json para cor linear do Blender."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mat(name, hexcolor, metal, rough, coat=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*srgb(hexcolor), 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if "Coat Weight" in p.inputs:
        p.inputs["Coat Weight"].default_value = coat
    p.inputs["Specular IOR Level"].default_value = spec
    return m


GREEN = mat("verde-app", "#13c000", 0.0, 0.38, 0.15)    # plástico brilhante, como o selo do app
LIME = mat("lima", "#d7ff1f", 0.0, 0.3, 0.1)
INK = mat("miolo", "#111111", 0.0, 0.7, 0.0, 0.08)


def outline(r_of_t, n=256):
    return [(r_of_t(2 * math.pi * i / n) * math.cos(2 * math.pi * i / n),
             r_of_t(2 * math.pi * i / n) * math.sin(2 * math.pi * i / n)) for i in range(n)]


def slab(name, outlines, depth, bevel, material, z):
    """Placa a partir de contornos 2D (contorno interno vira furo). Extrusão vai de z-depth a z+depth."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = depth
    cu.bevel_depth = bevel
    cu.bevel_resolution = 4
    for pts in outlines:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, (x, y) in zip(sp.points, pts):
            p.co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu)
    ob.location.z = z
    cu.materials.append(material)
    sc.collection.objects.link(ob)
    return ob


seal = bpy.data.objects.new("Selo", None)
sc.collection.objects.link(seal)

T, BV = 0.09, 0.03                                          # meia espessura do selo e chanfro da borda
F = T + BV                                                  # face da roseta (o chanfro soma à extrusão)
slab("roseta", [outline(lambda t: R * (1 + WAVE * math.cos(LOBES * t)))], T, BV, GREEN, 0)
for side in (1, -1):
    slab(f"miolo{side}", [outline(lambda t: R * 0.74)], 0.012, 0.0, INK, side * (F + 0.012))
    slab(f"anel{side}", [outline(lambda t: R * 0.84), outline(lambda t: R * 0.78)], 0.02, 0.008, LIME, side * (F + 0.02))

# símbolo da seta no círculo: último path do logo oficial (o mais à direita)
addon_utils.enable("io_curve_svg")
before = set(bpy.data.objects)
bpy.ops.import_curve.svg(filepath=args.logo)
imported = [o for o in bpy.data.objects if o not in before]
bpy.context.view_layer.update()


def cx(o):
    xs = [(o.matrix_world @ Vector(v)).x for v in o.bound_box]
    return (max(xs) + min(xs)) / 2


sym = max(imported, key=cx)
for o in imported:
    if o is not sym:
        bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if sym.name in c.objects and c is not sc.collection:
        sc.collection.objects.link(sym)
        c.objects.unlink(sym)
        bpy.data.collections.remove(c)


def fit(ob, width, z):
    """Centraliza em (0, 0) e escala um objeto 2D para a largura pedida."""
    bpy.context.view_layer.update()
    xs = [(ob.matrix_world @ Vector(v)).x for v in ob.bound_box]
    k = width / (max(xs) - min(xs))
    ob.scale = [s * k for s in ob.scale]
    bpy.context.view_layer.update()
    xs = [(ob.matrix_world @ Vector(v)).x for v in ob.bound_box]
    ys = [(ob.matrix_world @ Vector(v)).y for v in ob.bound_box]
    ob.location.x -= (max(xs) + min(xs)) / 2
    ob.location.y -= (max(ys) + min(ys)) / 2
    ob.location.z = z


sym.name = "simbolo"
sym.data.materials.clear()
sym.data.materials.append(LIME)
fit(sym, 1.08, F + 0.05)
sym.data.extrude = 0.03 / sym.scale.z
sym.data.bevel_depth = 0.008 / sym.scale.z
sym.data.bevel_resolution = 3

# verso: o mesmo símbolo girado 180° em Y, para a seta apontar para a frente dos dois lados
back = sym.copy()
back.data = sym.data.copy()
back.name = "simbolo-verso"
sc.collection.objects.link(back)
back.location = (-sym.location.x, sym.location.y, -(F + 0.05))
back.rotation_euler = (0, math.pi, 0)

for ob in list(sc.collection.objects):
    if ob is not seal:
        ob.parent = seal

# movimento: volta inteira em Y com leve inclinação e flutuação; laço perfeito (quadro 121 = quadro 1)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
for f in range(1, FRAMES + 2):
    t = 2 * math.pi * (f - 1) / FRAMES
    seal.rotation_euler = (math.radians(10) * math.sin(t + math.pi / 2) - math.radians(6), t, 0)
    seal.location = (0, 0.05 * math.sin(2 * t), 0)
    seal.keyframe_insert("rotation_euler", frame=f)
    seal.keyframe_insert("location", frame=f)

cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
cam.data.lens = 85
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = 24
cam.location = (0, 0, 12.2)
sc.collection.objects.link(cam)
sc.camera = cam

hdr = os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "studio.exr")
world = bpy.data.worlds.new("mundo")
world.use_nodes = True
nt = world.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(hdr)
nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
nt.nodes["Background"].inputs["Strength"].default_value = 0.55
sc.world = world

for name, loc, energy, size in (("chave", (-3.5, 4, 6), 450, 3), ("recorte", (4, -2, 3), 350, 2), ("topo", (0, 6, 2), 150, 4)):
    lt = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    lt.data.energy, lt.data.size = energy, size
    lt.location = loc
    sc.collection.objects.link(lt)
    lt.constraints.new("TRACK_TO").target = seal

r = sc.render
r.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 48
if hasattr(sc.eevee, "use_raytracing"):
    sc.eevee.use_raytracing = True
r.film_transparent = True
r.resolution_x = r.resolution_y = args.size
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
print("BLEND", args.blend, flush=True)

if args.still:
    r.resolution_percentage = 200
    sc.frame_set(1 + FRAMES // 16)            # quase de frente, com a espessura aparecendo
    r.filepath = os.path.abspath(args.still)
    bpy.ops.render.render(write_still=True)
    r.resolution_percentage = 100
    print("STILL", args.still, flush=True)
if args.frames:
    for f in range(1, FRAMES + 1):
        sc.frame_set(f)
        r.filepath = os.path.join(os.path.abspath(args.frames), f"f_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDER", f, flush=True)
