# Vertical Blender Explainer Pipeline

A Blender template builder and production workflow for short, vertical 3D explainer videos.

One Python script builds a ready-to-animate 9:16 Blender scene with cameras, lighting presets, reusable materials, a cutaway helper, render settings, and a compositor setup. The accompanying documents describe a five-day production workflow and include a complete example producer brief.

> **Status:** early public release. The template builder is usable, but expect the workflow, defaults, and documentation to evolve as more productions test it.

<h2>Preview</h2><p><img src="assets/screenshots/01_clean_daylight.jpg" alt="Clean Daylight" width="200"> <img src="assets/screenshots/02_blue_void.jpg" alt="Blue Void" width="200"> <img src="assets/screenshots/03_macro_internal.jpg" alt="Macro Internal" width="200"> <img src="assets/screenshots/04_red_glow_callout.jpg" alt="Red Glow Callout" width="200"></p><p><a href="assets/demo-24s.mp4">Watch the 24-second demo</a> · <a href="examples/ZDF_Master_Template_example.blend">Download the example template</a></p><h2>What the script builds</h2>

Running `scripts/build_zdf_master_template.py` creates:

- A **1080 × 1920** vertical scene at **30 fps**, with a 35-second default timeline
- Motion blur and AgX Medium High Contrast colour management
- Cycles render settings with adaptive sampling, OpenImageDenoise, clamped light paths, and 16-bit OpenEXR output
- Organised Outliner collections for cameras, lights, characters, environment, hero props, cutters, and VFX
- A 50 mm master camera and an 85 mm macro camera, both tracking a shared focus target
- Three lighting/world presets:
  - Clean Daylight
  - Blue Void with a shadow-catcher floor
  - Macro Internal
- Six reusable materials:
  - Skin with subsurface scattering
  - Wet tissue
  - Red and cyan Fresnel glow
  - X-ray cutaway shell
  - Solid cutaway cap
- A wireframe Boolean cross-section cutter
- A compositor node group with Fog Glow and subtle lens dispersion

## Requirements

- **Blender 5.3.1** is the version this template was built for.
- A GPU is recommended for the default Cycles settings. If you are using CPU rendering or integrated graphics, reduce samples and disable or simplify expensive passes before rendering a full sequence.
- No third-party Blender add-ons are required to run the template builder.

The production SOP mentions optional external tools and asset libraries. Those are workflow suggestions, not dependencies of the script.

## Quick start

### Option 1: Run it inside Blender

1. Download or clone this repository.
2. Open Blender.
3. Open the **Scripting** workspace.
4. Choose **Open**, select `scripts/build_zdf_master_template.py`, then choose **Run Script**.
5. Save the generated scene as your production template, for example `Master_Template_v1.blend`.

> The script starts from an empty factory scene. Run it in a new Blender session or save your current work first.

### Option 2: Run it headlessly and save the template

From a terminal, run Blender in the background and pass an output path after `--`:

```bash
blender --background --python scripts/build_zdf_master_template.py -- --output Master_Template_v1.blend
```

The output path may be relative or absolute. Parent folders are created automatically.

To see the script's command-line help:

```bash
blender --background --python scripts/build_zdf_master_template.py -- --help
```

## Production workflow

The repository includes two production documents:

- [5-Day Studio Production SOP](docs/PIPELINE_SOP.md) — technical specifications, production gates, rendering, compositing, Foley, and final mix targets.
- [Test Project 01 Producer Brief](docs/TEST_01_PRODUCER_BRIEF.md) — an example 35-second brief with voiceover timing, a shot sheet, camera notes, effects notes, and a QA checklist.

A typical production follows this sequence:

1. Lock the script, voiceover, and shot sheet.
2. Block every shot in the template and approve a playblast before final rendering.
3. Animate, simulate, and look-dev one preview frame per shot.
4. Render and composite the approved shots.
5. Add Foley, music, captions, and the final loudness-controlled mix.

## Repository structure

```text
.
├── docs/
│   ├── PIPELINE_SOP.md
│   └── TEST_01_PRODUCER_BRIEF.md
├── scripts/
│   └── build_zdf_master_template.py
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Customising the template

The generated scene is a starting point, not a locked production file. Common adjustments include:

- Changing the timeline length to match your voiceover
- Switching Cycles from GPU to CPU rendering
- Reducing samples for preview renders
- Changing the output folder and file format
- Replacing the default world and lighting with your own studio look
- Adding your own characters, props, materials, and camera moves

If you improve the builder itself, please consider contributing the change back. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

- Example `.blend` file and preview renders
- Screenshots and a short setup video
- Additional camera-shot presets
- Optional Eevee preview/final presets for lower-powered hardware
- Caption-safe framing guides and export presets
- More example producer briefs

## Contributing

Bug reports, documentation fixes, tested Blender-version compatibility notes, and small focused improvements are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## Licence

This project is released under the [MIT Licence](LICENSE).

## Disclaimer

This is an independent open-source workflow project. It is not affiliated with or endorsed by Zack D. Films or any other creator, studio, or platform mentioned as a style or production reference.
