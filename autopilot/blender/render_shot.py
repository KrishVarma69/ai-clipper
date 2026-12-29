"""Swap the manifest-approved parameters into a template and render PNG frames.
blender --background template.blend --python render_shot.py -- job.json
"""
import json
import math
import sys

import bpy

with open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8") as fh:
    job = json.load(fh)
scene = bpy.context.scene
names = job["objects"]
frames = job["frames"]


def srgb_to_linear(hex_color):
    out = []
    for i in (1, 3, 5):
        c = int(hex_color[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out


accent = srgb_to_linear(job["accent_color"])
light = bpy.data.objects.get(names["accent_light"])
if light:
    light.data.color = accent

title = bpy.data.objects.get(names["text"])
if title:
    title.data.body = job["text"]
    bpy.context.view_layer.update()
    width = title.dimensions.x
    if width > 2.9:  # keep long titles inside the 9:16 frame
        title.scale = (2.9 / width,) * 3

prop = bpy.data.objects.get(names["prop"])
if prop:
    bsdf = prop.data.materials[0].node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*accent, 1)
    emission = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
    emission.default_value = (*accent, 1)

hero = bpy.data.objects.get(names["image_plane"])
if hero and job["texture_path"]:
    image = bpy.data.images.load(job["texture_path"])
    nodes = hero.data.materials[0].node_tree
    tex = nodes.nodes.new("ShaderNodeTexImage")
    tex.image = image
    nodes.links.new(tex.outputs["Color"], nodes.nodes["Principled BSDF"].inputs["Base Color"])
    w, h = image.size
    hero.scale = (min(1, w / h), min(1, h / w), 1)


def key(obj, path, frame, value):
    setattr(obj, path, value)
    obj.keyframe_insert(path, frame=frame)


camera = bpy.data.objects[names["camera"]]
move = job["camera_move"]
y, z = camera.location.y, camera.location.z
paths = {
    "push_in": ((0, y - 0.6, z), (0, y + 1.6, z)),
    "pull_out": ((0, y + 1.6, z), (0, y - 0.6, z)),
    "orbit": ((-1.8, y + 0.3, z), (1.8, y + 0.3, z)),
    "rise": ((0, y + 0.4, z - 1.2), (0, y + 0.4, z + 0.8)),
}
target = bpy.data.objects.new("LookAt", None)
scene.collection.objects.link(target)
target.location = (0, 0, 0.2)
track = camera.constraints.new("TRACK_TO")
track.target, track.track_axis, track.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
for frame, position in zip((1, frames), paths[move]):
    key(camera, "location", frame, position)

# Nothing sits still: the prop spins and the hero card sways.
if prop:
    key(prop, "rotation_euler", 1, (0.5, 0.4, 0.0))
    key(prop, "rotation_euler", frames, (1.1, 0.9, math.pi))
if hero:
    key(hero, "rotation_euler", 1, (math.radians(90), 0, -0.14))
    key(hero, "rotation_euler", frames, (math.radians(90), 0, 0.14))

engines = {item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 16
scene.render.resolution_x, scene.render.resolution_y = job["width"], job["height"]
scene.render.resolution_percentage = 100
scene.render.fps = job["fps"]
scene.frame_start, scene.frame_end = 1, frames
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = job["out_dir"] + "/f"
bpy.ops.render.render(animation=True)
