# UNITZ

A local Blender toolkit and library of animated 3D units for games and videos. Each published unit includes an editable Blender scene, a self-contained GLB, a JSON manifest, a still preview and a video.

## Goliath

[Watch the seven animations](library/goliath/animations.mp4) · [Get the GLB](library/goliath/goliath.glb) · [Open the manifest](library/goliath/unit.json)

![Blue Goliath walker with twin cannons and an amber cockpit](library/goliath/preview.png)

This fan-made study of the StarCraft Goliath uses procedural geometry and rigid moving parts. The walk was inferred from a still reference. All seven animations were authored in Blender.

## Use a unit in your game

1. Find the unit in `library/<id>/unit.json`. The [published catalog](library/index.json) lists the original example. New units and their modeling scripts stay local and must be copied separately to other machines.
2. Copy its GLB and unit.json into your game. Load the GLB with a glTF 2.0 loader that supports animated node transforms.
3. Play a clip by its exact name. For movement speeds, weapon timing and root rotation, see the [integration guide](library/README.md).

## Build locally

The scripts were tested with Blender 5.3.1 on Windows. They use Blender's bundled Python. To build and validate all seven clips, follow the [library build instructions](library/README.md#rebuild-the-library-edition).

For a quick modeling test in PowerShell, run the following from the repository root.

~~~powershell
# Set this only if Blender is installed elsewhere.
$env:BLENDER_EXE = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
.\unitz.ps1 -Model shield
.\unitz.ps1 -Model goliath
~~~

The launcher creates a timestamped folder under exports with an editable scene, a GLB and a preview. The Goliath test also produces an in-place walk in cycle.glb. To render and check the walk demo, replace the example folder below with the actual output path.

~~~powershell
$folder = 'exports/goliath-TIMESTAMP'
& $env:BLENDER_EXE --background "$folder/model.blend" --python-exit-code 1 --python render_walk.py
& $env:BLENDER_EXE --background --factory-startup --python-exit-code 1 --python verify_walk.py -- $folder
~~~

## Add a model

Create a Blender Python script in models using Z up and -Y forward. The optional -Reference parameter loads a local image into the scene and exposes it as the reference variable. Each model script defines its own geometry. Reference images and intermediate exports stay local by default.
