import bpy
import math
import os


blend_path = os.path.abspath("haunted_house.blend")
bpy.ops.wm.open_mainfile(filepath=blend_path)

scene = bpy.context.scene

# Replace the still camera with an animated cinematic tour.
camera = bpy.data.objects.get("Tour Camera")
if camera:
    bpy.data.objects.remove(camera, do_unlink=True)

bpy.ops.object.camera_add(location=(16, -20, 9))
camera = bpy.context.object
camera.name = "Tour Camera"
camera.data.lens = 52
camera.data.sensor_width = 36
camera.data.dof.use_dof = True
camera.data.dof.aperture_fstop = 5.6
scene.camera = camera

bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, -0.5, 3.2))
target = bpy.context.object
target.name = "Tour focus"

track = camera.constraints.new("TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

# Smooth, varied orbit: front approach, right reveal, rear sweep, and porch return.
frame_start = 1
frame_end = 96
scene.frame_start = frame_start
scene.frame_end = frame_end

for frame in range(frame_start, frame_end + 1):
    t = (frame - frame_start) / (frame_end - frame_start)
    # Ease from the front-left, around the house, and finish near the entrance.
    angle = math.radians(235) + t * math.radians(410)
    radius = 18.5 - 3.5 * math.sin(math.pi * t)
    height = 8.4 + 2.2 * math.sin(math.pi * 2 * t)
    x = math.cos(angle) * radius
    y = math.sin(angle) * radius

    camera.location = (x, y, height)
    camera.keyframe_insert(data_path="location", frame=frame)

    target.location = (
        0.0 + 0.8 * math.sin(math.pi * t),
        -0.5 + 0.5 * math.sin(math.pi * 2 * t),
        3.2 + 0.4 * math.sin(math.pi * t),
    )
    target.keyframe_insert(data_path="location", frame=frame)

    # Slight lens breathing through the tour.
    camera.data.lens = 50 + 7 * math.sin(math.pi * t)
    camera.data.keyframe_insert(data_path="lens", frame=frame)

# Flicker the porch and tower lights while the camera moves.
porch = bpy.data.objects.get("Porch ghost light")
tower = bpy.data.objects.get("Tower window light")
for frame in range(frame_start, frame_end + 1):
    t = frame - frame_start
    if porch:
        porch.data.energy = 420 + 260 * (0.5 + 0.5 * math.sin(t * 0.19)) + \
                            (55 if (t // 11) % 5 == 0 else 0)
        porch.data.keyframe_insert(data_path="energy", frame=frame)
    if tower:
        tower.data.energy = 300 + 180 * (0.5 + 0.5 * math.sin(t * 0.13))
        tower.data.keyframe_insert(data_path="energy", frame=frame)

# Render settings.
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
scene.eevee.use_gtao = True
scene.eevee.gtao_distance = 3
scene.eevee.gtao_factor = 1.5
scene.eevee.use_bloom = True
scene.eevee.bloom_intensity = 0.07
scene.eevee.bloom_radius = 3
scene.render.resolution_x = 540
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

scene.render.fps = 24
scene.render.fps_base = 1.0
scene.render.filepath = os.path.abspath("haunted_house_tour_frames/")

# Use FFmpeg via Blender's movie output for a direct single-pass MP4.
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.ffmpeg.ffmpeg_preset = "GOOD"
scene.render.ffmpeg.audio_codec = "NONE"
scene.render.filepath = os.path.abspath("haunted_house_tour.mp4")

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("haunted_house_tour.blend"))
bpy.ops.render.render(animation=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("haunted_house_tour.blend"))

print("Saved haunted_house_tour.blend and haunted_house_tour.mp4")
