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
                    if any(kp.co.x < c and c <= nf <= c + 1 for c in cuts):
                        kp.interpolation = "CONSTANT"
            fc.update()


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
    c.samples = muestras
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.adaptive_min_samples = 8
    c.use_denoising = True
    try:
        c.denoiser = "OPENIMAGEDENOISE"
        c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        c.denoising_prefilter = "ACCURATE"
        c.denoising_quality = "HIGH"
    except (TypeError, AttributeError):
        pass
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 6, 3, 3
    c.sample_clamp_indirect = 6.0
    c.blur_glossy = 1.0
    if hasattr(c, "use_light_tree"):
        c.use_light_tree = True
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
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    _compositor(sc)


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


# ------------------------------------------------------------------ todo junto
def finalizar(sc, fps, n, rw, rh, muestras_antiguas=14, pro=None, hierba_en=None, contacto=None):
    """Sustituye el bloque «interpolación + setup_render» de los main() de cada escena.
    contacto: función opcional que ajusta apoyos con el suelo; se llama con la animación ya definitiva
    (después del follow-through), para que lo que se mide sea lo que se renderiza."""
    from .core import setup_render
    pro = PRO if pro is None else pro
    interpolar(sc)
    if pro:
        overlap()
        interpolar(sc)
    if contacto is not None:
        contacto()
        interpolar(sc)
    if pro:
        micro()
        camaras(sc, fps, n)
        luces()
        materiales()
        if hierba_en is not None:
            hierba(*hierba_en)
    setup_render(sc, rw, rh, fps, n, muestras_antiguas)
    if pro:
        render(sc)
