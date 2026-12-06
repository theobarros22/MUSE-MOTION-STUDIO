<div align="center">

# 🎬 MUSE-MOTION-STUDIO

**Production-Grade `2D`, `2.5D` & `3D` Animation Skill + Deterministic Engines for Meta Muse (`media.generate_video`)**

[![English](https://img.shields.io/badge/Lang-English-blue?style=for-the-badge)](README.md)
[![Português](https://img.shields.io/badge/Idioma-Portugu%C3%AAs-green?style=for-the-badge)](README.pt-BR.md)
[![简体中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-red?style=for-the-badge)](README.zh-CN.md)
[![CI](https://github.com/theobarros22/MUSE-MOTION-STUDIO/actions/workflows/ci.yml/badge.svg)](https://github.com/theobarros22/MUSE-MOTION-STUDIO/actions/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/Tests-84%20Passing-brightgreen?style=for-the-badge)](#-tests)

`2D Paper, Ink & Classic Cartoon` · `2.5D Chiaroscuro Parallax` · `3D Pixar & Clay` · `Live-Action 24fps` · `3×10s resume_from_snapshot_id` · `Frame QA + -14 LUFS`

Created by **Theo Barros — Vollare Intelligence**

</div>

---

## 🖼️ Real Production Showcase (`2D` · `2.5D` · `3D`)

### 🎥 Live Side-by-Side Motion Previews (Real Meta Muse Outputs, `9:16` @ `24 fps`)

| `2D-CLASSICO` vs. `3D-CINEMA` Pixar (*Two Ducklings*) | `REALISTA-ACAO` vs. `3D-CINEMA` Pixar (*Action Rooftop Chase*) |
| :---: | :---: |
| ![Live Motion 2D vs Pixar Ducklings](assets/showcase/preview_patinhos_2d_vs_pixar.gif) | ![Live Motion Live-Action vs Pixar Action](assets/showcase/preview_acao_realista_vs_pixar.gif) |

### 🎨 `2D` Axis — Editorial Paper Collage (`9:16`), Hand-Drawn Ink & Character Sheets

| Vox Editorial Collage `9:16` (10 Scenes) | High-Contrast Cover `9:16` | 2D Character Sheet |
| :---: | :---: | :---: |
| ![Vox Collage 9:16](assets/showcase/showcase_2d_vox_colagem.jpg) | ![Vox Cover 9:16](assets/showcase/showcase_2d_vox_capa.jpg) | ![2D Characters](assets/showcase/showcase_2d_personagens.webp) |

### 🎞️ `2.5D` Axis — Chiaroscuro Sacred Painting + Depth Parallax + Character Dialogue

| Dramatic Dialogue (*Temptation in the Desert*) | Dark Historical Epic (*The Crucifixion*) | Emotional Climax (*Jesus Wept — John 11*) |
| :---: | :---: | :---: |
| ![Chiaroscuro 2.5D Dialogue](assets/showcase/showcase_25d_chiaroscuro_dialogo.jpg) | ![Chiaroscuro 2.5D Epic](assets/showcase/showcase_25d_sombrio_epico.jpg) | ![Lazarus 2.5D Scene](assets/showcase/showcase_25d_lazaro.webp) |

### 🎬 Action Film Test — Same Scene, Two Styles (`9:16`, 10s @ `24 fps`)

| Live-Action Cinematic (Realistic Leap) | Disney Pixar Style (Stylized 3D Leap) |
| :---: | :---: |
| ![Action Realistic Leap](assets/showcase/showcase_acao_realista_salto.jpg) | ![Action Pixar Leap](assets/showcase/showcase_acao_pixar_salto.jpg) |

| Live-Action Hero Close-Up | Pixar Hero Close-Up |
| :---: | :---: |
| ![Action Realistic Hero](assets/showcase/showcase_acao_realista_heroi.jpg) | ![Action Pixar Hero](assets/showcase/showcase_acao_pixar_heroi.jpg) |

Same rooftop chase at sunset, generated in both modes — photorealistic live-action (`REALISTA-ACAO`) and stylized 3D Pixar (`3D-CINEMA`). Frames extracted at 4.8s (leap) and 8.5s (hero) with `bin/extract_frames.py`; full 10s test clips are `720×1280 @ 24 fps`, H.264 + AAC, decode-verified.

### 🐥 `2D` Classic vs. `3D` Pixar — Same Story, Two Worlds (`9:16`, 10s @ `24 fps`)

| `2D-CLASSICO` Hand-Drawn Storybook (*Two Ducklings*) | `3D-CINEMA` Pixar Fur & Studio Lighting (*Two Ducklings*) |
| :---: | :---: |
| ![Two Ducklings 2D Classic](assets/showcase/showcase_patinhos_2d.jpg) | ![Two Ducklings 3D Pixar](assets/showcase/showcase_patinhos_pixar.jpg) |

Same characters (Lili with red polka-dot bow & Bento with blue cap) splashing in a rainbow puddle — proving how swapping ONLY the `[2. STYLE LOCK]` block cleanly shifts Meta Muse between classic 2D watercolor cartoon and full 3D Pixar animation.

### 🎞️ `30s` Multi-Segment Continuity (`3 × 10s` via `resume_from_snapshot_id` — *The Light That Stays*)

**Live-Action Chiaroscuro (`3 × 10s = 30s`, `720×1280 @ 24 fps`):**
![A Luz Que Fica 30s Live-Action Continuity](assets/showcase/showcase_luz_realista_30s.jpg)

**Stylized 3D Pixar (`3 × 10s = 30s`, `720×1280 @ 24 fps`):**
![A Luz Que Fica 30s Pixar Continuity](assets/showcase/showcase_luz_pixar_30s.jpg)

Three chained 10-second Meta Muse generations (`SEG 1: Photographer in cathedral → SEG 2: Bride & groom in stained-glass golden light → SEG 3: Printed wedding photo resting in heirloom album`), maintaining wardrobe, warm golden light, and atmosphere across all 30 seconds in both styles.

---

## 🧠 Architecture: Built for Meta Muse's Real-World Limits

Built on the **Thin Center (`SKILL.md`) + Lazy References (`references/`) + Deterministic Scripts (`bin/` & `motores/`)** pattern, `MUSE-MOTION-STUDIO` solves the 4 real bottlenecks of `media.generate_video`:

```mermaid
flowchart LR
    A[1. Pick Mode<br/>2D / 2.5D / 3D] --> B[2. Script & Split<br/>8-10s Beats]
    B --> C[3. 6-Layer Prompt<br/>STYLE LOCK + Motion]
    C --> D[4. Meta Muse<br/>media.generate_video<br/>resume_from_snapshot_id]
    D --> E[5. Visual QA<br/>bin/extract_frames.py]
    E --> F[6. Stitch & Master<br/>bin/stitch_and_master.py<br/>-14.0 LUFS / Reels 9:16]
```

| Meta Muse Constraint | How `MUSE-MOTION-STUDIO` Solves It |
|---|---|
| **~10s hard clip limit** | Splits longer stories into 8–10s beats chained via `resume_from_snapshot_id` + seamless `ffmpeg` stitching. |
| **No audio input accepted** | Generates expressive visual acting + ambient cues in Muse, then injects voiceover/dialogue + clean soundtrack in post at **`-14.0 LUFS / -1.9 dBTP`**. |
| **HTTP 400 on non-ASCII filenames** | Enforces strict ASCII reference filenames (`ref_c01.jpg`) before upload. |
| **Weak photorealistic face-lock** | Uses verbatim character identity blocks + stylized `2D`/`2.5D`/`3D` art direction where visual identity holds rock-solid. |

---

## 🎛️ The 10 Official Modes (`2D` · `2.5D` · `3D` · `Live-Action`)

| Axis | Mode ID | Visual Style | Best For | Local Engine / Reference |
|---|---|---|---|---|
| **2D** | `2D-PAPEL` | Handcrafted matte Canson paper-cutout stop-motion (`12 fps`, rigid FK pin joints, zero JibJab, zero white sticker border) | Music videos, cute character animations | `references/estilos_2d_desenho_muse.md` |
| **2D** | `2D-TINTA` | Vintage India-ink on cream paper (`#F4ECD8`), jointed 2D pin puppets, single crimson/ochre accent | Fast explainers, history, comedy | `motores/2d_tinta_e_pino/` |
| **2D** | `2D-VOX` | Textured kraft paper (`#C9A26B`), B&W halftone engravings, crimson arrows & yellow highlighter | Viral facts, biblical curiosities, documentaries | `motores/2d_vox_colagem/montar_vox_biblico_9x16.py` |
| **2D** | `2D-CLASSICO` | Hand-drawn 2D storybook cartoon with dark-ink outlines & watercolor backgrounds (`24 fps`) | Kids stories, musical fables, expressive 2D | `references/estilos_2d_desenho_muse.md` |
| **2D** | `2D-PIXEL` | Lit layered 16-bit pixel art (PixelCore 6-family lighting + nearest-neighbor `--pixel-crisp`) | Retro loops, glowing pixel worlds, game trailers | `references/estilos_2d_desenho_muse.md` |
| **2.5D** | `2.5D-CHIAROSCURO` | Caravaggio / Gustave Doré oil painting + 3D depth parallax, volumetric rays, floating dust, colored speaker subtitles, dramatic silence + echo | Emotional biblical dialogues & dark mysteries | `motores/3d_cinematico_dialogo/montar_cinematico_9x16.py` |
| **2.5D** | `2.5D-CARTOON3D` | Flat 2D ink-outlined cartoon characters inside a painted 3D toon world (gliding cameras, violet shadows, 6×10s viral formula) | Science/history viral shorts (55–70s) | `references/formula_viral_e_pipeline.md` |
| **3D** | `3D-CINEMA` | Hand-painted stylized 3D film (Arcane / Pixar studio lighting, shallow DOF, arc motion) | Animated short films, trailers, fables | `references/estilos_3d_animacao_muse.md` |
| **3D** | `3D-CLAY` | Miniature stop-motion clay & soft felt diorama (`12 fps`, warm tungsten macro lighting) | Cozy storytelling, tactile shorts | `references/estilos_3d_animacao_muse.md` |
| **Cinema** | `REALISTA-ACAO` | Photorealistic 35mm live-action cinema (`24 fps`, anamorphic DOF, dramatic golden-hour / chiaroscuro light) | Action sequences, emotional shorts, A/B tests | `references/estilos_3d_animacao_muse.md` |

---

## 📝 Complete Copy-Paste Examples (6-Layer Muse Prompts)

### Example 1 — `2.5D-CHIAROSCURO` (Segment 1 of 3 — 10s Vertical `9:16`)
```text
[1. FORMAT & DURATION]
10-second vertical 9:16 video. Dramatic twilight confrontation in the barren Judean desert.

[2. STYLE LOCK & IDENTITY]
Dark classical chiaroscuro oil painting brought to life in 2.5D cinematic motion, Caravaggio and Gustave Dore aesthetic, painterly brushwork, volumetric golden-white sacred light piercing obsidian shadows, floating dust motes, slow 3D parallax drift.
Character (verbatim across all segments): A dignified bearded first-century Galilean man in a weathered sand-colored linen robe, calm exhausted eyes lit softly by warm golden-white rim light.

[3. SETTING & LIGHTING]
Rocky Judean wilderness at dusk under bruised indigo storm clouds. Warm golden horizon glow behind the man; deep cold shadows in the rocky foreground.

[4. TIMED ACTION BEATS (0-10s)]
0-3s: The man kneels quietly among rough desert stones, breathing slowly as golden dust drifts through the air.
3-7s: A tall hooded black faceless shadow silhouette edged only by thin cold silver rim-light steps slowly into the left edge of the frame, extending a dark hand toward the stones.
7-10s: The man raises his head calmly without fear; warm golden light intensifies gently around his eyes, holding steady for transition.

[5. CAMERA & MOTION LANGUAGE]
Medium-wide shot transitioning via slow deliberate push-in (no handheld shake), revealing 3D parallax depth between foreground rocks and distant mountains.

[6. AMBIENT SOUND & STRICT CONSTRAINTS]
Ambient sound cue: Low dry desert wind, subtle distant rumble.
STRICT CONSTRAINTS: Keep bottom 25% dark and uncluttered for serif subtitles. Strictly NO text, NO letters, NO numbers, NO watermarks, NO horns or red skin on the shadow figure, NO face morphing.
```

> **Segment 2 (`10-20s`)**: Pass `resume_from_snapshot_id` from Segment 1 (do NOT re-upload the reference image) and start the prompt with: *"Continuation segment 2 of 3. Seamlessly continue from the previous shot with the EXACT same character, robe, lighting, and chiaroscuro oil-painting style."*

### Example 2 — `2D-PAPEL` (10s Vertical `9:16` Stop-Motion `12 fps`)
```text
[1. FORMAT & DURATION]
10-second vertical 9:16 handcrafted paper-cutout stop-motion animation at 12fps ("on twos").

[2. STYLE LOCK & IDENTITY]
Matte Canson colored paper cutouts with short crisp dark drop shadows (2-3px, #2a1608) and subtle paper grain. Rounded chibi characters with warm skin paper, two small vertical black oval eyes (no white sclera), soft rosy cheeks, NO nose, clean burgundy open-mouth cutouts. Rigid paper-puppet joint motion hinged at elbow and heel.
Character: Acoustic guitarist in ochre paper jacket and dark brown paper boots seated on a wooden paper stool holding a terracotta paper guitar.

[3. SETTING & LIGHTING]
Cozy warm studio room expanded vertically in 9:16 with clear wall space at the top and full wooden floor visible at the bottom showing both boots. Soft overhead tungsten light.

[4. TIMED ACTION BEATS (0-10s)]
0-3s: Right forearm pivots rigidly at the elbow pin strumming straight guitar strings while the right boot toe lifts on the upbeat.
3-7s: Boot taps cleanly flat to the floor on each beat; character blinks for 2 frames and opens burgundy paper mouth singing happily.
7-10s: Gentle head nod in rhythm, holding clean frame at the end.

[5. CAMERA & MOTION LANGUAGE]
Locked-off static front camera (tripod), authentic 12fps stop-motion cadence with tiny 0.35px handmade paper micro-jitter.

[6. AMBIENT SOUND & STRICT CONSTRAINTS]
Ambient sound cue: Warm acoustic guitar strum and soft wooden floor foot tap.
STRICT CONSTRAINTS: Strictly NO photographic faces pasted on cartoon bodies (no JibJab), NO thick white sticker outline, NO rubbery warping of guitar strings, NO text, NO watermarks.
```

### Example 3 — `3D-CINEMA` (10s Vertical `9:16` Stylized 3D)
```text
[1. FORMAT & DURATION]
10-second vertical 9:16 stylized 3D animated short film shot.

[2. STYLE LOCK & IDENTITY]
Hand-painted PBR stylized 3D film aesthetic (Arcane / Pixar studio quality), rich brushwork visible on 3D surfaces, cinematic three-point lighting, shallow depth of field.
Character: Curious 9-year-old boy with messy dark curls, oversized warm amber wool scarf, holding a glowing brass compass in both hands.

[3. SETTING & LIGHTING]
Misty cobblestone alley at blue-hour twilight with glowing paper lanterns overhead and warm golden bounce light from the compass illuminating the boy's face.

[4. TIMED ACTION BEATS (0-10s)]
0-3s: Boy looks down at the compass; needle spins with physical anticipation then snaps firmly north.
3-7s: Boy's eyes widen with wonder as golden light particles drift upward from the compass dial; scarf flutters gently in the night breeze.
7-10s: Boy looks up toward the glowing archway ahead and settles into a determined smile.

[5. CAMERA & MOTION LANGUAGE]
Slow orbital push-in from medium shot to expressive close-up with smooth rack focus from compass needle to the boy's eyes.

[6. AMBIENT SOUND & STRICT CONSTRAINTS]
Ambient sound cue: Gentle night breeze, faint metallic compass click, soft magical chime.
STRICT CONSTRAINTS: Keep bottom 25% darker for subtitles. Strictly NO text, NO letters, NO watermarks, NO extra fingers.
```

---

## ⚡ Quick Start (30 Seconds)

### 1. Use in Meta Muse / MuseLink / Muse Portal
Import this GitHub repository URL directly as a Skill:
```text
https://github.com/theobarros22/MUSE-MOTION-STUDIO
```
Or paste [`SKILL.md`](SKILL.md) into Meta Muse chat and say:
> *"Activate `muse-motion-studio` in mode `2.5D-CHIAROSCURO` (or `2D-PAPEL` / `2D-VOX` / `3D-CINEMA`) and plan a 30-second 9:16 video (3 × 10s segments) about [your topic]."*

### 2. Local CLI Prompt Builder, QA & Mastering (`ffmpeg` + Python 3.10+)
```bash
# Step 0: Build & validate a 6-layer Meta Muse prompt from any of the 8 official modes
python bin/build_prompt.py --listar-modos
python bin/build_prompt.py \
  --modo 3D-CINEMA \
  --tema "Two ducklings splashing in a rainbow puddle" \
  --personagem "Lili with red polka-dot bow and Bento with blue cap" \
  --segmento 1/3 \
  --referencia ref_c01.jpg \
  --saida prompt_seg1.txt

# Step 1: Extract frames & build visual QA contact sheet before approving
python bin/extract_frames.py ./segments --por-clipe 3

# Step 2: Stitch 10s Muse segments (native 24fps) + optional SRT subtitles, pixel-crisp scaling & Muse ambient at -14.0 LUFS
python bin/stitch_and_master.py \
  --pasta ./segments \
  --voz voiceover.wav \
  --trilha soundtrack.wav \
  --legenda captions.srt \
  --manter-ambiente \
  --saida final_REELS_LEVE.mp4

# Step 3: Automated video QA (black frames, frozen spans, decode integrity, -14 LUFS loudness)
python bin/qa_video.py final_REELS_LEVE.mp4 --json-out qa_report.json

# Bonus: Batch storyboard factory (generate multi-video 6-layer prompt packs + 6-stage pipeline plans)
python bin/batch_factory.py --template > batch.json
python bin/batch_factory.py --manifesto batch.json --saida-dir ./batch_out
```

---

## 🧪 Tests

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt  # ffmpeg/ffprobe are system deps
.venv/bin/python -m pytest -q
```

`tests/` covers pure validators (ASCII reference names, 6-layer prompts, verbatim STYLE LOCK), natural segment ordering, `extract_frames` and `stitch_and_master` (real ffmpeg, synthetic fixtures), pure functions of the Vox/Cinematico engines, and Tinta engine project validation/render. Cinematico tests skip without `cv2`.

## 📄 License
[MIT License](LICENSE) — free to use, adapt, and contribute.
