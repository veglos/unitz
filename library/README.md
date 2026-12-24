# Unit library

Read [index.json](index.json) for the published example. To discover all units on this machine, scan `library/*/unit.json` and read each manifest's ID. Resolve asset paths relative to the manifest.

## Local units

Keep each new unit in its own `library/<id>/` folder with a `unit.json` manifest. Store its Blender script in `models/<id>.py` and its input images in `references/`. Verify the exported clips before use. These new files stay local. Leave the published index unchanged. Git still tracks the original examples, so review staged paths before committing shared tooling.

## Goliath integration

Copy [goliath.glb](goliath/goliath.glb) and [unit.json](goliath/unit.json) into your game. The GLB embeds materials and rigid part animations. In [the editable scene](goliath/goliath.blend), timeline markers identify each clip. Frame ranges include both endpoints. Use the [preview](goliath/preview.png) and [video](goliath/animations.mp4) for visual checks.

The GLB uses +Z forward and +Y up. Parent the model to a game object that owns its world position and facing. Clip names are case-sensitive.

| Clip | Duration | Playback |
| --- | ---: | --- |
| Idle | 3.0 s | Loop while stationary |
| Walk | 1.2 s | Loop and move at 2.125 units/s |
| Run | 0.8 s | Loop and move at 4.25 units/s |
| Turn | 1.6 s | Rotate 90 degrees to the pilot's right using root motion |
| Attack | 1.2 s | Fire four alternating shots |
| Hit | 0.7 s | Recoil and recover |
| Death | 2.0 s | Collapse and hold the last frame |

- **Locomotion**. For Walk and Run, set playback rate to world speed divided by the product of uniform scale and nominal clip speed.
- **Turning**. Turn animates MotionRoot. At the end, transfer its rotation to the parent and reset the local root before playing the next clip. Apply the turn only once.
- **Combat**. Attack events specify the shot time in seconds and the recoiling part, Cannon.L or Cannon.R. The game supplies projectiles, particles, sound and damage.

## Rebuild the library edition

Run these commands in PowerShell from the project root. The first script prints a new output directory. Replace OUTPUT_DIRECTORY with that path in the second command.

~~~powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender --background --factory-startup --python-exit-code 1 --python build_library.py
& $blender --background --factory-startup --python-exit-code 1 --python verify_library.py -- 'OUTPUT_DIRECTORY'
~~~

The builder uses models/goliath.py. Keep manual edits to the Blender scene separately. The verifier imports the GLB into a fresh scene, checks all seven clips and renders the preview and video. Review the outputs before copying the five files listed in the manifest, including the manifest itself, to library/goliath. The scripts leave the published library untouched.
