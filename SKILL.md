---
name: "muse-motion-studio"
description: "Super Skill oficial de animação 2D, 2.5D e 3D adaptada ao Meta Muse (media.generate_video) + motores determinísticos. | Production 2D, 2.5D & 3D animation skill for Meta Muse with 6-layer prompts, 10s resume_from_snapshot_id continuity, frame QA & -14 LUFS mastering. | 专为 Meta Muse 打造的 2D/2.5D/3D 动画超级技能：六段式提示词、10秒分段接续、抽帧质检与混音母带。"
version: "1.3.0"
author: "Theo Barros — Vollare Intelligence"
tags:
  - meta-muse
  - muse-video
  - 2d-animation
  - 2.5d-parallax
  - 3d-animation
  - motion-design
  - reels-9x16
---

# MUSE-MOTION-STUDIO — Animação 2D, 2.5D e 3D para Meta Muse

## Propósito
Criar animações **2D** (desenho, papel, colagem), **2.5D** (pintura cinematográfica com parallax de profundidade e diálogo) e **3D** (estilizado cinema / stop-motion clay) em **`9:16` (Instagram Reels / Shorts)** ou **`16:9` (YouTube)** usando o **`media.generate_video` do Meta Muse** integrado aos motores locais determinísticos (`motores/` + `bin/`).

## Constituição (5 Regras Invioláveis)
1. **Honestidade sobre o Muse:** Informe antes de gerar os limites reais (`references/limites_e_qa_muse.md`): clipe máximo ~10s, **sem entrada de áudio** (dublagem PT-BR/trilha entram na pós), face-lock fotográfico é fraco (use estilização 2D/2.5D/3D + descrição literal fixa), e o agente valida via frames extraídos.
2. **Aprovação Antes de Gerar:** Mostre roteiro/decupagem e prompts ao usuário; após aprovação, envie o prompt **exatamente como aprovado**.
3. **Proibições Visuais Absolutas (2D):** Em *Banda de Papel*, **NUNCA** colar foto realista crua sobre corpo desenhado (zero JibJab), **NUNCA** usar borda branca grossa de adesivo, e **NUNCA** deformar braços/pés elasticamente (usar cinemática rígida por pinos FK).
4. **Nomes ASCII & Zero Texto Fantasma:** Qualquer imagem de referência enviada ao Muse deve ter nome **100% ASCII** (`ref_c01.jpg`). Em todos os prompts, exija **ZERO texto/letras/marcas d'água** e **25% inferiores limpos/escurecidos** para legendas (`x 130–950, y 300–1240`).
5. **QA Obrigatório & Padrão de Áudio:** Nunca entregue sem rodar `bin/extract_frames.py` (folha de contato visual) e validar `ffmpeg -v error -i <saida.mp4> -f null -` + áudio **`-14.0 LUFS / -1.9 dBTP`**.

## Menu de Modos (`2D` · `2.5D` · `3D` · `Live-Action` — 10 Modos Oficiais)
- **2D (`references/estilos_2d_desenho_muse.md`):**
  1. `2D-PAPEL` — **Banda de Papel `9:16` (Stop-Motion 12 fps + Marionete FK)**
  2. `2D-TINTA` — **Tinta & Pino Retrô (Nanquim no Creme / Stickman Articulado)** (`motores/2d_tinta_e_pino/`)
  3. `2D-VOX` — **Colagem Editorial Vox `9:16`** (`motores/2d_vox_colagem/`)
  4. `2D-CLASSICO` — **Desenho 2D Clássico Ilustrado (Livro Infantil / Aquarela & Traço Limpo)** *(validado em "Dois Patinhos")*
  5. `2D-PIXEL` — **Pixel Art Iluminada em Camadas 16-bit** *(inspirado em PixelCore — 6 famílias + `--pixel-crisp`)*
- **2.5D (`references/estilos_3d_animacao_muse.md`):**
  6. `2.5D-CHIAROSCURO` — **Cinematográfico Chiaroscuro com Parallax 3D & Diálogo** (`motores/3d_cinematico_dialogo/`)
  7. `2.5D-CARTOON3D` — **Personagens 2D Planos em Mundo 3D Pintado com Nanquim** *(inspirado em claude-animated-shorts — fórmula viral 6×10s)*
- **3D & Cinema (`references/estilos_3d_animacao_muse.md`):**
  8. `3D-CINEMA` — **Animação 3D Estilizada Pintada (Cinema / Arcane / Pixar)** *(validado em 3×10s contínuos e ação)*
  9. `3D-CLAY` — **Animação 3D Stop-Motion Clay / Feltro Artesanal**
  10. `REALISTA-ACAO` — **Cinema Live-Action Fotorealista (Ação / Drama `24 fps`)** *(validado em perseguição no telhado e curta de 30s)*

## Fluxo de Produção (6 Etapas)
1. **Escolher Modo (`2D`, `2.5D` ou `3D`)** e carregar o `STYLE LOCK` exato da referência correspondente.
2. **Roteiro & Decupagem em Blocos ≤10s (`references/formula_viral_e_pipeline.md`):** Para shorts virais de 60s, use a fórmula medida em 6 blocos de 10s (*Hook Paradoxo → Escalada → Ruptura → Mistério → Pivô/Analogia → Payoff Irônico*) ou gere lotes inteiros via `bin/batch_factory.py`.
3. **Prompts em 6 Camadas (`references/prompt_6_camadas_muse.md` / `bin/build_prompt.py`):** Formato/Duração → Style Lock & Ficha de Personagem → Cenário/Luz → Batidas 0–10s → Câmera & Motion Design → Som Ambiente & Restrições.
4. **Gerar no Muse (`media.generate_video`):** Bloco 1 gera `snapshot_id`; blocos 2..N usam `resume_from_snapshot_id` (sem reenviar referência) para manter continuidade.
5. **QA Visual (`bin/extract_frames.py`) & QA Automático (`bin/qa_video.py`):** Extrair frames + folha de contato antes de montar e auditar quadros pretos, congelamentos e loudness após masterizar.
6. **Pós-Produção & Master (`bin/stitch_and_master.py` ou `motores/`):** Concatenar blocos preservando o **`24 fps` nativo do Muse** (`--pixel-crisp` p/ pixel art, `--legenda <arquivo.srt>` p/ legendas seguras, `--manter-ambiente` p/ som ambiente nativo) em **`-14.0 LUFS / -1.9 dBTP`** e exportar `*_REELS_LEVE.mp4` (`720×1280`, 1 passada).

## Testes
```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt  # ffmpeg/ffprobe são de sistema
.venv/bin/python -m pytest -q
```
`tests/` cobre validadores (nome ASCII, prompt 6 camadas, STYLE LOCK), ordenação natural, `extract_frames` e `stitch_and_master` (ffmpeg real, fixtures sintéticas), funções puras dos motores Vox/Cinematico e validação/render do motor Tinta. Testes do Cinematico dão skip sem `cv2`. Não commite `.venv/`.
