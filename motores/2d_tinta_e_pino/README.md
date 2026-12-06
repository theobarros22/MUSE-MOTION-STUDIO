# Modo **Vollare Tinta & Pino** — Motor `desenho_tinta_retro` (100% em Código)

Modo oficial do Super Motor Vollare para gerar folhas de design, imagens avulsas, folhas de contato e curtas animados em estilo desenho antigo feito à mão com tinta e marionetes articuladas com pinos de latão — 100% em Python + SVG (polígonos preenchidos Catmull-Rom, sem `<stroke>`) + `resvg_py` (2x) + Pillow/numpy + `ffmpeg`. Skill associada: `super_motor/skills_do_theo/desenho-tinta-retro/`.

## Uso rápido
```powershell
# 1. Folha de design (paleta, elenco com 5+ expressões, adereços, cenários)
py -3.13 super_motor/motores/desenho_tinta_retro/motor/render.py super_motor/motores/desenho_tinta_retro/projetos/teste_10s --folha-design

# 2. Folha de contato + Frame 0 capa (pré-verificação visual obrigatória)
py -3.13 super_motor/motores/desenho_tinta_retro/motor/render.py super_motor/motores/desenho_tinta_retro/projetos/teste_10s --prova

# 3. Renderização final (1 MP4 por tomada CRF 17 -> concat -c copy -> mux de SFX reais)
py -3.13 super_motor/motores/desenho_tinta_retro/motor/render.py super_motor/motores/desenho_tinta_retro/projetos/teste_10s --render
```
