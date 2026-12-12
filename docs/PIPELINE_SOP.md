# 5-Day Studio Production SOP (Blender 5.3.1)

## 1. Core Software & Asset Stack

| Pipeline Layer | Tooling | Purpose |
| :--- | :--- | :--- |
| **Core 3D Engine** | Blender 5.3.1 | Generalist modeling, shading, Geometry Nodes, Rigify, Cycles GPU |
| **3D Humans & Rigs** | Human Generator (`HumGen3D`) | One-click realistic characters with Rigify body + facial rigs |
| **Character Motion** | Cascadeur + Mocap Retargeting | Physics-assisted keyframing (3-5x faster than pure manual posing) |
| **Props & Anatomy** | BlenderKit, Sketchfab, TurboSquid | Rapid kitbashing; custom model only hero mechanisms/cutaways |
| **VFX & Physics** | EmberGen + Blender Soft-Body / Geometry Nodes | Real-time smoke/fire/fluids and tactile skin deformation |
| **Compositing & Audio** | Blender 5.x `CompositorNodeTree` / After Effects + DAW | Fog Glow bloom, impact shakes, dense Foley SFX, `-14.0 LUFS` mix |

## 2. Locked Technical Specifications

- **Format:** `1080x1920` (9:16), `30 fps`, Motion Blur ON (`Shutter: 0.50`).
- **Color Management:** `AgX` -> `AgX - Medium High Contrast`.
- **Render Engine:** `Cycles` (GPU Compute), Adaptive Sampling (`0.035`), `96` samples (`128` hero SSS, `64` fast cuts), `OpenImageDenoise` (`Albedo + Normal`, `Accurate`), NVIDIA DLSS viewport denoising optional on RTX GPUs.
- **Clamped Light Paths:** Max Bounces `6` (Diffuse `2`, Glossy `3`, Transmission `4`, Volume `1`, Transparent `6`), Direct Clamp `10.0`, Indirect Clamp `3.0`, Caustics OFF.
- **Output:** 16-bit Half-Float `OpenEXR` (`DWAA`), with Cryptomatte (Object + Material), Emit, AO, and Depth passes enabled.
- **Safe Zones:** Keep all hero action within the central 60% vertical band (`y = 18%–78%`).

## 3. Five-Day Producer-to-Artist Workflow

1. **Day 0 — Script, VO & Shot Sheet (Producer):** Lock 30–45s curiosity-loop script (~85–130 words, 155–165 WPM, zero dead air). Deliver final `VO.wav` + timestamped Shot Sheet in `01_AUDIO/`.
2. **Day 1 — Layout & Viewport Playblast (Artist -> Gate 1):** Drop `VO.wav` onto the timeline, block all shots inside `ZDF_Master_Template_v1.blend`, and export a `30 fps` playblast with frame/timecode burn-in. **No final rendering before Gate 1 sign-off.**
3. **Day 2–3 — Animation, Sims & Look-Dev (Artist -> Gate 2):** Refine poses in Cascadeur, bake soft-body/fluid/VDB sims, apply Fresnel highlight glows and Boolean cutaways, and send **1 Cycles preview frame per shot** for Look-Dev approval.
4. **Day 4 — Batch Render & Comp (Artist):** Render EXR sequences overnight, run through `ZDF_Master_Comp` / AE template, and deliver clean ProRes/MP4 video master.
5. **Day 5 — Hyper-Tactile Foley & Final Mix (Producer):** Layer exaggerated Foley SFX on every micro-impact, subtle tension music bed, optional crisp captions, master to `-14.0 LUFS (-1.5 dBTP)`, and publish.

## 4. Non-Negotiable Guardrails

- **Kitbash first:** Never model background props or rooms from scratch if available on BlenderKit/Sketchfab.
- **No lip-sync:** Characters emote via eyes, brows, posture, and hand gestures only.
- **1.5–3.0s visual beat rule:** Change camera angle, zoom level, shader highlight, or physics state every 1.5–3 seconds.
- **Solid cutaways only:** Every Boolean cross-section must use `MAT_ZDF_CutCap_Solid` so sliced geometry looks solid, never hollow.
