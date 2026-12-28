import bpy
import math
import os
import random
from mathutils import Vector


random.seed(13)
bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, color, roughness=0.7, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        for name in ("Emission", "Emission Color"):
            if name in bsdf.inputs:
                bsdf.inputs[name].default_value = (*emission, 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m


def cube(name, location, scale, material, bevel=0.0, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("Worn edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.affect = "EDGES"
    return o


def cylinder(name, location, radius, depth, material, vertices=12, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                       location=location, rotation=rotation)
    o = bpy.context.object
    o.name = name
    if material:
        o.data.materials.append(material)
    return o


def cone(name, location, radius1, radius2, depth, material, vertices=12, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius1, radius2=radius2,
                                   depth=depth, location=location, rotation=rotation)
    o = bpy.context.object
    o.name = name
    if material:
        o.data.materials.append(material)
    return o


def prism_roof(name, center, length, width, height, material, angle=0):
    x, y, z = center
    verts = [
        (-length/2, -width/2, 0), (length/2, -width/2, 0),
        (length/2, width/2, 0), (-length/2, width/2, 0),
        (-length/2, 0, height), (length/2, 0, height),
    ]
    faces = [(0, 1, 5, 4), (3, 4, 5, 2), (0, 3, 2, 1), (0, 4, 3), (1, 2, 5)]
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.location = (x, y, z)
    o.rotation_euler[2] = angle
    o.data.materials.append(material)
    bevel = o.modifiers.new("Roof edge", "BEVEL")
    bevel.width = 0.08
    bevel.segments = 1
    return o


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


wood = mat("Rotted charcoal wood", (0.075, 0.07, 0.065), roughness=0.95)
dark_wood = mat("Dark timber", (0.035, 0.031, 0.028), roughness=0.9)
wall = mat("Desaturated siding", (0.21, 0.23, 0.21), roughness=0.88)
wall_dark = mat("Shadow siding", (0.12, 0.14, 0.13), roughness=0.9)
roof = mat("Mossy slate", (0.055, 0.065, 0.065), roughness=0.88)
moss = mat("Moss", (0.08, 0.13, 0.07), roughness=1)
stone = mat("Old stone", (0.16, 0.16, 0.15), roughness=1)
metal = mat("Black iron", (0.025, 0.028, 0.028), roughness=0.5, metallic=0.7)
window_dark = mat("Black windows", (0.008, 0.012, 0.013), roughness=0.25)
window_glow = mat("Eerie window glow", (0.55, 0.24, 0.035),
                   roughness=0.2, emission=(1.0, 0.28, 0.025), emission_strength=3.5)
cyan_glow = mat("Ghostly cyan", (0.12, 0.55, 0.65),
                 roughness=0.15, emission=(0.18, 0.85, 1.0), emission_strength=5)
grass = mat("Dead grass", (0.10, 0.115, 0.075), roughness=1)
ground = mat("Wet earth", (0.055, 0.06, 0.05), roughness=0.95)
bone = mat("Weathered bone", (0.48, 0.46, 0.39), roughness=0.85)
orange = mat("Pumpkin", (0.55, 0.15, 0.025), roughness=0.75)


# Ground
cube("Ground", (0, 0, -0.12), (30, 24, 0.24), ground)

# Main house body
cube("Main house", (0, 0, 3.0), (9.0, 7.0, 6.0), wall, bevel=0.12)
# dark foundation
cube("Foundation", (0, 0, 0.35), (9.4, 7.4, 0.7), stone, bevel=0.08)

# Front gable
prism_roof("Main roof", (0, 0, 6.0), 10.2, 8.2, 3.2, roof)

# Side tower
cube("Tower", (-5.2, -0.2, 4.1), (3.4, 3.4, 8.2), wall_dark, bevel=0.12)
cone("Tower roof", (-5.2, -0.2, 9.15), 3.0, 0.0, 3.0, roof, vertices=6)
cylinder("Tower spire", (-5.2, -0.2, 11.05), 0.10, 1.2, metal, vertices=8)
cone("Tower finial", (-5.2, -0.2, 11.85), 0.34, 0.0, 0.8, metal, vertices=8)

# Rear/right wing
cube("Rear wing", (5.2, 1.0, 2.7), (4.2, 5.8, 5.4), wall_dark, bevel=0.10)
prism_roof("Rear roof", (5.2, 1.0, 5.35), 5.0, 7.0, 2.3, roof)

# Chimneys
cube("Main chimney", (2.8, -2.1, 7.4), (1.0, 1.0, 3.5), stone, bevel=0.05)
cube("Chimney crown", (2.8, -2.1, 9.2), (1.25, 1.25, 0.25), dark_wood)
cube("Tower chimney", (-6.1, 1.2, 8.0), (0.8, 0.8, 2.8), stone)

# Siding strips
for z in [1.2, 2.2, 3.2, 4.2, 5.2]:
    cube("Siding seam", (0.0, -3.52, z), (8.9, 0.025, 0.045), dark_wood)

# Front porch
cube("Porch floor", (0.0, -4.35, 0.9), (9.8, 2.5, 0.35), dark_wood, bevel=0.08)
cube("Porch roof", (0.0, -4.3, 5.15), (10.2, 3.2, 0.35), roof, bevel=0.08)
cube("Porch fascia", (0.0, -5.85, 5.12), (10.2, 0.22, 0.55), dark_wood)
for x in [-4.2, -1.55, 1.55, 4.2]:
    cube("Porch post", (x, -5.65, 2.9), (0.28, 0.28, 4.2), dark_wood, bevel=0.04)
cube("Porch stairs", (0.0, -6.15, 0.42), (3.0, 2.0, 0.25), dark_wood)
cube("Porch stair step", (0.0, -6.65, 0.18), (3.4, 0.65, 0.20), dark_wood)

# Front door
cube("Front door", (0.0, -3.56, 2.15), (1.65, 0.20, 3.7), dark_wood, bevel=0.08)
cube("Door inset", (0.0, -3.68, 2.35), (1.15, 0.08, 2.75), wood)
cylinder("Door handle", (0.55, -3.82, 2.15), 0.09, 0.10, metal, vertices=12,
         rotation=(math.pi/2, 0, 0))

# Windows helper
def window_frame(name, x, y, z, sx=1.35, sy=0.16, sz=1.8, glowing=True):
    glow = window_glow if glowing else window_dark
    cube(name + " glass", (x, y, z), (sx, sy, sz), glow, bevel=0.03)
    cube(name + " top", (x, y-0.11, z+sz/2), (sx+0.28, 0.18, 0.16), dark_wood)
    cube(name + " bottom", (x, y-0.11, z-sz/2), (sx+0.28, 0.18, 0.16), dark_wood)
    cube(name + " left", (x-sx/2, y-0.11, z), (0.16, 0.18, sz+0.28), dark_wood)
    cube(name + " right", (x+sx/2, y-0.11, z), (0.16, 0.18, sz+0.28), dark_wood)
    cube(name + " crossv", (x, y-0.13, z), (0.10, 0.16, sz), dark_wood)
    cube(name + " crossh", (x, y-0.13, z), (sx, 0.16, 0.10), dark_wood)


window_frame("Left upper window", -2.5, -3.56, 4.25, glowing=True)
window_frame("Right upper window", 2.5, -3.56, 4.25, glowing=False)
window_frame("Left lower window", -2.5, -3.56, 1.65, glowing=False)
window_frame("Right lower window", 2.5, -3.56, 1.65, glowing=True)

# Tower windows
window_frame("Tower window", -5.2, -1.95, 5.2, sx=1.1, sz=1.7, glowing=True)
window_frame("Tower attic window", -5.2, -1.95, 7.7, sx=0.8, sz=1.1, glowing=False)

# Side wing windows
window_frame("Side window 1", 5.2, -1.96, 3.0, sx=1.2, sz=1.8, glowing=False)
cube("Side wall window", (7.62, 1.0, 3.0), (0.16, 1.3, 1.8), window_dark)

# Broken boards
for i, (x, z, ang) in enumerate([(-2.1, 1.7, 0.12), (3.2, 4.3, -0.18),
                                   (-3.7, 4.2, 0.28), (5.9, 2.0, 1.2),
                                   (-5.2, 6.1, -0.08)]):
    cube("Broken board %02d" % i, (x, -3.73, z), (2.0, 0.10, 0.18),
         dark_wood, bevel=0.02, rotation=(0, ang, 0))

# Roof shingles and moss patches
for i in range(-4, 5):
    cube("Roof shingle", (i*1.0, -1.2, 7.05), (0.82, 2.2, 0.06),
         roof, bevel=0.03, rotation=(0, 0.38, 0))
    if i % 2 == 0:
        cube("Moss patch", (i*1.0, 0.2, 7.55), (0.9, 1.1, 0.04),
             moss, bevel=0.03, rotation=(0, -0.42, 0))

# Fence
for side_x in [-8.2, 8.2]:
    for y in [-7.0, -5.6, -4.2, -2.8, -1.4, 0.0, 1.4, 2.8]:
        z = 0.75 + random.uniform(-0.15, 0.15)
        cube("Fence post", (side_x, y, z), (0.16, 0.16, 1.5),
             dark_wood, bevel=0.02, rotation=(random.uniform(-0.12, 0.12), 0, random.uniform(-0.12, 0.12)))
    cube("Fence rail", (side_x, -2.3, 0.65), (0.13, 9.5, 0.13), dark_wood)

# Iron gate
for x in [-1.7, 1.7]:
    cube("Gate post", (x, -7.0, 1.25), (0.24, 0.24, 2.5), metal)
for i in range(7):
    x = -1.55 + i * 0.52
    cylinder("Gate spike", (x, -7.1, 1.0), 0.035, 1.8, metal, vertices=6)
cube("Gate rail", (0, -7.1, 1.0), (3.4, 0.08, 0.08), metal)
cube("Gate rail", (0, -7.1, 1.65), (3.4, 0.08, 0.08), metal)

# Bare trees
def bare_tree(name, x, y, scale=1.0):
    cylinder(name + " trunk", (x, y, 2.0*scale), 0.22*scale, 4.0*scale,
             dark_wood, vertices=8)
    for j in range(5):
        ang = j * math.tau / 5 + random.uniform(-0.3, 0.3)
        length = random.uniform(1.5, 2.4)*scale
        px = x + math.cos(ang)*length*0.45
        py = y + math.sin(ang)*length*0.45
        pz = (3.1 + j*0.25)*scale
        dx, dy = px-x, py-y
        branch = cylinder(name + " branch", ((x+px)/2, (y+py)/2, pz),
                          0.07*scale, length*0.9, dark_wood, vertices=7,
                          rotation=(math.pi/2-dy*0.15, dx*0.15, ang))
        for k in range(2):
            twig_ang = ang + random.uniform(-1.0, 1.0)
            twig_len = random.uniform(0.5, 1.0)*scale
            tx = px + math.cos(twig_ang)*twig_len*0.5
            ty = py + math.sin(twig_ang)*twig_len*0.5
            cylinder(name + " twig", ((px+tx)/2, (py+ty)/2, pz+0.35*scale),
                     0.035*scale, twig_len, dark_wood, vertices=6,
                     rotation=(0.2, 0.2, twig_ang))


bare_tree("Dead oak left", -8.3, 4.5, 1.15)
bare_tree("Dead oak right", 8.5, 5.2, 1.05)
bare_tree("Dead sapling", 7.1, -5.5, 0.65)

# Gravestones and crosses
for i in range(10):
    x = random.uniform(-7.5, 7.5)
    y = random.uniform(-12.5, -8.0)
    if abs(x) < 3.0:
        continue
    if i % 3:
        cube("Gravestone", (x, y, 0.75), (0.7, 0.25, 1.5),
             stone, bevel=0.15, rotation=(0, random.uniform(-0.12, 0.12), random.uniform(-0.2, 0.2)))
    else:
        cube("Cross upright", (x, y, 1.0), (0.16, 0.20, 2.0), stone, bevel=0.03)
        cube("Cross bar", (x, y, 1.25), (1.0, 0.20, 0.16), stone, bevel=0.03)

# Pumpkins
for i, (x, y) in enumerate([(-3.5, -5.8), (3.4, -5.9), (-5.8, -6.8), (5.8, -6.7)]):
    cone("Pumpkin", (x, y, 0.45), 0.55, 0.55, 0.65, orange, vertices=12)
    cube("Pumpkin stem", (x, y, 0.82), (0.12, 0.12, 0.30), dark_wood)
    for dx, dz in [(-0.18, 0.02), (0.18, 0.02), (0, 0.10)]:
        cube("Pumpkin face", (x+dx, y-0.56, 0.48+dz), (0.12, 0.03, 0.12),
             cyan_glow, bevel=0.02)

# Scattered bones
for i in range(8):
    x = random.uniform(-7, 7)
    y = random.uniform(-8, -2)
    cylinder("Bone shaft", (x, y, 0.08), 0.035, 0.55, bone, vertices=8,
             rotation=(0, math.pi/2, random.uniform(0, math.tau)))
    cylinder("Bone end", (x-0.28, y, 0.08), 0.09, 0.12, bone, vertices=8,
             rotation=(math.pi/2, 0, 0))

# Grass tufts
for i in range(120):
    x = random.uniform(-10, 10)
    y = random.uniform(-10, 8)
    h = random.uniform(0.25, 0.55)
    blade = cube("Dead grass", (x, y, h/2), (0.025, 0.025, h),
                 grass, bevel=0.01, rotation=(random.uniform(-0.25, 0.25),
                                              random.uniform(-0.25, 0.25),
                                              random.uniform(0, math.tau)))

# Lighting
world = bpy.data.worlds.new("Moonlit World")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.006, 0.012, 0.025, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

bpy.ops.object.light_add(type="AREA", location=(-4, -8, 12))
moon_light = bpy.context.object
moon_light.name = "Cold moon key"
moon_light.data.energy = 1600
moon_light.data.color = (0.48, 0.62, 1.0)
moon_light.data.size = 8
look_at(moon_light, (0, 0, 2))

bpy.ops.object.light_add(type="AREA", location=(1, -12, 8))
front_light = bpy.context.object
front_light.name = "Eerie front fill"
front_light.data.energy = 550
front_light.data.color = (0.24, 0.42, 0.75)
front_light.data.size = 7
look_at(front_light, (0, 0, 3))

bpy.ops.object.light_add(type="POINT", location=(0, -5.5, 3.0))
porch_light = bpy.context.object
porch_light.name = "Porch ghost light"
porch_light.data.energy = 420
porch_light.data.color = (1.0, 0.28, 0.08)
porch_light.data.shadow_soft_size = 2.0

bpy.ops.object.light_add(type="POINT", location=(-5.2, -2.8, 6.0))
tower_light = bpy.context.object
tower_light.name = "Tower window light"
tower_light.data.energy = 300
tower_light.data.color = (0.2, 0.9, 1.0)
tower_light.data.shadow_soft_size = 1.5

# Moon disc
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.4,
                                     location=(-9, 8, 14))
moon = bpy.context.object
moon.name = "Moon"
moon.data.materials.append(cyan_glow)

# Camera
bpy.ops.object.camera_add(location=(14, -18, 10))
camera = bpy.context.object
camera.name = "Camera"
camera.data.lens = 50
camera.data.sensor_width = 36
look_at(camera, (0, 0, 3.3))
bpy.context.scene.camera = camera

# Fog volume
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 2.0))
fog = bpy.context.object
fog.name = "Ground fog"
fog.dimensions = (24, 18, 4)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
fog_mat = bpy.data.materials.new("Volumetric fog")
fog_mat.use_nodes = True
nodes = fog_mat.node_tree.nodes
nodes.clear()
output = nodes.new("ShaderNodeOutputMaterial")
volume = nodes.new("ShaderNodeVolumePrincipled")
volume.inputs["Density"].default_value = 0.008
volume.inputs["Color"].default_value = (0.12, 0.18, 0.18, 1)
fog.data.materials.append(fog_mat)

# Render settings
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 96
scene.eevee.use_gtao = True
scene.eevee.gtao_distance = 3
scene.eevee.gtao_factor = 1.5
scene.eevee.use_bloom = True
scene.eevee.bloom_intensity = 0.08
scene.eevee.bloom_radius = 3
scene.render.resolution_x = 768
scene.render.resolution_y = 768
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.abspath("haunted_house.png")
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 1.15
scene.view_settings.gamma = 1.0
scene.camera.data.dof.use_dof = True
scene.camera.data.dof.focus_object = bpy.data.objects["Main house"]
scene.camera.data.dof.aperture_fstop = 5.6

# Save blend and render preview
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("haunted_house.blend"))
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("haunted_house.blend"))

print("Saved haunted_house.blend and haunted_house.png")
