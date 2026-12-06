# Fórmula Viral de 60s, Planejamento PixelCore & Fábrica em Lote

Guia operacional que incorpora as melhores práticas medidas de 3 referências open-source (MIT) diretamente no fluxo do **MUSE-MOTION-STUDIO**:
- `mromidev/claude-animated-shorts` (fórmula de roteiro viral medida em 20 shorts + QA automático de quadros pretos/congelados)
- `harry0703/MoneyPrinterTurbo` (fábrica em lote em 6 estágios + legendas SRT na zona segura)
- `xikhar/pixelcore` (composição por 6 famílias + escala `nearest-neighbor` pixel-nítida)

---

## 1. Fórmula Viral de Roteiro (`6 × 10s = 60s` no Meta Muse)
Cadência de narração medida em shorts de alta retenção: **~3,7 palavras/segundo** (zero introdução, zero "oi pessoal", voz começa no frame 1–4):

| Segmento Muse | Tempo | Papel Narrativo | Regra Prática |
|---|---|---|---|
| **Seg 1** | `0–10s` | **Hook Paradoxo + Cenário** | Afirmação absurda/verdadeira na 1ª frase (10–16 palavras) + contexto concreto (ano, lugar, número). |
| **Seg 2** | `10–20s` | **Escalada 1** | Ação física crescendo; alguém duvida ou ri; primeiro contraste visual. |
| **Seg 3** | `20–30s` | **Escalada 2 + Ruptura** | O momento em que algo quebra/acontece (impacto visual claro). |
| **Seg 4** | `30–40s` | **Batida de Mistério** | Pergunta direta ("Espera... como isso aconteceu?") mudando a iluminação (ex.: dia → azul noturno). |
| **Seg 5** | `40–50s` | **Pivô ("Veja bem...") + Analogia** | Explicação da causa real usando uma analogia cotidiana visual (ex.: criança no balanço). |
| **Seg 6** | `50–60s` | **Consequência + Payoff Irônico** | A regra que isso criou + fechamento com callback na última palavra (sem CTA longo). |

---

## 2. Regra de Ouro para `2D-PIXEL` (6 Famílias PixelCore)
Antes de escrever o prompt ou montar cenas pixel art, defina em 1 linha cada família:
1. **PLANE:** 3–5 planos de profundidade (céu, fundo distante com névoa, plano principal, primeiro plano escuro 10–20%).
2. **SHAPE:** silhuetas grandes legíveis em 1× (nada de micro-detalhes soltos).
3. **FORM:** direção de cada superfície (plano, cilíndrico, relevo).
4. **MATERIAL:** rampa de cor + unidade repetitiva (tijolo, folhagem, água refletiva).
5. **LIGHT:** luz principal (key) + lâmpadas locais + sombras de contato + raios volumétricos.
6. **MOTION:** movimento em pixels inteiros e ciclos limpos (nunca ruído aleatório por quadro).

Na montagem final, use sempre **`--pixel-crisp`** no `bin/stitch_and_master.py` para manter a escala `nearest-neighbor` 100% nítida!

---

## 3. Fábrica em Lote (`bin/batch_factory.py`) + QA Automático (`bin/qa_video.py`)
```bash
# 1. Gerar modelo de manifesto JSON
python bin/batch_factory.py --template > meu_lote.json

# 2. Gerar todos os prompts 6 camadas + pipeline_plan.json do lote
python bin/batch_factory.py --manifesto meu_lote.json --saida-dir ./lote_out

# 3. Após gerar os MP4 no Muse, concatenar + legendas SRT + -14 LUFS
python bin/stitch_and_master.py --pasta ./lote_out/v01 --voz voz.wav --legenda legendas.srt --manter-ambiente --saida final.mp4

# 4. Auditar quadros pretos, trechos congelados e loudness antes de publicar
python bin/qa_video.py final.mp4 --json-out qa_report.json
```
