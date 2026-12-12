# Test Project #01 — Producer Brief

- **Title:** *What Happens If You Never Pull Out a Splinter?*
- **Target Duration:** `35 seconds` (`1,050 frames` @ `30 fps`, `1080x1920`)
- **Template:** `ZDF_Master_Template_v1.blend` (Blender 5.3.1)

## Locked Voiceover Script (~95 Words)

> *(0:00)* If you leave a wooden splinter stuck under your skin, your body immediately goes to war. *(0:05)* The jagged wood tears through nerve endings, triggering a sharp burst of pain. *(0:10)* Within hours, blood vessels swell and flood the area with white blood cells trying to eat the wood. *(0:17)* But wood is too tough to dissolve. *(0:20)* So your immune cells lock together, building a thick wall of scar tissue around it to seal it off. *(0:27)* Eventually, rising pressure pushes the trapped splinter upward—until your skin literally spits it back out.

## Timestamped Shot-by-Shot Sheet

| Shot | Time | Lens & Camera Move | 3D Action, Physics & Shaders | Foley SFX Cue (Post) |
| :--- | :--- | :--- | :--- | :--- |
| **SH01** | `0:00–0:05` | `50mm` -> punch-in to `85mm` macro | Everyman character slides hand across rough wooden plank (`BlenderKit`). Flinches back; camera dives into fingertip where a jagged splinter pierces `MAT_ZDF_Skin_SSS` with visible soft-body skin denting. | Wood scrape -> wood snap -> skin pierce + gasp |
| **SH02** | `0:05–0:10` | `100mm` macro, slow push-in + micro-shake | Animated `Boolean` cutaway slices finger open (`LIGHT_Macro_Internal`), revealing epidermis/dermis layers. Splinter tip snags a nerve fiber (`MAT_ZDF_Fresnel_Glow_Red`) sending an electric pulse up the strand. | Wet slice whoosh -> electric zap / sting thud |
| **SH03** | `0:10–0:17` | `85mm`, subtle orbit around splinter | Nearby capillary (`MAT_ZDF_Wet_Tissue`) swells and darkens. Geometry Nodes spawns 40+ white blood cells squeezing through the vessel wall and swarming onto the jagged wood. | Low heartbeat swell -> wet squelches + pop ticks |
| **SH04** | `0:17–0:20` | `105mm` tight macro, locked drift | White blood cells press against rigid wood grain and deform via soft-body collision—wood remains completely intact. Subtle red Fresnel outline flashes on the wood. | Rubbery squishes -> dull woody knock |
| **SH05** | `0:20–0:27` | `85mm`, slow pull-back + orbit | Immune cells link together and morph into a fibrous translucent shell (`MAT_ZDF_Fresnel_Glow_Cyan`) wrapping tightly around the splinter like a cocoon. | Tightening tension creak -> crystalline lock-in |
| **SH06** | `0:27–0:32` | `85mm` orthographic side cutaway | Fluid/pressure builds beneath the encapsulated splinter (warm glowing pocket swelling underneath), pushing the splinter upward through the skin layers. | Rising hydraulic hum -> wet stretch |
| **SH07** | `0:32–0:35` | `65mm` surface macro, snap-zoom on pop | Seamless cut back to outer fingertip (`LIGHT_Clean_Daylight`). Skin bulges slightly, then pops the encapsulated splinter cleanly onto the surface. | Crisp wet pop -> subtle resolving whoosh |

## 60-Second QA Checklist

- [ ] **No dead air or static frames:** Continuous camera motion and cuts locked to exact VO beats.
- [ ] **Tactile skin:** Visible SSS, micro-pore roughness, and soft-body denting in SH01 and SH07.
- [ ] **Solid cutaway:** Zero hollow backface gaps or Z-fighting in SH02–SH06.
- [ ] **Safe-zone clean:** All hero action stays inside the middle 60% vertical band.
- [ ] **Turnaround:** Playblast in 24–48 hours; full render completed within 4–5 days.
