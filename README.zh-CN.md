<div align="center">

# 🎬 MUSE-MOTION-STUDIO

**专为 Meta Muse (`media.generate_video`) 打造的 `2D`、`2.5D` 与 `3D` 动画超级技能 + 确定性渲染引擎**

[![English](https://img.shields.io/badge/Lang-English-blue?style=for-the-badge)](README.md)
[![Português](https://img.shields.io/badge/Idioma-Portugu%C3%AAs-green?style=for-the-badge)](README.pt-BR.md)
[![简体中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-red?style=for-the-badge)](README.zh-CN.md)

`2D 剪纸与水墨动画` · `2.5D 明暗油画视差` · `3D 风格化与定格黏土` · `10秒分段 + resume_from_snapshot_id` · `抽帧质检 + -14 LUFS 响度母带`

由 **Theo Barros — Vollare Intelligence** 打造

</div>

---

## 🖼️ 真实成片视觉展厅（`2D` · `2.5D` · `3D`）

### 🎨 `2D` 轴 — Vox 杂志拼贴 (`9:16`)、手绘水墨与角色设定表

| Vox 杂志剪贴动画 `9:16`（10镜实测） | 高对比度竖屏封面 `9:16` | 2D 角色设定表 |
| :---: | :---: | :---: |
| ![Vox 拼贴 9:16](assets/showcase/showcase_2d_vox_colagem.jpg) | ![Vox 封面 9:16](assets/showcase/showcase_2d_vox_capa.jpg) | ![2D 角色表](assets/showcase/showcase_2d_personagens.webp) |

### 🎞️ `2.5D` 轴 — 古典明暗油画 + 3D 深度视差 + 多角色对白

| 戏剧对白（《旷野受试探》） | 暗黑历史史诗（《十字架真相》） | 情感高潮（《耶稣哭了》） |
| :---: | :---: | :---: |
| ![Chiaroscuro 2.5D 对白](assets/showcase/showcase_25d_chiaroscuro_dialogo.jpg) | ![Chiaroscuro 2.5D 史诗](assets/showcase/showcase_25d_sombrio_epico.jpg) | ![拉撒路 2.5D 镜头](assets/showcase/showcase_25d_lazaro.webp) |

---

## 🧠 核心架构：直击 Meta Muse 内置视频的 4 大工程边界

本项目采用 **精益路由 (`SKILL.md`) + 按需加载参考库 (`references/`) + 确定性本地脚本 (`bin/` & `motores/`)** 架构，彻底打通 `media.generate_video` 从写词到成片的闭环：

```mermaid
flowchart LR
    A[1. 选择风格轴<br/>2D / 2.5D / 3D] --> B[2. 分镜拆段<br/>每段 8-10 秒]
    B --> C[3. 六段式提示词<br/>STYLE LOCK + 运镜]
    C --> D[4. Meta Muse 生成<br/>media.generate_video<br/>resume_from_snapshot_id]
    D --> E[5. 抽帧自查 QA<br/>bin/extract_frames.py]
    E --> F[6. 拼接与混音母带<br/>bin/stitch_and_master.py<br/>-14.0 LUFS / 竖屏 Reels]
```

| Meta Muse 真实限制 | `MUSE-MOTION-STUDIO` 解决方案 |
|---|---|
| **单条视频硬上限约 10 秒** | 自动按节拍拆分为 8–10 秒分段，后段传入前段的 `resume_from_snapshot_id` 保持连贯，再用 `ffmpeg` 无缝拼接。 |
| **不支持音频输入** | 在 Muse 中专注生成画面表演与环境声，后期通过 `bin/stitch_and_master.py` 注入配音、多角色对白与无版权配乐，并统一响度至 **`-14.0 LUFS / -1.9 dBTP`**。 |
| **非 ASCII 参考图文件名报 400** | 强制要求所有上传参考图使用纯英文 ASCII 命名（如 `ref_c01.jpg`）。 |
| **写实人像锁脸偏弱** | 采用逐字复用的角色设定块 + `2D`/`2.5D`/`3D` 风格化美术体系，跨镜头人物一致性大幅提升。 |

---

## 🎛️ 六大官方动画模式（`2D` · `2.5D` · `3D`）

| 维度 | 模式代号 | 视觉风格 | 适用场景 | 内置本地引擎 |
|---|---|---|---|---|
| **2D** | `2D-PAPEL` | 哑光卡纸定格剪纸动画（`12 fps` 一拍二、刚性关节木偶、零贴纸白边、零真人抠头） | 音乐短视频、可爱角色演出 | `references/estilos_2d_desenho_muse.md` |
| **2D** | `2D-TINTA` | 复古米黄纸黑墨水 2D 剪影关节动画，单一点缀色（绯红/赭黄） | 知识科普、历史故事、幽默短片 | `motores/2d_tinta_e_pino/` |
| **2D** | `2D-VOX` | 牛皮纸底纹 (`#C9A26B`) + 黑白版画剪贴 + 绯红箭头与荧光黄高亮 | 纪录片风解说、冷知识、热点解析 | `motores/2d_vox_colagem/montar_vox_biblico_9x16.py` |
| **2.5D** | `2.5D-CHIAROSCURO` | 卡拉瓦乔/多雷明暗法油画 + 3D 深度视差、体积光、微尘、分角色彩色字幕、高潮静默与回声 | 史诗对白、宗教/历史深度故事 | `motores/3d_cinematico_dialogo/montar_cinematico_9x16.py` |
| **3D** | `3D-CINEMA` | 风格化手绘质感 3D 电影（双城之战/皮克斯级三点布光、浅景深、自然缓动） | 原创动画短片、预告片、寓言故事 | `references/estilos_3d_animacao_muse.md` |
| **3D** | `3D-CLAY` | 3D 微缩定格黏土与毛毡手工质感（`12 fps`、暖色微距布光） | 治愈系叙事、手工风短片 | `references/estilos_3d_animacao_muse.md` |

---

## 📝 完整实战提示词范例（可直接复制到 Meta Muse）

### 范例 1 — `2.5D-CHIAROSCURO`（30秒短片第 1 段，10 秒竖屏 `9:16`）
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

> **第 2 段（`10–20秒`）接续技巧**：传入第 1 段返回的 `resume_from_snapshot_id`（不再重传参考图），并在段首声明延续同一人物、服装、光线与明暗油画风格。

### 范例 2 — `3D-CINEMA`（10 秒竖屏 `9:16` 风格化 3D 电影）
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

## ⚡ 30 秒快速上手

### 1. 在 Meta Muse / MuseLink / Muse Portal 中导入
直接添加本仓库链接作为 Skill：
```text
https://github.com/theobarros22/MUSE-MOTION-STUDIO
```
或直接将 [`SKILL.md`](SKILL.md) 粘贴到 Muse 对话框中，然后发送指令：
> *"启用 `muse-motion-studio` 技能，使用 `2.5D-CHIAROSCURO`（或 `2D-PAPEL` / `2D-VOX` / `3D-CINEMA`）模式，为我规划并生成一条 30 秒 `9:16` 竖屏动画（拆成 3 个 10 秒分段），主题是：[你的主题]。"*

### 2. 本地抽帧质检与母带导出（`ffmpeg` + Python 3.10+）
```bash
# 第一步：对所有 10 秒分段抽帧并生成视觉质检拼图
python bin/extract_frames.py ./segments --por-clipe 3

# 第二步：无损对齐拼接 + 混入配音与配乐（-14.0 LUFS 标准）
python bin/stitch_and_master.py \
  --pasta ./segments \
  --voz voiceover.wav \
  --trilha soundtrack.wav \
  --saida final_REELS_LEVE.mp4
```

---

## 📄 开源协议
[MIT License](LICENSE) — 欢迎自由使用、二次改编与贡献。
