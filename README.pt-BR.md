<div align="center">

# 🎬 MUSE-MOTION-STUDIO

**Super Skill + Motores de Animação `2D`, `2.5D` e `3D` adaptados ao Meta Muse (`media.generate_video`)**

[![English](https://img.shields.io/badge/Lang-English-blue?style=for-the-badge)](README.md)
[![Português](https://img.shields.io/badge/Idioma-Portugu%C3%AAs-green?style=for-the-badge)](README.pt-BR.md)
[![简体中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-red?style=for-the-badge)](README.zh-CN.md)
[![CI](https://github.com/theobarros22/MUSE-MOTION-STUDIO/actions/workflows/ci.yml/badge.svg)](https://github.com/theobarros22/MUSE-MOTION-STUDIO/actions/workflows/ci.yml)
[![Testes](https://img.shields.io/badge/Testes-84%20Passando-brightgreen?style=for-the-badge)](#-testes)

`2D Papel, Tinta & Clássico` · `2.5D Parallax Chiaroscuro` · `3D Pixar & Clay` · `Live-Action 24fps` · `3×10s resume_from_snapshot_id` · `QA Visual + -14 LUFS`

Criado por **Theo Barros — Vollare Intelligence**

</div>

---

## 🖼️ Vitrine Real dos Estilos Produzidos (`2D` · `2.5D` · `3D`)

### 🎥 Prévias Animadas Lado a Lado (Vídeos Reais do Meta Muse, `9:16` @ `24 fps`)

| `2D-CLASSICO` vs. `3D-CINEMA` Pixar (*Dois Patinhos*) | `REALISTA-ACAO` vs. `3D-CINEMA` Pixar (*Perseguição no Telhado*) |
| :---: | :---: |
| ![Prévia Animada 2D vs Pixar Patinhos](assets/showcase/preview_patinhos_2d_vs_pixar.gif) | ![Prévia Animada Live-Action vs Pixar Ação](assets/showcase/preview_acao_realista_vs_pixar.gif) |

### 🎨 Eixo `2D` — Colagem Editorial Vox `9:16`, Desenho & Folha de Personagens

| Colagem Editorial Vox `9:16` (10 Cenas) | Capa Editorial `9:16` | Folha de Personagens 2D |
| :---: | :---: | :---: |
| ![Colagem Vox 9:16](assets/showcase/showcase_2d_vox_colagem.jpg) | ![Capa Vox 9:16](assets/showcase/showcase_2d_vox_capa.jpg) | ![Personagens 2D](assets/showcase/showcase_2d_personagens.webp) |

### 🎞️ Eixo `2.5D` — Pintura Sacra Chiaroscuro + Parallax 3D + Diálogo com Personagens

| Diálogo Dramático (*A Tentação no Deserto*) | Sombrio Épico (*A Crucificação*) | Clímax Emocional (*Ele chorou — João 11*) |
| :---: | :---: | :---: |
| ![Chiaroscuro 2.5D Diálogo](assets/showcase/showcase_25d_chiaroscuro_dialogo.jpg) | ![Chiaroscuro 2.5D Épico](assets/showcase/showcase_25d_sombrio_epico.jpg) | ![Cena Lázaro 2.5D](assets/showcase/showcase_25d_lazaro.webp) |

### 🎬 Teste de Filme de Ação — Mesma Cena, Dois Estilos (`9:16`, 10s @ `24 fps`)

| Live-Action Cinematográfico (Salto Realista) | Estilo Disney Pixar (Salto 3D Estilizado) |
| :---: | :---: |
| ![Ação Salto Realista](assets/showcase/showcase_acao_realista_salto.jpg) | ![Ação Salto Pixar](assets/showcase/showcase_acao_pixar_salto.jpg) |

| Close do Herói Live-Action | Close do Herói Pixar |
| :---: | :---: |
| ![Ação Herói Realista](assets/showcase/showcase_acao_realista_heroi.jpg) | ![Ação Herói Pixar](assets/showcase/showcase_acao_pixar_heroi.jpg) |

Mesma perseguição no telhado ao pôr do sol, gerada nos dois modos — live-action fotorrealista (`REALISTA-ACAO`) e 3D estilizado Pixar (`3D-CINEMA`). Frames extraídos aos 4,8s (salto) e 8,5s (herói) com `bin/extract_frames.py`; os clipes completos de 10s são `720×1280 @ 24 fps`, H.264 + AAC, com decode verificado.

### 🐥 `2D` Clássico vs. `3D` Pixar — Mesma História, Dois Mundos (`9:16`, 10s @ `24 fps`)

| `2D-CLASSICO` Desenho Ilustrado (*Dois Patinhos*) | `3D-CINEMA` Pixar Pelos & Luz de Estúdio (*Dois Patinhos*) |
| :---: | :---: |
| ![Dois Patinhos 2D Clássico](assets/showcase/showcase_patinhos_2d.jpg) | ![Dois Patinhos 3D Pixar](assets/showcase/showcase_patinhos_pixar.jpg) |

Mesmos personagens (Lili de laço vermelho de bolinhas e Bento de boné azul) pulando na poça arco-íris — provando como trocar APENAS o bloco `[2. STYLE LOCK]` alterna o Meta Muse com precisão entre desenho 2D em aquarela e animação 3D estilo Pixar.

### 🎞️ Continuidade `30s` em 3 Blocos (`3 × 10s` via `resume_from_snapshot_id` — *A Luz Que Fica*)

**Live-Action Chiaroscuro (`3 × 10s = 30s`, `720×1280 @ 24 fps`):**
![A Luz Que Fica 30s Live-Action](assets/showcase/showcase_luz_realista_30s.jpg)

**3D Estilizado Pixar (`3 × 10s = 30s`, `720×1280 @ 24 fps`):**
![A Luz Que Fica 30s Pixar](assets/showcase/showcase_luz_pixar_30s.jpg)

Três gerações encadeadas de 10 segundos no Meta Muse (`SEG 1: Fotógrafo na catedral → SEG 2: Noivos sob luz dourada dos vitrais → SEG 3: Foto impressa no álbum de couro`), mantendo figurino, luz dourada e atmosfera em todos os 30 segundos nos dois estilos.

---

## 🧠 Arquitetura: Projetado para os Limites Reais do Meta Muse

Construído com o padrão **Thin Center (`SKILL.md`) + Referências Sob Demanda (`references/`) + Scripts Determinísticos (`bin/` e `motores/`)**, o `MUSE-MOTION-STUDIO` resolve na prática os 4 gargalos reais do `media.generate_video`:

```mermaid
flowchart LR
    A[1. Escolher Modo<br/>2D / 2.5D / 3D] --> B[2. Roteiro e Decupagem<br/>Blocos de 8-10s]
    B --> C[3. Prompt 6 Camadas<br/>STYLE LOCK + Motion]
    C --> D[4. Meta Muse<br/>media.generate_video<br/>resume_from_snapshot_id]
    D --> E[5. QA Visual<br/>bin/extract_frames.py]
    E --> F[6. Montagem e Master<br/>bin/stitch_and_master.py<br/>-14.0 LUFS / Reels 9:16]
```

| Limite Real do Meta Muse | Como o `MUSE-MOTION-STUDIO` Resolve |
|---|---|
| **Limite duro de ~10s por clipe** | Quebra vídeos longos em blocos de 8–10s conectados via `resume_from_snapshot_id` + concatenação limpa em `ffmpeg`. |
| **Não aceita áudio de entrada** | Gera atuação visual + som ambiente no Muse e injeta narração/diálogo PT-BR + trilha limpa na pós em **`-14.0 LUFS / -1.9 dBTP`**. |
| **Erro HTTP 400 em nomes com acento** | Impõe nomes de arquivo de referência **100% ASCII** (`ref_c01.jpg`) antes do upload. |
| **Face-lock fotográfico fraco** | Usa ficha literal fixa (copy-paste) + estilos `2D`/`2.5D`/`3D` onde a identidade visual permanece estável do começo ao fim. |

---

## 🎛️ Os 10 Modos Oficiais (`2D` · `2.5D` · `3D` · `Live-Action`)

| Eixo | Modo | Estilo Visual | Ideal Para | Motor / Referência |
|---|---|---|---|---|
| **2D** | `2D-PAPEL` | Recorte em papel Canson fosco stop-motion (`12 fps`, pinos FK rígidos, zero JibJab, zero borda branca) | Clipes musicais, personagens fofos | `references/estilos_2d_desenho_muse.md` |
| **2D** | `2D-TINTA` | Nanquim preto no papel creme (`#F4ECD8`), bonecos articulados por pinos 2D, 1 cor de destaque | Explicadores rápidos, humor, história | `motores/2d_tinta_e_pino/` |
| **2D** | `2D-VOX` | Papel kraft (`#C9A26B`), gravuras P&B, setas vermelhas e marca-texto amarelo | Curiosidades bíblicas, fatos virais, docs | `motores/2d_vox_colagem/montar_vox_biblico_9x16.py` |
| **2D** | `2D-CLASSICO` | Desenho 2D clássico ilustrado com traço limpo e fundos em aquarela (`24 fps`) | Histórias infantis, fábulas musicais | `references/estilos_2d_desenho_muse.md` |
| **2D** | `2D-PIXEL` | Pixel art 16-bit iluminada em camadas (6 famílias PixelCore + escala `--pixel-crisp`) | Loops retrô, trailers 16-bit, mundos iluminados | `references/estilos_2d_desenho_muse.md` |
| **2.5D** | `2.5D-CHIAROSCURO` | Pintura a óleo Caravaggio / Doré + parallax 3D, raios volumétricos, poeira, legenda colorida por falante, silêncio + eco | Histórias bíblicas com diálogo e mistérios sombrios | `motores/3d_cinematico_dialogo/montar_cinematico_9x16.py` |
| **2.5D** | `2.5D-CARTOON3D` | Personagens 2D planos com contorno de nanquim em mundo 3D pintado (câmera deslizante + fórmula viral 6×10s) | Shorts virais de história/ciência (55–70s) | `references/formula_viral_e_pipeline.md` |
| **3D** | `3D-CINEMA` | Animação 3D estilizada pintada (iluminação Arcane / Pixar, profundidade de campo, curvas suaves) | Curtas animados, fábulas, trailers | `references/estilos_3d_animacao_muse.md` |
| **3D** | `3D-CLAY` | Stop-motion 3D em massinha/clay e feltro artesanal (`12 fps`, iluminação macro acolhedora) | Histórias táteis e intimistas | `references/estilos_3d_animacao_muse.md` |
| **Cinema** | `REALISTA-ACAO` | Cinema live-action 35mm fotorrealista (`24 fps`, lente anamórfica, luz dourada ou chiaroscuro) | Cenas de ação, dramas, testes A/B | `references/estilos_3d_animacao_muse.md` |

---

## 📝 Exemplos Completos Prontos para Copiar no Meta Muse

### Exemplo 1 — `2.5D-CHIAROSCURO` (Segmento 1 de 3 — 10s Vertical `9:16`)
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

> **Dica para o Segmento 2 (`10–20s`):** passe o `resume_from_snapshot_id` retornado pelo Segmento 1 (sem reenviar a imagem de referência) e comece o prompt declarando continuação exata do mesmo personagem, roupa, iluminação e estilo.

### Exemplo 2 — `2D-PAPEL` (10s Vertical `9:16` Stop-Motion `12 fps`)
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

---

## ⚡ Como Usar em 30 Segundos

### 1. Importar no Meta Muse / MuseLink / Muse Portal
Adicione a URL do repositório diretamente como Skill:
```text
https://github.com/theobarros22/MUSE-MOTION-STUDIO
```
Ou cole [`SKILL.md`](SKILL.md) no chat do Muse e diga:
> *"Ative a skill `muse-motion-studio` no modo `2.5D-CHIAROSCURO` (ou `2D-PAPEL` / `2D-VOX` / `3D-CINEMA`) e crie um Reels `9:16` de 30 segundos (3 blocos de 10s) sobre [seu tema]."*

### 2. Gerador CLI de Prompts, QA Visual e Masterização Local (`ffmpeg` + Python 3.10+)
```bash
# 0. Gerar e validar prompt em 6 camadas a partir de qualquer um dos 8 modos oficiais
python bin/build_prompt.py --listar-modos
python bin/build_prompt.py \
  --modo 3D-CINEMA \
  --tema "Dois patinhos pulando em poça arco-íris" \
  --personagem "Lili com laço vermelho de bolinhas e Bento com boné azul" \
  --segmento 1/3 \
  --referencia ref_c01.jpg \
  --saida prompt_seg1.txt

# 1. Extrair frames e gerar folha de contato QA antes de aprovar
python bin/extract_frames.py ./segmentos --por-clipe 3

# 2. Concatenar blocos de 10s (24 fps nativo) + legenda SRT opcional, --pixel-crisp e ambiente do Muse (-14.0 LUFS)
python bin/stitch_and_master.py \
  --pasta ./segmentos \
  --voz narracao.wav \
  --trilha trilha.wav \
  --legenda legendas.srt \
  --manter-ambiente \
  --saida final_REELS_LEVE.mp4

# 3. Auditoria automática de QA (quadros pretos, congelamentos e loudness -14 LUFS)
python bin/qa_video.py final_REELS_LEVE.mp4 --json-out qa_report.json

# Bônus: Fábrica em lote (gera pacotes de prompts 6 camadas + plano de 6 estágios)
python bin/batch_factory.py --template > lote.json
python bin/batch_factory.py --manifesto lote.json --saida-dir ./lote_out
```

---

## 🧪 Testes

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt  # ffmpeg/ffprobe são de sistema
.venv/bin/python -m pytest -q
```

`tests/` valida nomes ASCII, prompts em 6 camadas, `STYLE LOCK`, ordenação natural, `extract_frames`, `stitch_and_master` (`24 fps` nativo + `--manter-ambiente`) e funções puras dos motores locais.

---

## 📄 Licença
[MIT License](LICENSE) — livre para uso, adaptação e contribuição.
