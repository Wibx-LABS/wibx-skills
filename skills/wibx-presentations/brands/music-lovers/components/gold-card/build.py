"""Cartão Music Lovers Gold Edition em 3D, balançando em laço. Roda DENTRO do Blender (5.x):

  blender -b --factory-startup --python build.py -- --logo ../../assets/logo.svg --font unbounded-800.woff \
      --blend gold-card.blend [--frames <pasta>] [--still <pose.png>] [--size 600]

Monta a cena do zero (nada de arte pronta: o símbolo M vem do logo oficial), grava o .blend e,
com --frames, renderiza o laço (120 quadros = 4 s a 30 fps, quadro 121 = quadro 1) com fundo transparente.
--still grava uma pose parada em 2x para o PDF. A montagem do WebP fica no make.sh.
Referência visual: GOLDCARDML.webp do musiclovers.app (moldura dourada, painel escuro com M em relevo).
"""
import math
import sys
import argparse

import os

import addon_utils
import bpy
from mathutils import Vector

a = argparse.ArgumentParser()
a.add_argument("--logo", required=True)
a.add_argument("--font", required=True)
a.add_argument("--blend", required=True)
a.add_argument("--frames")
a.add_argument("--still")
a.add_argument("--size", type=int, default=600)
args = a.parse_args(sys.argv[sys.argv.index("--") + 1:])

W, H, R = 2.0, 2.7, 0.22          # cartão (proporção da arte do site)
FRAMES, FPS = 120, 30

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(name, rgb, metal, rough, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    return m


GOLD = mat("ouro", (1.0, 0.52, 0.10), 1.0, 0.28)
INK = mat("painel", (0.004, 0.004, 0.004), 0.0, 0.6, 0.04)
WEAVE = mat("trama", (0.022, 0.018, 0.012), 0.4, 0.5, 0.2)


def rr_points(w, h, r, cy=0.0, n=14):
    """Contorno de retângulo arredondado (anti-horário)."""
    pts = []
    for cx, cyy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                        (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            t = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(t), cy + cyy + r * math.sin(t)))
    return pts


def slab(name, outlines, depth, bevel, material, z):
    """Placa a partir de contornos 2D (contorno interno vira furo)."""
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


card = bpy.data.objects.new("Cartao", None)
sc.collection.objects.link(card)

# moldura (anel) + painel escuro rebaixado; a base inferior é mais larga para o "GOLD EDITION"
PW, PH, PCY = W - 0.2, H - 0.42, 0.11
frame = slab("moldura", [rr_points(W, H, R), rr_points(PW, PH, R * 0.6, PCY)], 0.04, 0.012, GOLD, 0)
back = slab("fundo", [rr_points(W - 0.02, H - 0.02, R)], 0.02, 0.0, GOLD, -0.01)
panel = slab("painel", [rr_points(PW + 0.02, PH + 0.02, R * 0.6, PCY)], 0.012, 0.0, INK, 0.0)

# símbolo M do logo oficial (primeiro path do SVG)
addon_utils.enable("io_curve_svg")
before = set(bpy.data.objects)
bpy.ops.import_curve.svg(filepath=args.logo)
imported = [o for o in bpy.data.objects if o not in before]
sym = min(imported, key=lambda o: o.name)        # "Curve" = primeiro path
for o in imported:
    if o is not sym:
        bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if sym.name in c.objects and c is not sc.collection:
        sc.collection.objects.link(sym)
        c.objects.unlink(sym)
        bpy.data.collections.remove(c)


def fit(ob, width, x, y, z):
    """Centraliza e escala um objeto 2D para a largura pedida."""
    bpy.context.view_layer.update()
    xs = [(ob.matrix_world @ Vector(v)).x for v in ob.bound_box]
    k = width / (max(xs) - min(xs))
    ob.scale = [s * k for s in ob.scale]
    bpy.context.view_layer.update()
    xs = [(ob.matrix_world @ Vector(v)).x for v in ob.bound_box]
    ys = [(ob.matrix_world @ Vector(v)).y for v in ob.bound_box]
    ob.location.x += x - (max(xs) + min(xs)) / 2
    ob.location.y += y - (max(ys) + min(ys)) / 2
    ob.location.z = z


sym.data.materials.clear()
big = sym
big.name = "M"
big.data.extrude = 0.0009     # em unidades do SVG importado (escala pequena); ajustado abaixo
fit(big, 1.25, 0, 0.32, 0.03)
big.data.extrude = 0.035 / big.scale.z if big.scale.z else 0.035
big.data.bevel_depth = 0.008 / big.scale.z
big.data.bevel_resolution = 3
big.data.materials.append(GOLD)

# trama de M pequenos no painel (o padrão da arte), por modificadores Array
tile = big.copy()
tile.data = big.data.copy()
tile.name = "trama"
sc.collection.objects.link(tile)
tile.data.materials.clear()
tile.data.materials.append(WEAVE)
tile.data.extrude = 0.002 / big.scale.z
tile.data.bevel_depth = 0
STEP_X, STEP_Y, TW = 0.125, 0.135, 0.085
NX, NY = int((PW - 0.16) / STEP_X), int((PH - 0.16) / STEP_Y)
fit(tile, TW, -STEP_X * (NX - 1) / 2, PCY - STEP_Y * (NY - 1) / 2, 0.013)
for axis, n, step in ((0, NX, STEP_X), (1, NY, STEP_Y)):
    m = tile.modifiers.new(f"grade{axis}", "ARRAY")
    m.count = n
    m.use_relative_offset = False
    m.use_constant_offset = True
    off = [0, 0, 0]
    off[axis] = step / tile.scale[axis]
    m.constant_offset_displace = off

# textos (Unbounded 800, OFL: substituta livre da Telgra do site)
font = bpy.data.fonts.load(args.font)


def text(name, body, width, y, z, depth, material, spacing=1.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = font
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.space_character = spacing
    cu.extrude = depth
    cu.bevel_depth = depth * 0.4
    cu.materials.append(material)
    ob = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(ob)
    fit(ob, width, 0, y, z)
    k = ob.scale.x
    cu.extrude, cu.bevel_depth = depth / k, depth * 0.4 / k
    return ob


text("nome", "MUSIC LOVERS", 1.28, -0.72, 0.03, 0.012, GOLD, 1.05)
text("edicao", "GOLD EDITION", 0.78, -H / 2 + 0.105, 0.052, 0.004, INK, 1.1)

for ob in list(sc.collection.objects):
    if ob is not card:
        ob.parent = card

# movimento: balanço em Y com leve inclinação e flutuação; laço perfeito (quadro 121 = quadro 1)
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"   # laço sem freio nas pontas
for f in range(1, FRAMES + 2):
    t = 2 * math.pi * (f - 1) / FRAMES
    card.rotation_euler = (math.radians(7) * math.sin(t + math.pi / 2) - math.radians(4),
                           math.radians(32) * math.sin(t), math.radians(2) * math.sin(t))
    card.location = (0, 0.04 * math.sin(2 * t), 0)
    card.keyframe_insert("rotation_euler", frame=f)
    card.keyframe_insert("location", frame=f)

# câmera, luz e mundo (HDRI de estúdio que vem com o Blender, só para reflexo: fundo transparente)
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
nt.nodes["Background"].inputs["Strength"].default_value = 1.1
sc.world = world

for name, loc, energy, size in (("chave", (-3.5, 4, 6), 900, 3), ("recorte", (4, -2, 3), 500, 2), ("topo", (0, 6, 2), 300, 4)):
    lt = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    lt.data.energy, lt.data.size = energy, size
    lt.location = loc
    sc.collection.objects.link(lt)
    c = lt.constraints.new("TRACK_TO")
    c.target = card

# rebatedor: placa de luz atrás da câmera, invisível para ela; é o que o ouro reflete de frente
ref = bpy.data.objects.new("rebatedor", bpy.data.meshes.new("rebatedor"))
ref.data.from_pydata([(-4, -3, 0), (4, -3, 0), (4, 5, 0), (-4, 5, 0)], [], [(0, 1, 2, 3)])
ref.location = (-1.5, 1.0, 16)
ref.rotation_euler = (math.radians(180), 0, 0)
em = bpy.data.materials.new("luz")
em.use_nodes = True
en = em.node_tree.nodes
en.remove(en["Principled BSDF"])
e = en.new("ShaderNodeEmission")
e.inputs["Strength"].default_value = 1.7
em.node_tree.links.new(e.outputs[0], en["Material Output"].inputs[0])
ref.data.materials.append(em)
ref.visible_camera = False
sc.collection.objects.link(ref)

r = sc.render
r.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 48
if hasattr(sc.eevee, "use_raytracing"):
    sc.eevee.use_raytracing = True
r.film_transparent = True
r.resolution_x, r.resolution_y = args.size, round(args.size * 1.27)
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "Medium High Contrast" if "Medium High Contrast" in [
    i.identifier for i in sc.view_settings.bl_rna.properties["look"].enum_items] else "None"

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
print("BLEND", args.blend, flush=True)

if args.still:
    r.resolution_percentage = 200
    sc.frame_set(1 + FRAMES // 4)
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
