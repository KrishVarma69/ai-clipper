"""Builds the minimal Eevee "prop_reveal" template. Run by blender_runner:
blender --background --factory-startup --python make_template.py -- out.blend
"""
import math
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
# Blender 5.0+ always gives materials and worlds a node tree; use_nodes is deprecated there
# (removal planned for 6.0), so only set it on older versions.
NEEDS_USE_NODES = bpy.app.version < (5, 0, 0)


def material(name, color, emission=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    if NEEDS_USE_NODES:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        socket.default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def add(obj, name, mat=None):
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    return obj


# The camera looks along +Y at an upright scene 9 units back.
bpy.ops.object.camera_add(location=(0, -9, 0.2), rotation=(math.radians(90), 0, 0))
camera = add(bpy.context.object, "Camera")
camera.data.lens = 50
scene.camera = camera

bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 4, 0), rotation=(math.radians(90), 0, 0))
add(bpy.context.object, "Backdrop", material("Backdrop", (0.09, 0.06, 0.11), roughness=0.9))

bpy.ops.mesh.primitive_plane_add(size=2.6, location=(0, 0, 0.35), rotation=(math.radians(90), 0, 0))
add(bpy.context.object, "Hero", material("HeroMat", (0.75, 0.68, 0.5)))

bpy.ops.mesh.primitive_cube_add(size=0.7, location=(0, -0.4, -1.55), rotation=(0.5, 0.4, 0.7))
prop = add(bpy.context.object, "Prop", material("PropMat", (1.0, 0.6, 0.0), emission=0.6))
bevel = prop.modifiers.new("Bevel", "BEVEL")
bevel.width, bevel.segments = 0.08, 3

bpy.ops.object.text_add(location=(0, -0.3, 2.15), rotation=(math.radians(90), 0, 0))
title = add(bpy.context.object, "Title")
title.data.body = "TITLE"
title.data.align_x, title.data.align_y = "CENTER", "CENTER"
title.data.size, title.data.extrude = 0.5, 0.05
title.data.materials.append(material("TitleMat", (1, 1, 1), emission=1.2))

for name, location, energy, color in (
    ("KeyLight", (-3, -5, 3.5), 320, (1.0, 0.95, 0.9)),
    ("FillLight", (3.5, -4, 0.5), 110, (0.55, 0.65, 1.0)),
    ("AccentLight", (0, 2.6, -1.0), 700, (1.0, 0.6, 0.0)),
):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = add(bpy.context.object, name)
    light.data.energy, light.data.color, light.data.size = energy, color, 2.5
    if name == "AccentLight":
        light.rotation_euler = (math.radians(90), 0, 0)  # washes the backdrop: a coloured halo
    else:
        light.rotation_euler = (-light.location.copy()).to_track_quat("-Z", "Y").to_euler()

world = bpy.data.worlds.new("World")
if NEEDS_USE_NODES:
    world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.008, 0.006, 0.012, 1)
scene.world = world
bpy.ops.wm.save_as_mainfile(filepath=out)
print("template written:", out)
