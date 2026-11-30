"""Cena 3D: recepção de clínica vazia à noite; o celular no balcão acende com a mensagem de um cliente.
Uso: python3 cena.py [--frame N] [--pct 50] [--samples 24] [--out pasta]
"""
import bpy, math, sys, os, argparse
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--frame", type=int, default=None)   # renderiza só um quadro (teste)
ap.add_argument("--pct", type=int, default=50)       # % de 1080x1920
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--out", default="/home/claude/cena3d/frames")
ap.add_argument("--start", type=int, default=1)
ap.add_argument("--end", type=int, default=120)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

AQUI = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- materiais ----------
def mat(nome, cor, rough=0.5, metal=0.0, emis=None, emis_str=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1)
        b.inputs["Emission Strength"].default_value = emis_str
    return m

def piso():
    m = bpy.data.materials.new("piso"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 40
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.16, 0.13, 0.11, 1)
    ramp.color_ramp.elements[1].color = (0.24, 0.2, 0.16, 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    return m

M_PAREDE = mat("parede", (0.62, 0.64, 0.68), 0.9)
M_BALCAO = mat("balcao", (0.85, 0.86, 0.88), 0.4)
M_TAMPO = mat("tampo", (0.33, 0.22, 0.14), 0.3)
M_CADEIRA = mat("cadeira", (0.1, 0.12, 0.2), 0.6)
M_METAL = mat("metal", (0.6, 0.6, 0.62), 0.3, 1.0)
M_VASO = mat("vaso", (0.9, 0.9, 0.88), 0.5)
M_FOLHA = mat("folha", (0.06, 0.18, 0.08), 0.6)
M_CELULAR = mat("celular", (0.02, 0.02, 0.025), 0.25, 0.6)
M_RELOGIO = mat("relogio", (0.03, 0.03, 0.04), 0.4)
M_DIGITO = mat("digito", (0.3, 0.6, 1.0), 0.5, emis=(0.3, 0.6, 1.0), emis_str=4)
M_LOGO = mat("letreiro", (0.15, 0.4, 1.0), 0.5, emis=(0.2, 0.45, 1.0), emis_str=0.0)

def caixa(nome, loc, dim, m, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = nome
    o.scale = (dim[0] / 2, dim[1] / 2, dim[2] / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o

# ---------- ambiente ----------
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
bpy.context.object.data.materials.append(piso())
caixa("parede_fundo", (0, 3.0, 1.6), (10, 0.1, 3.2), M_PAREDE, 0)
caixa("parede_esq", (-3.2, 0, 1.6), (0.1, 8, 3.2), M_PAREDE, 0)
caixa("teto", (0, 0, 3.2), (10, 8, 0.1), M_PAREDE, 0)
# parede direita com janela (abertura)
caixa("parede_dir_baixo", (3.2, 0.5, 0.45), (0.1, 6, 0.9), M_PAREDE, 0)
caixa("parede_dir_cima", (3.2, 0.5, 2.85), (0.1, 6, 0.7), M_PAREDE, 0)
caixa("parede_dir_a", (3.2, -2.0, 1.6), (0.1, 1.0, 1.5), M_PAREDE, 0)
caixa("parede_dir_b", (3.2, 2.6, 1.6), (0.1, 0.8, 1.5), M_PAREDE, 0)
for z in (0.9, 2.5):  # caixilho
    caixa("caixilho", (3.17, 0.4, z), (0.06, 3.4, 0.05), M_METAL, 0.005)
caixa("caixilho_v", (3.17, 0.4, 1.7), (0.06, 0.04, 1.6), M_METAL, 0.005)

# balcão da recepção
caixa("balcao", (0, 0.65, 0.55), (2.6, 0.7, 1.1), M_BALCAO, 0.02)
caixa("tampo", (0, 0.6, 1.125), (2.75, 0.85, 0.05), M_TAMPO, 0.01)
caixa("frisos", (0, 0.29, 0.55), (2.62, 0.02, 0.06), M_TAMPO, 0.003)

# letreiro na parede do fundo (acende junto com o celular)
bpy.ops.object.text_add(location=(0, 2.94, 2.25), rotation=(math.radians(90), 0, 0))
t = bpy.context.object; t.data.body = "RECEPÇÃO"; t.data.align_x = "CENTER"
t.data.size = 0.16; t.data.extrude = 0.01
t.data.font = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-Light.otf")
t.data.materials.append(mat("letreiro_txt", (0.8,0.85,1.0), 0.5, emis=(0.75,0.82,1.0), emis_str=1.2))
t.location.x = -0.15

# relógio digital na parede: 21:47
caixa("relogio", (1.15, 2.93, 2.05), (0.62, 0.05, 0.24), M_RELOGIO, 0.01)
bpy.ops.object.text_add(location=(1.15, 2.9, 1.99), rotation=(math.radians(90), 0, 0))
t = bpy.context.object; t.data.body = "21:47"; t.data.align_x = "CENTER"; t.data.size = 0.16
t.data.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
t.data.materials.append(M_DIGITO)

# cadeiras de espera
for i, x in enumerate((-2.4, -1.75, -1.1)):
    caixa("assento", (x, 2.3, 0.45), (0.55, 0.5, 0.08), M_CADEIRA, 0.03)
    caixa("encosto", (x, 2.55, 0.75), (0.55, 0.07, 0.55), M_CADEIRA, 0.03)
    for dx in (-0.22, 0.22):
        caixa("perna", (x + dx, 2.3, 0.21), (0.03, 0.4, 0.42), M_METAL, 0.005)

# planta
bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.45, location=(2.4, 2.4, 0.225))
bpy.context.object.data.materials.append(M_VASO)
import random; random.seed(4)
for i in range(14):
    a = random.uniform(0, 6.28); r = random.uniform(0.05, 0.25)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.12, 0.2),
        location=(2.4 + r * math.cos(a), 2.4 + r * math.sin(a), random.uniform(0.6, 1.3)))
    o = bpy.context.object; o.scale = (1, 1, 1.6); o.data.materials.append(M_FOLHA)

# objetos no balcão: caneca, caderno
bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.1, location=(-0.6, 0.55, 1.2))
bpy.context.object.data.materials.append(M_VASO)
caixa("caderno", (-0.25, 0.7, 1.16), (0.3, 0.22, 0.02), M_CADEIRA, 0.004)
bpy.context.object.rotation_euler.z = math.radians(-12)

# ---------- celular ----------
PX, PY, PZ = 0.32, 0.42, 1.158
cel = caixa("celular", (PX, PY, PZ), (0.074, 0.155, 0.009), M_CELULAR, 0.006)
cel.rotation_euler.z = math.radians(18)
bpy.ops.mesh.primitive_plane_add(size=1, location=(PX, PY, PZ + 0.0047))
tela = bpy.context.object; tela.name = "tela"
tela.scale = (0.068 / 2 * 2, 0.149 / 2 * 2, 1)  # plano de 1x1 -> 0.068 x 0.149
tela.scale = (0.068, 0.149, 1)
tela.rotation_euler.z = math.radians(18)
mt = bpy.data.materials.new("tela"); mt.use_nodes = True
nt = mt.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
img = nt.nodes.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(os.path.join(AQUI, "tela.png"))
emi = nt.nodes.new("ShaderNodeEmission")
glossy = nt.nodes.new("ShaderNodeBsdfGlossy"); glossy.inputs["Roughness"].default_value = 0.05
glossy.inputs["Color"].default_value = (0.02, 0.02, 0.02, 1)
add = nt.nodes.new("ShaderNodeAddShader")
nt.links.new(img.outputs["Color"], emi.inputs["Color"])
nt.links.new(emi.outputs["Emission"], add.inputs[0])
nt.links.new(glossy.outputs["BSDF"], add.inputs[1])
nt.links.new(add.outputs["Shader"], out.inputs["Surface"])
tela.data.materials.append(mt)

# luz que a tela joga no balcão
bpy.ops.object.light_add(type="AREA", location=(PX, PY, PZ + 0.02))
luz_tela = bpy.context.object.data; luz_tela.shape = "RECTANGLE"
luz_tela.size, luz_tela.size_y = 0.07, 0.15; luz_tela.color = (0.55, 0.55, 1.0)
bpy.context.object.rotation_euler.z = math.radians(18)

# ---------- luz da noite ----------
bpy.ops.object.light_add(type="AREA", location=(4.2, 0.4, 2.0))
lua = bpy.context.object; lua.data.size = 2.5; lua.data.energy = 1600
lua.data.color = (0.45, 0.6, 1.0)
lua.rotation_euler = (0, math.radians(-75), 0)
bpy.ops.object.light_add(type="AREA", location=(-1.0, -1.5, 3.1))  # preenchimento bem fraco
fill = bpy.context.object; fill.data.size = 2; fill.data.energy = 25; fill.data.color = (0.5, 0.55, 0.8)
w = bpy.data.worlds.new("noite"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.03, 0.07, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4

# ---------- animação: celular acende ----------
sc.frame_start, sc.frame_end = 1, 120
sc.render.fps = 30
ACENDE = 36
def chave(sock, valores):
    for f, v in valores:
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
chave(emi.inputs["Strength"], [(1, 0.0), (ACENDE, 0.0), (ACENDE + 5, 0.55), (120, 0.55)])
for f, v in [(1, 0), (ACENDE, 0), (ACENDE + 5, 0.35), (120, 0.35)]:
    luz_tela.energy = v; luz_tela.keyframe_insert("energy", frame=f)

# ---------- câmera: aproximação lenta até o celular ----------
bpy.ops.object.empty_add(location=(PX, PY, PZ + 0.01)); alvo = bpy.context.object
for f, loc in [(1, (0.55, 1.2, 1.55)), (50, (0.4, 0.8, 1.3)), (120, (PX, PY + 0.005, PZ + 0.01))]:
    alvo.location = loc; alvo.keyframe_insert("location", frame=f)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
tr = cam.constraints.new("TRACK_TO"); tr.target = alvo
tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
cam.data.lens = 35
cam.data.dof.use_dof = True; cam.data.dof.focus_object = alvo; cam.data.dof.aperture_fstop = 2.0
for f, loc, lens in [(1, (-0.55, -2.6, 1.75), 28), (120, (0.27, 0.15, 1.46), 52)]:
    cam.location = loc; cam.keyframe_insert("location", frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
for fc in (cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []):
    for k in fc.keyframe_points:
        k.interpolation = "BEZIER"; k.easing = "EASE_IN_OUT"

# ---------- render ----------
r = sc.render
r.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = args.samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.cycles.use_adaptive_sampling = True
r.resolution_x, r.resolution_y = 1080, 1920
r.resolution_percentage = args.pct
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy" if "AgX - Punchy" in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items] else "None"
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 92
os.makedirs(args.out, exist_ok=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, "recepcao_noite.blend"))
if args.frame:
    sc.frame_set(args.frame)
    r.filepath = os.path.join(args.out, f"teste_{args.frame:04d}.jpg")
    bpy.ops.render.render(write_still=True)
else:
    sc.frame_start, sc.frame_end = args.start, args.end
    sc.frame_step = 2
    r.filepath = os.path.join(args.out, "f_")
    bpy.ops.render.render(animation=True)
