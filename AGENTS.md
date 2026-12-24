# UNITZ project instructions

Only version shared tooling, configuration, and documentation. Never stage, commit, or push unit files, unit-specific code, references, renders, or local catalog entries. Do not force-add ignored files. Existing tracked examples remain tracked, so stage shared files by explicit path and inspect the staged diff before committing. Keep all new unit-specific logic under models/ and all assets under library/<id>/.

Discover local units by looking for library/*/unit.json. Keep library/index.json unchanged when adding units. Read the relevant unit.json and use its sibling GLB. Follow library/README.md to rebuild all seven Goliath clips. The unitz.ps1 launcher builds only the walk for Goliath.

Create models/<name>.py with Blender Python, Z up and -Y forward. Run ./unitz.ps1 -Model name -Reference "path". The optional image is available as reference. Each model needs its own geometry code. The launcher prepares the camera, lights, exports and render.

Use local Blender and bpy. Keep reference images away from external generation services. Inspect the reference once and reuse existing model scripts where practical. Avoid dumping binaries, base64 or lengthy logs into chat.

Look for Blender in BLENDER_EXE, PATH or the local installation. Use --background --factory-startup --python-exit-code 1 --python for new scenes. Save editable Blender scenes, GLBs and previews in new exports folders. Preserve existing work. Check proportions and silhouette before delivery. Identify inferred details and any remaining rigging or animation work.

Keep project files, asset names, labels, documentation and code in English.
