"""
Zack D. Films Style — Master 9:16 Blender 5.3.1 Template Builder
================================================================
Built specifically for Blender 5.3.1 (using the Blender 5.x Compositor Node
Group API, UI-labeled menu sockets, media_type output gating, and node-native
materials/worlds).

Run inside Blender 5.3.1 (Scripting tab -> Open -> Run Script)
or headless via CLI:
    blender --background --python build_zdf_master_template.py -- --output Master_Template_v1.blend

What it builds automatically:
  1. 1080x1920 (9:16) vertical scene @ 30 fps with Motion Blur & AgX Medium High Contrast
  2. Optimized Cycles GPU + OpenImageDenoise + clamped bounces + 16-bit OpenEXR + Cryptomatte/Emit passes
  3. 7 locked Outliner collections (Cameras, 3 swappable Light presets, Characters, Env, Props, Cutters, Sims)
  4. Camera Rig (50mm Master + 85mm Macro) with Damped Track target, DoF, and 9:16 safe-zone overlays
  5. 3 swappable Lighting & World presets (Clean Daylight, Blue Void + Shadow Catcher, Macro Internal)
  6. 6 reusable signature shaders marked as Asset Browser assets (SSS Skin, Wet Tissue, Red/Cyan Fresnel Glow, X-Ray Cutaway, Solid Cut Cap)
  7. Blender 5.3.1 Compositor Node Group (Fog Glow bloom + subtle lens dispersion -> Group Output + Viewer)
"""

import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

__version__ = "0.1.0"

# Optional: Set a file path to auto-save the generated .blend file
# (e.g. r"C:/ZDF_Studio/00_MASTER_TEMPLATE/ZDF_Master_Template_v1.blend").
# Leave as None to build directly inside your currently open Blender session.
AUTO_SAVE_PATH = None

IS_BLENDER_5 = bpy.app.version >= (5, 0, 0)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def set_input(node, name, value):
    """Safely assign a shader/compositor node input socket by name."""
    sock = node.inputs.get(name)
    if sock is not None:
        try:
            sock.default_value = value
        except Exception:
            pass


def ensure_node_tree(datablock):
    """Materials & Worlds are node-native in Blender 5.x (use_nodes deprecated)."""
    if not IS_BLENDER_5 and hasattr(datablock, "use_nodes"):
        datablock.use_nodes = True
    return datablock.node_tree


def clear_scene():
    """Start from a clean scene without touching user preferences."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name, parent=None, color_tag="NONE"):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        if parent is None:
            bpy.context.scene.collection.children.link(col)
        else:
            parent.children.link(col)
    if hasattr(col, "color_tag"):
        col.color_tag = color_tag
    return col


def link_to_collection(obj, col):
    for existing in list(obj.users_collection):
        existing.objects.unlink(obj)
    col.objects.link(obj)


def mark_as_asset(datablock, description=""):
    datablock.use_fake_user = True
    try:
        datablock.asset_mark()
        if datablock.asset_data and description:
            datablock.asset_data.description = description
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 1. Scene, Color Management & Cycles Speed Settings
# ---------------------------------------------------------------------------

def configure_scene_and_render():
    scene = bpy.context.scene
    scene.name = "ZDF_Master_9x16"

    # Format: 9:16 vertical @ 30 fps (35s default timeline)
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = 1.0
    scene.render.pixel_aspect_y = 1.0
    scene.render.fps = 30
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = 1050  # 35 seconds @ 30 fps

    # Motion Blur
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.50
    if hasattr(scene.render, "motion_blur_position"):
        scene.render.motion_blur_position = "CENTER"

    # Color Management: AgX Medium High Contrast
    scene.display_settings.display_device = "sRGB"
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    # Render Engine: Cycles GPU (fast turnaround settings)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.samples = 96
    scene.cycles.preview_samples = 32

    # OpenImageDenoise (Albedo + Normal)
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    if hasattr(scene.cycles, "denoising_prefilter"):
        scene.cycles.denoising_prefilter = "ACCURATE"

    # Clamped Light Paths (kills fireflies & speeds up renders 2-3x)
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.volume_bounces = 1
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.sample_clamp_direct = 10.0
    scene.cycles.sample_clamp_indirect = 3.0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False

    # Output Format: 16-bit Half-Float OpenEXR (DWAA)
    # In Blender 5.0+, media_type gates file_format and must be set first.
    img_settings = scene.render.image_settings
    if hasattr(img_settings, "media_type"):
        img_settings.media_type = "IMAGE"
    img_settings.file_format = "OPEN_EXR"
    img_settings.color_mode = "RGBA"
    img_settings.color_depth = "16"
    img_settings.exr_codec = "DWAA"
    scene.render.filepath = "//../04_RENDERS_EXR/SH01_"

    # View Layer AOV / Compositing Passes
    view_layer = scene.view_layers[0]
    for pass_attr in (
        "use_pass_cryptomatte_object",
        "use_pass_cryptomatte_material",
        "use_pass_emit",
        "use_pass_ambient_occlusion",
        "use_pass_z",
    ):
        if hasattr(view_layer, pass_attr):
            setattr(view_layer, pass_attr, True)


# ---------------------------------------------------------------------------
# 2. Outliner Collection Hierarchy
# ---------------------------------------------------------------------------

def build_collections():
    cols = {
        "cameras": get_or_create_collection("00_CAMERAS", color_tag="COLOR_05"),
        "lights_root": get_or_create_collection("01_LIGHTS_AND_WORLD", color_tag="COLOR_03"),
        "characters": get_or_create_collection("02_CHARACTERS", color_tag="COLOR_04"),
        "environment": get_or_create_collection("03_ENVIRONMENT", color_tag="COLOR_02"),
        "hero_props": get_or_create_collection("04_HERO_PROPS_AND_ANATOMY", color_tag="COLOR_01"),
        "cutters": get_or_create_collection("05_BOOLEAN_CUTTERS", color_tag="COLOR_06"),
        "vfx": get_or_create_collection("06_VFX_SIMS", color_tag="COLOR_07"),
    }

    cols["light_daylight"] = get_or_create_collection(
        "LIGHT_Clean_Daylight", parent=cols["lights_root"], color_tag="COLOR_03"
    )
    cols["light_void"] = get_or_create_collection(
        "LIGHT_Blue_Void", parent=cols["lights_root"], color_tag="COLOR_05"
    )
    cols["light_macro"] = get_or_create_collection(
        "LIGHT_Macro_Internal", parent=cols["lights_root"], color_tag="COLOR_01"
    )
    return cols


# ---------------------------------------------------------------------------
# 3. Camera Rig & Safe Guides
# ---------------------------------------------------------------------------

def build_cameras(cam_col):
    # Focus / Look-At Target Empty
    target = bpy.data.objects.new("CAM_Target_Empty", None)
    target.empty_display_type = "SPHERE"
    target.empty_display_size = 0.12
    target.location = (0.0, 0.0, 1.35)
    link_to_collection(target, cam_col)

    # Rig Parent Empty (animate push-ins/orbits/shakes here)
    rig = bpy.data.objects.new("CAM_Rig_Empty", None)
    rig.empty_display_type = "PLAIN_AXES"
    rig.empty_display_size = 0.25
    rig.location = (0.0, -2.4, 1.40)
    link_to_collection(rig, cam_col)

    def create_camera(name, lens_mm, fstop, location, make_active=False):
        cam_data = bpy.data.cameras.new(name)
        cam_data.lens = lens_mm
        cam_data.clip_start = 0.01
        cam_data.clip_end = 500.0
        cam_data.show_passepartout = True
        cam_data.passepartout_alpha = 0.85
        cam_data.show_safe_areas = True
        cam_data.show_composition_thirds = True
        cam_data.dof.use_dof = True
        cam_data.dof.focus_object = target
        cam_data.dof.aperture_fstop = fstop

        cam_obj = bpy.data.objects.new(name, cam_data)
        cam_obj.location = location
        link_to_collection(cam_obj, cam_col)

        # Damped track to target so framing stays locked during orbits/push-ins
        track = cam_obj.constraints.new(type="DAMPED_TRACK")
        track.target = target
        track.track_axis = "TRACK_NEGATIVE_Z"

        if make_active:
            cam_obj.parent = rig
            cam_obj.matrix_parent_inverse = rig.matrix_world.inverted()
            bpy.context.scene.camera = cam_obj
        return cam_obj

    master_cam = create_camera("CAM_Master_50mm", 50.0, 2.8, (0.0, -2.4, 1.40), make_active=True)
    macro_cam = create_camera("CAM_Macro_85mm", 85.0, 2.0, (0.0, -0.65, 1.35), make_active=False)
    return master_cam, macro_cam, target


# ---------------------------------------------------------------------------
# 4. Three Swappable Lighting & World Presets
# ---------------------------------------------------------------------------

def add_area_light(name, col, location, target_pos, energy, size, color, spread_deg=70.0):
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.shape = "RECTANGLE"
    ldata.size = size[0]
    ldata.size_y = size[1]
    ldata.color = color
    if hasattr(ldata, "spread"):
        ldata.spread = math.radians(spread_deg)

    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = location
    direction = Vector(target_pos) - Vector(location)
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_to_collection(lobj, col)
    return lobj


def build_worlds():
    # World 1: Clean Studio / Daylight (Active Default)
    w_studio = bpy.data.worlds.new("WORLD_Clean_Studio")
    nt = ensure_node_tree(w_studio)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    set_input(bg, "Color", (0.72, 0.78, 0.86, 1.0))
    set_input(bg, "Strength", 0.65)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    w_studio.use_fake_user = True

    # World 2: Iconic Blue-Sky Explainer Void (#87C4FF -> #DFF1FF)
    w_void = bpy.data.worlds.new("WORLD_Blue_Void")
    nt = ensure_node_tree(w_void)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep_xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.76, 0.89, 1.0, 1.0)   # Soft horizon
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (0.24, 0.55, 0.96, 1.0)  # Clean zenith blue
    set_input(bg, "Strength", 0.9)
    nt.links.new(tex_coord.outputs["Generated"], sep_xyz.inputs["Vector"])
    nt.links.new(sep_xyz.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    w_void.use_fake_user = True

    # World 3: Macro Internal / Inside Body
    w_macro = bpy.data.worlds.new("WORLD_Macro_Internal")
    nt = ensure_node_tree(w_macro)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    set_input(bg, "Color", (0.04, 0.012, 0.015, 1.0))
    set_input(bg, "Strength", 0.35)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    w_macro.use_fake_user = True

    bpy.context.scene.world = w_studio


def build_lighting_presets(cols):
    focus = (0.0, 0.0, 1.35)

    # Preset A: Clean Daylight / Studio (Active by default)
    add_area_light("KEY_Daylight_5400K", cols["light_daylight"], (2.2, -2.0, 2.8), focus, 260.0, (1.4, 1.4), (1.0, 0.96, 0.90), 60.0)
    add_area_light("FILL_Daylight_Soft", cols["light_daylight"], (-2.5, -1.8, 1.6), focus, 75.0, (2.2, 1.6), (0.88, 0.94, 1.0), 110.0)
    add_area_light("RIM_Daylight_7000K", cols["light_daylight"], (-1.4, 2.2, 2.6), focus, 190.0, (1.0, 1.8), (0.78, 0.89, 1.0), 50.0)

    # Preset B: Blue Void + Shadow Catcher Floor (Hidden by default)
    add_area_light("KEY_Void_TopSoft", cols["light_void"], (1.5, -1.5, 3.5), (0, 0, 0.5), 320.0, (2.4, 2.4), (1.0, 0.98, 0.95), 75.0)
    add_area_light("RIM_Void_Edge", cols["light_void"], (-1.8, 1.8, 2.0), (0, 0, 0.5), 140.0, (1.2, 1.2), (0.85, 0.93, 1.0), 65.0)

    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0.0, 0.0, 0.0))
    catcher = bpy.context.view_layer.objects.active
    catcher.name = "ShadowCatcher_Floor"
    catcher.is_shadow_catcher = True
    link_to_collection(catcher, cols["light_void"])

    # Preset C: Macro Internal / Endoscope Ring Light (Hidden by default)
    add_area_light("KEY_Macro_Endoscope", cols["light_macro"], (0.25, -0.55, 1.45), focus, 18.0, (0.35, 0.35), (1.0, 0.94, 0.88), 55.0)
    add_area_light("RIM_Macro_Subsurface", cols["light_macro"], (-0.45, 0.55, 1.55), focus, 35.0, (0.4, 0.4), (1.0, 0.72, 0.68), 65.0)

    # Disable Preset B & C by default so only Clean Daylight renders initially
    for preset_key in ("light_void", "light_macro"):
        cols[preset_key].hide_viewport = True
        cols[preset_key].hide_render = True


# ---------------------------------------------------------------------------
# 5. Signature Shaders (Saved as Reusable Asset Browser Materials)
# ---------------------------------------------------------------------------

def build_signature_shaders():
    # 1. MAT_ZDF_Skin_SSS (Tactile semi-realistic skin)
    mat_skin = bpy.data.materials.new("MAT_ZDF_Skin_SSS")
    nt = ensure_node_tree(mat_skin)
    bsdf = nt.nodes.get("Principled BSDF")
    set_input(bsdf, "Base Color", (0.76, 0.49, 0.37, 1.0))
    set_input(bsdf, "Subsurface Weight", 0.22)
    set_input(bsdf, "Subsurface Scale", 0.012)
    set_input(bsdf, "Subsurface Radius", (1.0, 0.25, 0.12))
    set_input(bsdf, "Roughness", 0.42)
    set_input(bsdf, "Coat Weight", 0.06)
    set_input(bsdf, "Coat Roughness", 0.25)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    set_input(noise, "Scale", 320.0)
    set_input(noise, "Detail", 6.0)
    bump = nt.nodes.new("ShaderNodeBump")
    set_input(bump, "Strength", 0.06)
    set_input(bump, "Distance", 0.002)
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mark_as_asset(mat_skin, "Tactile Zack D. Films skin shader with Random Walk SSS and micro-pores.")

    # 2. MAT_ZDF_Wet_Tissue (Glossy internal anatomy / organs)
    mat_wet = bpy.data.materials.new("MAT_ZDF_Wet_Tissue")
    nt = ensure_node_tree(mat_wet)
    bsdf = nt.nodes.get("Principled BSDF")
    set_input(bsdf, "Base Color", (0.48, 0.07, 0.06, 1.0))
    set_input(bsdf, "Subsurface Weight", 0.45)
    set_input(bsdf, "Subsurface Scale", 0.015)
    set_input(bsdf, "Subsurface Radius", (1.0, 0.15, 0.08))
    set_input(bsdf, "Roughness", 0.15)
    set_input(bsdf, "Coat Weight", 0.92)
    set_input(bsdf, "Coat Roughness", 0.04)

    voronoi = nt.nodes.new("ShaderNodeTexVoronoi")
    set_input(voronoi, "Scale", 45.0)
    bump_w = nt.nodes.new("ShaderNodeBump")
    set_input(bump_w, "Strength", 0.12)
    set_input(bump_w, "Distance", 0.004)
    nt.links.new(voronoi.outputs["Distance"], bump_w.inputs["Height"])
    nt.links.new(bump_w.outputs["Normal"], bsdf.inputs["Normal"])
    mark_as_asset(mat_wet, "Wet glossy organ/tissue shader for macro anatomy dives.")

    # 3 & 4. MAT_ZDF_Fresnel_Glow_Red & Cyan (Signature Highlight Callout)
    def make_fresnel_glow(name, base_rgba, glow_rgba, desc, strength=6.0):
        mat = bpy.data.materials.new(name)
        nt = ensure_node_tree(mat)
        nt.nodes.clear()

        out = nt.nodes.new("ShaderNodeOutputMaterial")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.label = "GLOW_AMOUNT (Animate 0 to 1)"
        mix.inputs["Fac"].default_value = 0.85

        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        set_input(bsdf, "Base Color", base_rgba)
        set_input(bsdf, "Roughness", 0.35)

        lw = nt.nodes.new("ShaderNodeLayerWeight")
        set_input(lw, "Blend", 0.35)
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        ramp.color_ramp.elements[1].position = 0.85
        ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

        mult = nt.nodes.new("ShaderNodeMath")
        mult.operation = "MULTIPLY"
        mult.inputs[1].default_value = strength

        emit = nt.nodes.new("ShaderNodeEmission")
        set_input(emit, "Color", glow_rgba)

        add_sh = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mult.inputs[0])
        nt.links.new(mult.outputs["Value"], emit.inputs["Strength"])

        nt.links.new(bsdf.outputs["BSDF"], add_sh.inputs[0])
        nt.links.new(emit.outputs["Emission"], add_sh.inputs[1])

        nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
        nt.links.new(add_sh.outputs["Shader"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        mark_as_asset(mat, desc)
        return mat

    make_fresnel_glow(
        "MAT_ZDF_Fresnel_Glow_Red",
        (0.55, 0.08, 0.08, 1.0),
        (1.0, 0.12, 0.12, 1.0),
        "Danger/pain/pressure Fresnel highlight glow shader.",
    )
    make_fresnel_glow(
        "MAT_ZDF_Fresnel_Glow_Cyan",
        (0.08, 0.35, 0.45, 1.0),
        (0.0, 0.85, 1.0, 1.0),
        "Mechanism/reveal Fresnel highlight glow shader.",
    )

    # 5. MAT_ZDF_XRay_Cutaway (See-through shell with faint edge rim)
    mat_xray = bpy.data.materials.new("MAT_ZDF_XRay_Cutaway")
    nt = ensure_node_tree(mat_xray)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    set_input(emit, "Color", (0.75, 0.90, 1.0, 1.0))
    set_input(emit, "Strength", 1.2)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    set_input(lw, "Blend", 0.25)
    nt.links.new(lw.outputs["Fresnel"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mark_as_asset(mat_xray, "Ghostly X-ray shell shader for internal anatomical/mechanical reveals.")

    # 6. MAT_ZDF_CutCap_Solid (Solid cross-section slice cap)
    mat_cap = bpy.data.materials.new("MAT_ZDF_CutCap_Solid")
    nt = ensure_node_tree(mat_cap)
    bsdf = nt.nodes.get("Principled BSDF")
    set_input(bsdf, "Base Color", (0.68, 0.18, 0.18, 1.0))
    set_input(bsdf, "Roughness", 0.35)
    set_input(bsdf, "Subsurface Weight", 0.15)
    mark_as_asset(mat_cap, "Solid cutaway cap material for Boolean cross-sections.")


# ---------------------------------------------------------------------------
# 6. Boolean Cutaway Helper Box
# ---------------------------------------------------------------------------

def build_boolean_cutter(cutter_col):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.5, 0.0, 1.35))
    cutter = bpy.context.view_layer.objects.active
    cutter.name = "CUTTER_CrossSection_Box"
    cutter.display_type = "WIRE"
    cutter.hide_render = True
    cutter.visible_camera = False
    cutter.visible_diffuse = False
    cutter.visible_glossy = False
    cutter.visible_shadow = False
    link_to_collection(cutter, cutter_col)


# ---------------------------------------------------------------------------
# 7. Blender 5.3.1 Compositor Node Group (Glow Bloom + Polish)
# ---------------------------------------------------------------------------

def build_compositor():
    scene = bpy.context.scene

    if IS_BLENDER_5 and hasattr(scene, "compositing_node_group"):
        # Blender 5.0-5.3.1 native CompositorNodeTree data-block
        tree = bpy.data.node_groups.new(name="ZDF_Master_Comp", type="CompositorNodeTree")
        scene.compositing_node_group = tree
        tree.interface.new_socket(
            name="Image", in_out="OUTPUT", socket_type="NodeSocketColor"
        )
        nt = tree
        nodes, links = nt.nodes, nt.links

        rl = nodes.new("CompositorNodeRLayers")
        rl.location = (-320, 0)

        glare = nodes.new("CompositorNodeGlare")
        glare.location = (0, 0)
        # In Blender 5.x, glare options are input sockets using UI display labels
        set_input(glare, "Type", "Fog Glow")
        set_input(glare, "Quality", "High")
        set_input(glare, "Threshold", 1.25)
        set_input(glare, "Size", 0.7)  # Normalized 0..1 range in Blender 5.x

        lens = nodes.new("CompositorNodeLensdist")
        lens.location = (280, 0)
        set_input(lens, "Fit", True)
        set_input(lens, "Dispersion", 0.002)

        comp_out = nodes.new("NodeGroupOutput")
        comp_out.location = (560, 80)

        viewer = nodes.new("CompositorNodeViewer")
        viewer.location = (560, -120)

        links.new(rl.outputs["Image"], glare.inputs["Image"])
        links.new(glare.outputs["Image"], lens.inputs["Image"])
        links.new(lens.outputs["Image"], comp_out.inputs["Image"])
        links.new(lens.outputs["Image"], viewer.inputs["Image"])
        mark_as_asset(tree, "Reusable Zack D. Films Fog Glow + subtle chromatic polish compositor.")
    else:
        # Legacy fallback for Blender 4.x
        scene.use_nodes = True
        nt = scene.node_tree
        nt.nodes.clear()
        nodes, links = nt.nodes, nt.links

        rl = nodes.new("CompositorNodeRLayers")
        rl.location = (-320, 0)

        glare = nodes.new("CompositorNodeGlare")
        glare.location = (0, 0)
        glare.glare_type = "FOG_GLOW"
        glare.quality = "HIGH"
        glare.threshold = 1.25
        glare.size = 7
        glare.mix = 0.0

        lens = nodes.new("CompositorNodeLensdist")
        lens.location = (280, 0)
        lens.use_fit = True
        set_input(lens, "Dispersion", 0.002)

        comp = nodes.new("CompositorNodeComposite")
        comp.location = (560, 80)

        viewer = nodes.new("CompositorNodeViewer")
        viewer.location = (560, -120)

        links.new(rl.outputs["Image"], glare.inputs["Image"])
        links.new(glare.outputs["Image"], lens.inputs["Image"])
        links.new(lens.outputs["Image"], comp.inputs["Image"])
        links.new(lens.outputs["Image"], viewer.inputs["Image"])


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------

def parse_args():
    """Parse script arguments passed after Blender's ``--`` separator."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(
        description="Build a vertical 9:16 Blender explainer template."
    )
    parser.add_argument(
        "--output",
        metavar="PATH",
        help="Save the generated template to this .blend file path.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser.parse_args(argv)


def main(output_path=None):
    clear_scene()
    configure_scene_and_render()
    cols = build_collections()
    build_cameras(cols["cameras"])
    build_worlds()
    build_lighting_presets(cols)
    build_signature_shaders()
    build_boolean_cutter(cols["cutters"])
    build_compositor()

    save_path = output_path or AUTO_SAVE_PATH
    if save_path:
        save_path = os.path.abspath(os.path.expanduser(save_path))
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=save_path)
        print(f"[ZDF Template] Saved Blender {bpy.app.version_string} template to: {save_path}")
    else:
        print(f"[ZDF Template] Master 9:16 template built for Blender {bpy.app.version_string}! Save as ZDF_Master_Template_v1.blend.")


if __name__ == "__main__":
    main(parse_args().output)
