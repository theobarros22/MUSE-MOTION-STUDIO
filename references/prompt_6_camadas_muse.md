# Template de Prompt em 6 Camadas para Meta Muse (`media.generate_video`)

> Baseado nos testes práticos do `masonmosen/muse-video-prompt-skill`, `LuoJiangYong/muse-video-skill` e na gramática de movimento do `LottieFiles/motion-design-skill` + `remotion-dev/skills`.
> **Regra de ouro:** Escreva os prompts finais em **inglês claro e físico** (o motor de vídeo do Muse segue instruções espaciais/ópticas com muito mais precisão em inglês), mantendo o roteiro/narração e a conversa com o Theo em **português do Brasil**.

---

## Estrutura Obrigatória das 6 Camadas

```text
[1. FORMAT & DURATION]
10-second vertical 9:16 video (or 16:9 widescreen). [Resumo de 1 frase da cena].

[2. STYLE LOCK & IDENTITY]
[Cole aqui o STYLE LOCK escolhido de `references/estilos_2d_desenho_muse.md` (modos 2D) ou `references/estilos_3d_animacao_muse.md` (modos 2.5D/3D) — NUNCA altere uma palavra entre segmentos do mesmo vídeo].
Character / Subject (copy verbatim across all segments): [idade, silhueta, cabelo, roupa exata com cor/tecido, objeto na mão].

[3. SETTING & LIGHTING]
[Localização exata, hora do dia, atmosfera, direção da luz principal, luz de recorte/rim-light, elementos de profundidade em 1º plano e fundo].

[4. TIMED ACTION BEATS (0-10s)]
0-3s: [Estado inicial + movimento de abertura claro].
3-7s: [Ação principal / virada dramática / gesto físico específico].
7-10s: [Acomodação suave (ease-out settle) deixando quadro limpo para transição].

[5. CAMERA & MOTION LANGUAGE]
[Lente/enquadramento: close-up / medium shot / wide establishing] + [Movimento único e intencional: slow push-in / subtle orbital drift / locked-off tripod / slow crane up] + [Profundidade de campo e física real de tecido/poeira/luz]. Avoid erratic whip-pans or unrequested camera shake.

[6. AMBIENT SOUND & STRICT CONSTRAINTS]
Ambient sound cue: [ex.: soft desert wind, crackling torchlight, distant thunder — sem música com letra].
STRICT CONSTRAINTS: Keep bottom 25% darker/uncluttered for subtitles. Strictly NO text, NO letters, NO numbers, NO watermarks, NO face morphing, NO extra fingers, NO abrupt scene jump.
```

---

## Vocabulário de Motion Design que o Muse Obedece Bem
| Efeito desejado | Como descrever para o Muse |
|---|---|
| Entrada suave (ease-out) | `glides smoothly into frame and settles gently without bouncing` |
| Impacto dramático | `sudden dramatic pause followed by a sharp burst of golden light` |
| Paralaxe 3D | `slow lateral camera drift revealing parallax depth between foreground stones and distant mountain` |
| Foco cinematográfico | `shallow depth of field with smooth rack focus from foreground hand to background silhouette` |
| Stop-motion 12 fps | `tactile handcrafted 12fps stop-motion cadence with subtle paper micro-jitter` |
| Corte contínuo (match-cut) | `ends on a centered silhouette holding still for 1 second to bridge cleanly into the next shot` |

---

## Variantes Prontas

### A) Vídeo Multi-Segmento (>10s)
- No **Segmento 1**: gere normalmente e anote o `snapshot_id`.
- Nos **Segmentos 2..N**: comece o prompt com:
  > `Continuation segment N of a multi-part film. Seamlessly continue from the previous shot with the EXACT same character, clothing, lighting, color palette, and art style.`
- Passe `resume_from_snapshot_id` do segmento anterior e **não reenvie** a imagem de referência.

### B) POV Primeira Pessoa (Forte)
- Comece com restrição explícita em bloco próprio:
  > `STRICT FIRST-PERSON POV: The camera IS the protagonist's eyes. The protagonist's face, head, and shoulders NEVER enter the frame; only hands or forearms may briefly enter from the bottom edge.`

### C) Diálogo Dramático (Estilo *Ele chorou*)
- Como o Muse **não aceita áudio de entrada**, gere a atuação visual silenciosa/expressiva (olhar firme, respiração, gesto de mão, luz entrando no rosto, sem close extremo de boca falando) e sincronize a **dublagem PT-BR ElevenLabs** + **legendas coloridas por personagem** na etapa de pós (`bin/stitch_and_master.py`).
