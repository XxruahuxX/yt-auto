"""Pulido «pro» del pipeline 3D. Se aplica al final de cada escena, antes de renderizar:

    from .pulido import finalizar
    finalizar(sc, FPS, n_fotogramas, ancho, alto)

Qué hace (cada parte se puede desactivar):
- interpolación: Bézier con tiradores auto-clamped (sin pasarse de la pose) y cortes de plano secos;
- follow-through / overlap: codos y cuello van 1-2 fotogramas por detrás del tronco, como en animación
  profesional (las partes del cuerpo no se mueven todas a la vez);
- micro-movimiento: ruido suave de tronco y cabeza para que nadie se quede congelado entre poses;
- cámara: seguimiento con muelle crítico (en vez de un TRACK_TO rígido), leve cámara en mano y
  profundidad de campo enfocada en el sujeto;
- luz: sol más definido, luz de recorte (rim) sin sombra y cielo de relleno;
- materiales: tejido con trama, piel con variación, pelo con brillo, césped con más detalle;
- render: motion blur, más muestras adaptativas, denoise OIDN con albedo/normales y viñeta suave.
"""
from __future__ import annotations

import math
import os

import bpy
from mathutils import Vector

from .core import all_fcurves

PRO = os.environ.get("B3D_PRO", "1") != "0"      # B3D_PRO=0 vuelve al acabado antiguo


# ------------------------------------------------------------------ animación
def interpolar(sc):
    """Bézier auto-clamped en todo y CONSTANT en el fotograma anterior a un corte de plano."""
    cuts = sorted(m.frame for m in sc.timeline_markers if m.frame > 1)
    for o in bpy.data.objects:
        if _es_fisica(o):
            continue                              # física horneada fotograma a fotograma: se queda lineal
        lineal = o.name == "paisaje" or o.get("lineal", False)    # fondos que pasan a velocidad constante
        for fc in all_fcurves(o):
            if fc.modifiers:
                continue
            kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            for i, kp in enumerate(kps):
                kp.interpolation = "LINEAR" if lineal else "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
                if i + 1 < len(kps):
                    nf = kps[i + 1].co.x
                    if any(kp.co.x < c and c <= nf <= c + 1 for c in cuts) and not _sigue(kps, i):
                        kp.interpolation = "CONSTANT"
            fc.update()


def _sigue(kps, i):
    """La clave del corte es una más de un movimiento muestreado cada pocos fotogramas (trozos que vuelan, un tira y afloja):
    no hay cambio de sitio que esconder, así que no se para antes del corte."""
    if i == 0 or i + 2 >= len(kps):
        return False
    a, b, c, d = (kps[j].co for j in range(i - 1, i + 3))
    h = c.x - b.x
    if not (1 < h <= 5 and abs(b.x - a.x - h) <= 1 and abs(d.x - c.x - h) <= 1):
        return False
    return abs(c.y - b.y) <= 2.0 * max(abs(b.y - a.y), abs(d.y - c.y)) + 1e-4


def _es_fisica(o):
    return o.get("fisica", False) or o.name.endswith("_fis")


def _personajes():
    return sorted({o.name[:-len("_codoL")] for o in bpy.data.objects if o.name.endswith("_codoL")})


def _desplaza(o, frames, paths=("rotation_euler",), cortes=()):
    """Retrasa la animación `frames` fotogramas re-muestreando cada F-curve: v'(f) = v(max(f - d, corte)),
    donde corte es el último corte de plano <= f (así nada se cuela de un plano a otro)."""
    for fc in all_fcurves(o):
        if fc.data_path not in paths or fc.modifiers or len(fc.keyframe_points) < 2:
            continue
        xs = [k.co.x for k in fc.keyframe_points]
        f0, f1 = int(min(xs)), int(max(xs)) + frames
        cs = sorted(cortes)
        vals = []
        for f in range(f0, f1 + 1):
            c = max([c for c in cs if c <= f], default=-10 ** 9)
            vals.append((f, fc.evaluate(max(f - frames, c, f0))))
        while len(fc.keyframe_points):
            fc.keyframe_points.remove(fc.keyframe_points[0], fast=True)
        fc.keyframe_points.add(len(vals))
        for kp, (f, v) in zip(fc.keyframe_points, vals):
            kp.co = (f, v)
            kp.interpolation = "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()


def overlap(codo=2, cuello=1, hombro=1):
    """Follow-through: las articulaciones distales llegan un poco después que el tronco."""
    sc = bpy.context.scene
    cortes = [m.frame for m in sc.timeline_markers if m.frame > 1]
    for n in _personajes():
        for nm in ("L", "R"):
            for pre, d in (("_codo", codo), ("_hombro", hombro)):
                o = bpy.data.objects.get(f"{n}{pre}{nm}")
                if o and d:
                    _desplaza(o, d, cortes=cortes)
        o = bpy.data.objects.get(n + "_cuello")
        if o and cuello:
            _desplaza(o, cuello, cortes=cortes)


def _fc(o, path, idx):
    for fc in all_fcurves(o):
        if fc.data_path == path and fc.array_index == idx:
            return fc
    o.keyframe_insert(path, index=idx, frame=1)
    for fc in all_fcurves(o):
        if fc.data_path == path and fc.array_index == idx:
            return fc
    return None


def micro(seed=0, tronco=0.018, cabeza=0.03):
    """Micro-movimiento continuo (peso que cambia de pie, cabeza viva). Muy suave: 1-2°."""
    for i, n in enumerate(_personajes()):
        for nm, amp, esc in (("_torso", tronco, 46), ("_cuello", cabeza, 30)):
            o = bpy.data.objects.get(n + nm)
            if not o:
                continue
            o.rotation_mode = "XYZ"
            for idx in (0, 1, 2):
                fc = _fc(o, "rotation_euler", idx)
                if fc is None:
                    continue
                md = fc.modifiers.new("NOISE")
                md.strength = amp * (0.6 if idx == 1 else 1.0)
                md.scale = esc * (1.0 + 0.17 * idx)
                md.phase = 13.7 * (i + 1) + 5.1 * idx + seed
                md.blend_in = 0


# ------------------------------------------------------------------ cámara
def _muelle(xs, fps, w=6.0):
    """Filtro de muelle críticamente amortiguado (lo que hace un operador de cámara): sigue sin tirones."""
    out, x, v = [], Vector(xs[0]), Vector((0, 0, 0))
    dt = 1.0 / fps
    for tgt in xs:
        tgt = Vector(tgt)
        for _ in range(4):
            h = dt / 4
            a = w * w * (tgt - x) - 2 * w * v
            v += a * h
            x += v * h
        out.append(x.copy())
    return out


def camaras(sc, fps, n, dof=True, fstop=2.0, suavizar=True, temblor=0.004):
    """Mejora todas las cámaras de la escena: seguimiento suave del objetivo, enfoque en él y leve
    movimiento de cámara en mano."""
    for cm in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        tt = next((c for c in cm.constraints if c.type == "TRACK_TO"), None)
        tgt = tt.target if tt else None
        if tgt is not None and suavizar and not tgt.name.endswith("_mira"):
            # objetivo que se mueve con un personaje: lo sustituimos por un vacío con muelle
            pts = []
            for f in range(1, n + 1):
                sc.frame_set(f)
                pts.append(tgt.matrix_world.translation.copy())
            sm = _muelle(pts, fps, 5.0)
            bpy.ops.object.empty_add(location=sm[0])
            e = bpy.context.active_object
            e.name = cm.name + "_sigue"
            for f, p in enumerate(sm, start=1):
                e.location = p
                e.keyframe_insert("location", frame=f)
            for fc in all_fcurves(e):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
            e["fisica"] = True
            tt.target = e
            tgt = e
        if dof and tgt is not None:
            cm.data.dof.use_dof = True
            cm.data.dof.focus_object = tgt
            cm.data.dof.aperture_fstop = fstop
            cm.data.dof.aperture_blades = 7
        if temblor:
            for idx in (0, 1, 2):
                fc = _fc(cm, "location", idx)
                if fc is None:
                    continue
                md = fc.modifiers.new("NOISE")
                md.strength = temblor * (0.5 if idx == 2 else 1.0)
                md.scale = 22 + 5 * idx
                md.phase = 3.3 + 7.1 * idx
    sc.frame_set(1)


# ------------------------------------------------------------------ luz
def luces(rim=2.2, sol_angulo=1.6, cielo=1.25):
    sol = bpy.data.objects.get("sol")
    if sol is not None:
        sol.data.angle = math.radians(sol_angulo)
        rz = sol.rotation_euler.z
        bpy.ops.object.light_add(type="SUN", location=(0, 0, 25))
        r = bpy.context.active_object
        r.name = "rim"
        r.data.energy = rim
        r.data.color = (0.82, 0.9, 1.0)
        r.data.angle = math.radians(8)
        r.data.use_shadow = False
        r.rotation_euler = (math.radians(72), 0, rz + math.pi)     # a contraluz, bajo
        r.visible_glossy = True
    w = bpy.context.scene.world
    if w and w.use_nodes:
        bg = w.node_tree.nodes.get("Background")
        if bg is not None:
            bg.inputs[1].default_value *= cielo


# ------------------------------------------------------------------ materiales
def _bsdf(m):
    if not m.use_nodes:
        return None
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _bump(m, tex_fn, fuerza, dist=0.01):
    b = _bsdf(m)
    if b is None or b.inputs["Normal"].is_linked:
        return
    nt, ln = m.node_tree.nodes, m.node_tree.links
    t = tex_fn(nt)
    bu = nt.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = fuerza
    bu.inputs["Distance"].default_value = dist
    ln.new(t.outputs[0], bu.inputs["Height"])
    ln.new(bu.outputs["Normal"], b.inputs["Normal"])


def materiales():
    def tejido(nt):
        w = nt.new("ShaderNodeTexWave")
        w.wave_type = "BANDS"
        w.inputs["Scale"].default_value = 160
        w.inputs["Distortion"].default_value = 1.5
        w.inputs["Detail"].default_value = 1
        return w

    def poro(nt):
        t = nt.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = 220
        t.inputs["Detail"].default_value = 3
        return t

    def mechas(nt):
        w = nt.new("ShaderNodeTexWave")
        w.wave_type = "RINGS"
        w.inputs["Scale"].default_value = 60
        w.inputs["Distortion"].default_value = 4
        return w

    for m in list(bpy.data.materials):
        if m.get("pulido"):
            continue
        n = m.name
        b = _bsdf(m)
        if b is None:
            continue
        if n.endswith(("_cam", "_pant", "_medias")):
            _bump(m, tejido, 0.12, 0.004)
            b.inputs["Sheen Weight"].default_value = max(b.inputs["Sheen Weight"].default_value, 0.45)
            b.inputs["Roughness"].default_value = 0.72
        elif n.endswith("_piel"):
            _bump(m, poro, 0.05, 0.002)
            b.inputs["Roughness"].default_value = 0.45
            try:
                b.inputs["Subsurface Weight"].default_value = 0.25
                b.inputs["Coat Weight"].default_value = 0.08
            except KeyError:
                pass
        elif n.endswith("_pelo"):
            _bump(m, mechas, 0.35, 0.01)
            b.inputs["Roughness"].default_value = 0.38
            b.inputs["Coat Weight"].default_value = 0.25
        elif n == "cesped":
            _cesped(m)
        m["pulido"] = True


def _cesped(m):
    """Más variación a media escala (calvas y zonas pisadas) y hojas con más relieve."""
    b = _bsdf(m)
    nt, ln = m.node_tree.nodes, m.node_tree.links
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
    if src is None:
        return
    geo = nt.new("ShaderNodeNewGeometry")
    vor = nt.new("ShaderNodeTexNoise")
    vor.inputs["Scale"].default_value = 2.2
    vor.inputs["Detail"].default_value = 8
    vor.inputs["Roughness"].default_value = 0.65
    ln.new(geo.outputs["Position"], vor.inputs["Vector"])
    ramp = nt.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.82, 0.86, 0.7, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (1.08, 1.06, 1.0, 1)
    ln.new(vor.outputs["Fac"], ramp.inputs[0])
    mix = nt.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    ln.new(src, mix.inputs["A"])
    ln.new(ramp.outputs[0], mix.inputs["B"])
    ln.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    try:
        b.inputs["Sheen Weight"].default_value = 0.35            # brillo aterciopelado de la hierba a contraluz
        b.inputs["Sheen Tint"].default_value = (0.75, 1.0, 0.6, 1)
    except (KeyError, TypeError):
        pass


def hierba(centro=(0, 0), tam=(10, 10), densidad=2600, alto=0.045, semilla=1):
    """Hierba de verdad (curvas) en una zona alrededor de la acción: se nota mucho en planos bajos."""
    m = bpy.data.materials.get("cesped")
    bpy.ops.mesh.primitive_plane_add(size=1, location=(centro[0], centro[1], 0.0005))
    pl = bpy.context.active_object
    pl.name = "hierba"
    pl.scale = (tam[0], tam[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    if m:
        pl.data.materials.append(m)
    ps = pl.modifiers.new("hierba", "PARTICLE_SYSTEM").particle_system
    st = ps.settings
    st.type = "HAIR"
    st.count = int(densidad * tam[0] * tam[1] / 25)
    st.hair_length = alto
    st.child_type = "INTERPOLATED"
    st.rendered_child_count = 12
    st.child_length = 1.0
    st.child_length_threshold = 0.4
    st.roughness_2 = 0.08
    st.roughness_endpoint = 0.02
    st.use_advanced_hair = False
    st.root_radius = 1.0
    st.tip_radius = 0.0
    try:
        st.radius_scale = 0.0035
    except AttributeError:
        pass
    st.material_slot = m.name if m else st.material_slot
    ps.seed = semilla
    pl.show_instancer_for_render = True
    return pl


# ------------------------------------------------------------------ render
def render(sc, muestras=28, mblur=True, shutter=0.45):
    c = sc.cycles
    muestras = int(os.environ.get("B3D_MUESTRAS", muestras))    # B3D_MUESTRAS=6: vistas previas rápidas para revisar
    c.samples = muestras
    sc.render.use_overwrite = not os.environ.get("B3D_REANUDAR")   # B3D_REANUDAR=1: salta los frames ya guardados
    sc.render.use_placeholder = False
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.adaptive_min_samples = min(8, muestras)
    c.use_denoising = True
    try:
        c.denoiser = "OPENIMAGEDENOISE"
        c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        rapido = os.environ.get("B3D_OIDN") == "rapido"          # B3D_OIDN=rapido: denoise más ligero
        c.denoising_prefilter = "FAST" if rapido else "ACCURATE"
        c.denoising_quality = "BALANCED" if rapido else "HIGH"
    except (TypeError, AttributeError):
        pass
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 6, 3, 3
    c.transparent_max_bounces = 64                # polvo, humo y haces se apilan: con 8 salían manchas negras
    c.sample_clamp_indirect = 6.0
    c.blur_glossy = 1.0
    if hasattr(c, "use_light_tree"):
        c.use_light_tree = False                  # son cinco soles: sin árbol de luces y con el BVH dividido, un 28 % menos de tiempo
    if hasattr(c, "debug_use_spatial_splits"):
        c.debug_use_spatial_splits = True         # y la misma imagen (medido el 31-dic-2026: la diferencia es el ruido de otra semilla)
    sc.render.filter_size = 1.2
    sc.render.use_motion_blur = mblur
    sc.render.motion_blur_shutter = shutter
    try:
        # START: el obturador abre en el fotograma y mira hacia el siguiente. Como la pose anterior a un corte
        # es CONSTANT, así ningún fotograma mezcla dos planos (con CENTER el primero tras un corte sale doble)
        sc.render.motion_blur_position = "START"
    except (AttributeError, TypeError):
        pass
    sc.render.film_transparent = False
    usar_gpu(sc)
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    _compositor(sc)


def usar_gpu(sc):
    """B3D_GPU=CUDA|OPTIX|HIP|ONEAPI: renderiza con la tarjeta gráfica (p. ej. en el PC con Windows). Si no hay
    dispositivo de ese tipo, se queda en CPU."""
    tipo = os.environ.get("B3D_GPU")
    if not tipo:
        return
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = tipo
        pr.get_devices()
        devs = [d for d in pr.devices if d.type == tipo]
        for d in pr.devices:
            d.use = d.type == tipo
        if devs:
            sc.cycles.device = "GPU"
            print("GPU:", [d.name for d in devs], flush=True)
    except Exception as e:  # noqa: BLE001
        print("sin GPU:", e, flush=True)


def _compositor(sc, vineta=0.2):
    """Viñeta suave y un poco de resplandor en luces muy brillantes. En Blender 5 el compositor es un grupo
    de nodos; si algo falla se deja sin compositor."""
    try:
        ng = bpy.data.node_groups.new("pulido_comp", "CompositorNodeTree")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        nt, ln = ng.nodes, ng.links
        rl = nt.new("CompositorNodeRLayers")
        out = nt.new("NodeGroupOutput")
        gl = nt.new("CompositorNodeGlare")
        try:
            gl.inputs["Type"].default_value = "Fog Glow"
        except (TypeError, KeyError):
            pass
        gl.inputs["Threshold"].default_value = 1.6
        gl.inputs["Strength"].default_value = 0.35
        ln.new(rl.outputs["Image"], gl.inputs["Image"])
        el = nt.new("CompositorNodeEllipseMask")
        el.inputs["Size"].default_value = (1.0, 0.92)
        el.inputs["Value"].default_value = 1.0
        bl = nt.new("CompositorNodeBlur")
        bl.inputs["Size"].default_value = (220, 220)
        ln.new(el.outputs[0], bl.inputs["Image"])
        mr = nt.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 1.0 - vineta
        mr.inputs["To Max"].default_value = 1.0
        ln.new(bl.outputs[0], mr.inputs["Value"])
        mx = nt.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        ln.new(gl.outputs[0], mx.inputs[6])
        ln.new(mr.outputs[0], mx.inputs[7])
        ln.new(mx.outputs[2], out.inputs[0])
        sc.compositing_node_group = ng
        sc.render.use_compositing = True
        try:
            sc.render.compositor_device = "CPU"
        except (AttributeError, TypeError):
            pass
        return True
    except Exception as ex:      # noqa: BLE001
        print("compositor sin viñeta:", ex)
        try:
            sc.compositing_node_group = None
        except Exception:        # noqa: BLE001
            pass
        return False



# ------------------------------------------------------------------ encuadre automático
ENCUADRE = os.environ.get("B3D_ENCUADRE", "1") != "0"


def _sujetos():
    """Puntos que deben verse: pies y coronilla de cada personaje y la caja de los balones / objetos marcados
    con ["encuadre"] = True."""
    pts = []
    for n in _personajes():
        r, cu = bpy.data.objects.get(n), bpy.data.objects.get(n + "_cuello")
        if r is None or cu is None:
            continue
        k = r.matrix_world.to_scale().z
        pie, cab = r.matrix_world.translation, cu.matrix_world.translation
        r0 = 0.38 * k                                   # ancho de hombros / brazos alrededor del eje
        pts.append([q + Vector((dx, dy, 0)) for q in (pie, cab + Vector((0, 0, 0.62 * k)))
                    for dx, dy in ((r0, 0), (-r0, 0), (0, r0), (0, -r0))])
    for o in bpy.data.objects:
        if o.type != "MESH" or not (o.get("encuadre") or "balon" in o.name.lower() or o.name == "gigante"):
            continue
        pts.append([o.matrix_world @ Vector(c) for c in o.bound_box])
    for o in bpy.data.objects:                          # rótulos 3D: siempre dentro del plano mientras se ven
        if o.type != "FONT" or o.get("encuadre") is False:
            continue
        if o.matrix_world.to_scale().x < 0.3:            # aún no ha aparecido (entra con escala 0 -> 1)
            continue
        pts.append([o.matrix_world @ Vector(c) for c in o.bound_box])
    return pts


def _plano_activo(sc, f):
    cam = sc.camera
    for m in sorted(sc.timeline_markers, key=lambda m: m.frame):
        if m.frame <= f and m.camera is not None:
            cam = m.camera
    return cam


def _gauss(xs, sigma):
    if sigma <= 0 or len(xs) < 3:
        return list(xs)
    r = int(3 * sigma)
    w = [math.exp(-0.5 * (i / sigma) ** 2) for i in range(-r, r + 1)]
    out = []
    for i in range(len(xs)):
        a = b = 0.0
        for j, wj in zip(range(i - r, i + r + 1), w):
            if 0 <= j < len(xs):
                a += xs[j] * wj
                b += wj
        out.append(a / b)
    return out


def encuadre(sc, fps, n, alto=0.5, margen=0.08, zmax=2.2, zmin_util=1.08, suave=0.6):
    """Acerca cada plano a la acción como haría un operador: por fotograma calcula la caja que ocupan los
    personajes (y el balón) en pantalla y recorta con zoom + desplazamiento de óptica para que ocupen
    ~`alto` de la altura, sin sacar a nadie del cuadro. Suaviza dentro de cada plano (sin retraso) y nunca
    abre más que la cámara original. B3D_ENCUADRE=0 lo desactiva."""
    from bpy_extras.object_utils import world_to_camera_view
    rw, rh = sc.render.resolution_x, sc.render.resolution_y
    fx, fy = rw / max(rw, rh), rh / max(rw, rh)
    datos = []                                    # (f, cam, lens0, z, cx, cy)
    for f in range(1, n + 1):
        sc.frame_set(f)
        cam = _plano_activo(sc, f)
        if cam is None or cam.type != "CAMERA":
            datos.append((f, None, 0, 1, 0.5, 0.5))
            continue
        lens0 = cam.data.lens
        xs, ys = [], []
        for grupo in _sujetos():
            pp = [world_to_camera_view(sc, cam, q) for q in grupo]
            if not any(p.z > 0 and -0.05 < p.x < 1.05 and -0.05 < p.y < 1.05 for p in pp):
                continue                          # ese sujeto no sale en este plano
            for p in pp:
                if p.z > 0:
                    xs.append(min(1, max(0, p.x)))
                    ys.append(min(1, max(0, p.y)))
        if not xs:
            datos.append((f, cam, lens0, 1, 0.5, 0.5))
            continue
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        z = min(zmax, alto / max(1e-3, y1 - y0), (1 - 2 * margen) / max(1e-3, x1 - x0))
        datos.append((f, cam, lens0, max(1.0, z), (x0 + x1) / 2, (y0 + y1) / 2))
    tramos, ini = [], 0                           # tramos: fotogramas seguidos con la misma cámara
    for i in range(1, len(datos) + 1):
        if i == len(datos) or datos[i][1] is not datos[ini][1]:
            tramos.append((ini, i))
            ini = i
    tocadas = set()
    for a, b in tramos:
        cam = datos[a][1]
        if cam is None:
            continue
        sig = suave * fps
        zs = _gauss([d[3] for d in datos[a:b]], sig)
        if max(zs) < zmin_util:
            continue
        zs = [min(z, min(zs) * 1.35) for z in zs]          # el zoom respira poco dentro de un plano
        cxs = _gauss([d[4] for d in datos[a:b]], sig)
        cys = _gauss([d[5] for d in datos[a:b]], sig)
        for (f, _, lens0, _, _, _), z, cx, cy in zip(datos[a:b], zs, cxs, cys):
            h = 0.5 / z                                    # medio lado del recorte en coords. originales
            cx = min(1 - h, max(h, cx))
            cy = min(1 - h, max(h, cy))
            cam.data.lens = lens0 * z
            cam.data.shift_x = (cx - 0.5) * z * fx
            cam.data.shift_y = (cy - 0.5) * z * fy
            for prop in ("lens", "shift_x", "shift_y"):
                cam.data.keyframe_insert(prop, frame=f)
        tocadas.add(cam)
    for cam in tocadas:
        for fc in all_fcurves(cam.data):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    sc.frame_set(1)
    return sorted(c.name for c in tocadas)


def hierba_auto(n, lado=11.0):
    """Zona de hierba real centrada donde se mueven los personajes durante el clip."""
    if bpy.data.materials.get("cesped") is None:
        return None
    sc = bpy.context.scene
    ps = []
    for f in range(1, n + 1, max(1, n // 12)):
        sc.frame_set(f)
        for nm in _personajes():
            r = bpy.data.objects.get(nm)
            if r is not None:
                ps.append(r.matrix_world.translation.copy())
    sc.frame_set(1)
    if not ps:
        return None
    xs, ys = [p.x for p in ps], [p.y for p in ps]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    tx, ty = min(20.0, max(lado, max(xs) - min(xs) + 6)), min(20.0, max(lado, max(ys) - min(ys) + 6))
    return hierba((cx, cy), (tx, ty))



# ------------------------------------------------------------------ colisiones
def _solidos():
    """Esferas rígidas que nadie puede atravesar: balones y objetos marcados con ["solido"] = True."""
    return [o for o in bpy.data.objects if o.type == "MESH" and (o.get("solido") or o.name == "gigante"
                                                                 or o.name.lower().startswith("balon"))]


def colisiones(sc, n, holgura=0.01, sigma=1.5):
    """Ningún personaje atraviesa un balón u objeto sólido: en cada fotograma mide cuánto se mete el cuerpo
    (vértices de todas sus mallas) en la esfera y empuja al personaje hacia fuera lo justo para que quede
    tocando la superficie. El empuje se suaviza (envolvente + gauss) para que no dé tirones.
    Devuelve {personaje: penetración máxima corregida (m)}."""
    sol = _solidos()
    if not sol:
        return {}
    pers = []
    for nm in _personajes():
        root = bpy.data.objects.get(nm)
        if root is None:
            continue
        mallas = [o for o in bpy.data.objects if o.type == "MESH" and _raiz_de(o) is root]
        vs = {o: [Vector(v.co) for v in list(o.data.vertices)[:: max(1, len(o.data.vertices) // 40)]] for o in mallas}
        pers.append((root, mallas, vs))
    emp = {r.name: [Vector((0, 0, 0)) for _ in range(n + 1)] for r, _, _ in pers}
    base = {r.name: [None] * (n + 1) for r, _, _ in pers}
    peor = {}
    for f in range(1, n + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        esferas = []
        for s in sol:
            se = s.evaluated_get(dg)
            c = se.matrix_world @ (sum((Vector(b) for b in se.bound_box), Vector()) / 8)
            r = min(se.dimensions) / 2
            esferas.append((c, r))
        for root, mallas, vs in pers:
            base[root.name][f] = root.matrix_world.translation.copy()
            tot = Vector((0, 0, 0))
            for c, r in esferas:
                best, dirc = 0.0, None
                for o in mallas:
                    mw = o.evaluated_get(dg).matrix_world
                    for v in vs[o]:
                        p = mw @ v
                        d = (p - c).length
                        if d < r + holgura and r + holgura - d > best:
                            best, dirc = r + holgura - d, (p - c)
                if dirc is not None:
                    u = dirc.normalized() if dirc.length > 1e-6 else Vector((0, -1, 0))
                    tot += u * best
            emp[root.name][f] = tot
            if tot.length > peor.get(root.name, 0):
                peor[root.name] = tot.length
    for root, _, _ in pers:
        e = emp[root.name]
        if max(v.length for v in e[1:]) < 0.005:
            continue
        # envolvente (cada fotograma toma el mayor empuje de sus vecinos) y suavizado por componentes
        r = int(2 * sigma) + 1
        env = []
        for f in range(1, n + 1):
            vec = max((e[g] for g in range(max(1, f - r), min(n, f + r) + 1)), key=lambda q: q.length)
            env.append(vec)
        sm = [Vector((x, y, z)) for x, y, z in zip(*[_gauss([v[i] for v in env], sigma) for i in range(3)])]
        for f, d in zip(range(1, n + 1), sm):             # clave en todos los fotogramas: el resto no cambia
            b0 = base[root.name][f]
            q = b0 + d
            q.z = max(q.z, min(b0.z, 0.0))                  # nunca lo hunde en el suelo
            root.location = q
            root.keyframe_insert("location", frame=f)
    sc.frame_set(1)
    return peor


def _raiz_de(o):
    while o.parent:
        o = o.parent
    return o


# ------------------------------------------------------------------ todo junto
def cuaterniones():
    """Un giro y su opuesto son el mismo, pero al interpolar entre los dos el objeto da un latigazo: se dejan todos del mismo lado."""
    from .core import all_fcurves
    for o in bpy.data.objects:
        cs = sorted((c for c in all_fcurves(o) if c.data_path == "rotation_quaternion"), key=lambda c: c.array_index)
        if len(cs) != 4 or len({len(c.keyframe_points) for c in cs}) != 1:
            continue
        antes = None
        for i in range(len(cs[0].keyframe_points)):
            q = [c.keyframe_points[i].co.y for c in cs]
            if antes and sum(a * b for a, b in zip(antes, q)) < 0:
                q = [-a for a in q]
                for c, a in zip(cs, q):
                    c.keyframe_points[i].co.y = a
            antes = q
        for c in cs:
            c.update()


def finalizar(sc, fps, n, rw, rh, muestras_antiguas=14, pro=None, hierba_en=None, contacto=None,
              encuadre_auto=True):
    """Sustituye el bloque «interpolación + setup_render» de los main() de cada escena.
    contacto: función opcional que ajusta apoyos con el suelo; se llama con la animación ya definitiva
    (después del follow-through), para que lo que se mide sea lo que se renderiza."""
    from . import decorado, detalle, direccion, estilo, fondos, fx, vida
    from .core import setup_render
    pro = PRO if pro is None else pro
    vivo = pro and vida.activa()                # B3D_VIDA=0: movimiento y 24 fps de antes
    if vivo:
        decorado.montar(sc, n)                  # interiores y exteriores que no son estadio: objetos, haces de luz, paredes
    cuaterniones()
    estilo.si_toca(sc, look=False)              # vinilo por defecto: proporciones antes de colisiones y encuadre
    interpolar(sc)
    if pro and not vivo:                        # con vida, el retraso de brazos y cabeza lo ponen los muelles
        overlap()
        interpolar(sc)
    if contacto is not None:
        contacto()
        interpolar(sc)
    if pro:
        for it in range(3):                     # cada pasada corrige lo que la anterior dejó (suavizado, giros)
            pen = colisiones(sc, n)
            print(f"colisiones pasada {it + 1} (m):", {k: round(v, 3) for k, v in pen.items()}, flush=True)
            if max(pen.values(), default=0) < 0.012:
                break
    if vivo:
        fps, n = vida.a_fps(sc, fps, n)         # de aquí en adelante, todo a 30 fps
        movido = vida.animar(sc, fps, n)
        dirige = direccion.activa()
        plan = direccion.aplicar(sc, fps, n, movido) if dirige else None       # cortes, primeros planos, cámara en mano y foco
        movido["camara"] = plan["C"] if plan else None
        fx.auto(sc, fps, n, movido)
        if plan:
            fx.despeja(plan)
    if pro:
        if not vivo:
            micro()
        if not (vivo and dirige):
            camaras(sc, fps, n)
        luces()
        materiales()
        if hierba_en is not None:
            hierba(*hierba_en)
        elif not os.environ.get("B3D_SIN_HIERBA"):
            hierba_auto(n)
    setup_render(sc, rw, rh, fps, n, muestras_antiguas)
    if pro:
        if ENCUADRE and encuadre_auto:          # después de fijar la resolución: el recorte depende del formato
            print("encuadre:", encuadre(sc, fps, n), flush=True)
        render(sc)
    estilo.si_toca(sc, formas=False)            # luz, materiales y color al final, con la cámara ya puesta
    if vivo:
        fondos.final(sc, fps, n)                # cielo, césped y luz del ambiente de la escena
        decorado.luz(sc)                        # y la de los demás sitios
        detalle.materiales()                    # ojos, colorete y pliegues
    vida.apunta_fps(sc, fps)                    # deja fps.txt junto a los fotogramas: rótulos y montaje lo leen
    if os.environ.get("B3D_GUARDA"):            # B3D_GUARDA=x.blend: guarda la escena montada, para probar luz y fondos
        bpy.ops.wm.save_as_mainfile(filepath=os.environ["B3D_GUARDA"], check_existing=False)
    trozo = os.environ.get("B3D_TROZO")         # B3D_TROZO=41-80: solo esos fotogramas (render repartido en la nube)
    if trozo:
        a, b = (int(x) for x in trozo.split("-"))
        sc.frame_start, sc.frame_end = max(1, a), min(n, b)
