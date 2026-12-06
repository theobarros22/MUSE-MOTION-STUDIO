<div align="center">

# 🎬 MUSE-MOTION-STUDIO

**Super Skill + Motores de Animação `2D`, `2.5D` e `3D` adaptados ao Meta Muse (`media.generate_video`)**

`2D Desenho & Papel` · `2.5D Parallax Chiaroscuro` · `3D Estilizado & Clay` · `Blocos de 10s + resume_from_snapshot_id` · `QA Visual + -14 LUFS`

Criado por **Theo Barros — Vollare Intelligence**

</div>

---

## 🖼️ Vitrine Real dos Estilos Produzidos

### 🎨 Eixo `2D` — Colagem Editorial Vox `9:16`, Desenho & Personagens

| Colagem Editorial Vox `9:16` (10 cenas) | Capa Editorial `9:16` | Folha de Personagens 2D |
| :---: | :---: | :---: |
| ![Colagem Vox 9:16](assets/showcase/showcase_2d_vox_colagem.jpg) | ![Capa Vox 9:16](assets/showcase/showcase_2d_vox_capa.jpg) | ![Personagens 2D](assets/showcase/showcase_2d_personagens.webp) |

### 🎞️ Eixo `2.5D` — Pintura Sacra Chiaroscuro + Parallax 3D + Diálogo com Personagens

| Diálogo Dramático (*A Tentação no Deserto*) | Sombrio Épico (*A Crucificação*) | Clímax Emocional (*Ele chorou*) |
| :---: | :---: | :---: |
| ![Chiaroscuro 2.5D Diálogo](assets/showcase/showcase_25d_chiaroscuro_dialogo.jpg) | ![Chiaroscuro 2.5D Épico](assets/showcase/showcase_25d_sombrio_epico.jpg) | ![Cena Lázaro 2.5D](assets/showcase/showcase_25d_lazaro.webp) |

---

## 🚀 O que torna o `MUSE-MOTION-STUDIO` diferente?

Projetado com a arquitetura **Thin Center + Lazy References + Deterministic Scripts** (compatível com **Meta Muse / Muse Spark / MuseLink / Muse Portal / Antigravity**), ele resolve na prática as 4 limitações reais do `media.generate_video`:

1. **Limite de 10s por clipe:** decupa vídeos longos em blocos de 8–10s com **`resume_from_snapshot_id`** e concatena sem travamento em `bin/stitch_and_master.py`.
2. **Sem entrada de áudio no Muse:** gera atuação visual + som ambiente no Muse e injeta narração/diálogo PT-BR + trilha limpa na pós-produção em **`-14.0 LUFS / -1.9 dBTP`**.
3. **Erro HTTP 400 em nomes com acento:** impõe nomes de arquivo de referência **100% ASCII**.
4. **Consistência visual:** combina `STYLE LOCK` literal fixo entre blocos com nossos **6 presets 2D, 2.5D e 3D** onde a identidade visual se mantém estável do primeiro ao último segundo.

---

## 📦 Estrutura do Repositório

```text
MUSE-MOTION-STUDIO/
├── SKILL.md                                # Núcleo da Super Skill para Meta Muse / Antigravity
├── references/
│   ├── estilos_2d_desenho_muse.md          # Presets 2D: Banda de Papel 12fps, Tinta & Pino, Colagem Vox
│   ├── estilos_3d_animacao_muse.md         # Presets 2.5D (Chiaroscuro) e 3D (Cinema Estilizado & Clay)
│   ├── prompt_6_camadas_muse.md            # Template 6 camadas + vocabulário de motion design
│   └── limites_e_qa_muse.md                # Limites técnicos do Muse, QA em 4 níveis e padrão -14 LUFS
├── bin/
│   ├── extract_frames.py                   # Extrai frames de cada segmento e gera folha de contato QA
│   └── stitch_and_master.py                # Concatena clipes de 10s + mix -14 LUFS + exporta REELS_LEVE.mp4
├── motores/
│   ├── 2d_tinta_e_pino/                    # Motor 2D de nanquim articulado por pinos (100% código)
│   ├── 2d_vox_colagem/                     # Motor 2D de Colagem Editorial Vox 9:16
│   └── 3d_cinematico_dialogo/              # Motor 2.5D/3D Chiaroscuro com parallax, diálogo, silêncio e eco
└── assets/showcase/                        # Galeria real de exemplos produzidos
```

---

## ⚡ Como usar no Meta Muse (30 segundos)

### Opção 1 — Importar direto pela URL do GitHub (Muse / MuseLink / Muse Portal)
Adicione a URL deste repositório como skill no seu ambiente Muse:
```text
https://github.com/theobarros22/MUSE-MOTION-STUDIO
```

### Opção 2 — Usar direto no chat do Meta Muse / Muse Spark
1. Copie o conteúdo de [`SKILL.md`](SKILL.md) e o preset desejado (`2D`, `2.5D` ou `3D`) da pasta [`references/`](references/);
2. Cole no chat do Muse e envie:
   > *"Ative a skill `muse-motion-studio` no modo `2.5D-CHIAROSCURO` (ou `2D-PAPEL` / `2D-VOX` / `3D-CINEMA`) e crie um Reels `9:16` de 30 segundos (3 blocos de 10s) sobre [seu tema]."*

### Pós-produção local (QA + Áudio `-14 LUFS`)
```bash
# 1. Gerar folha de contato QA antes de aprovar
python bin/extract_frames.py ./meus_segmentos --por-clipe 3

# 2. Concatenar segmentos + mixar narração PT-BR e trilha limpa (-14.0 LUFS)
python bin/stitch_and_master.py --pasta ./meus_segmentos --voz narracao.wav --trilha trilha.wav --saida final_REELS_LEVE.mp4
```

---

## 📄 Licença
MIT — sinta-se livre para usar, adaptar e contribuir.
