# Limites Técnicos do Meta Muse, Protocolo de QA e Padrão de Áudio Vollare

## 1. Limites Reais do `media.generate_video` (Nunca Ocultar do Usuário)
- **Telemetria verificada em 10 vídeos reais gerados no Meta Muse (`ffprobe`):** saída nativa em **`720×1280` (`9:16`)**, **`24 fps`** exatos (`24/1`), **`10.0s`** exatos por chamada, codec H.264 + AAC com áudio ambiente nativo. Por isso `bin/stitch_and_master.py` usa **`--fps 24` por padrão** (evita trepidação de pulldown 24→30) e oferece **`--manter-ambiente`** para preservar o som ambiente nativo do Muse por baixo da narração PT-BR.
1. **Duração rígida (~10s por chamada):** Não peça 30s num único prompt — o modelo comprime tudo em 10s e estraga o ritmo. Divida em blocos de 8–10s + `resume_from_snapshot_id` + concatenação em `ffmpeg`. *(Validado em produção com 3×10s = 30s contínuos em "A Luz Que Fica" — tanto em Live-Action quanto em 3D Pixar.)*
2. **Sem entrada de áudio:** O Muse não aceita MP3/WAV na entrada. Ele gera som ambiente opcional por texto. **Toda narração PT-BR, vozes de personagens (ElevenLabs) e trilha limpa Artlist entram na pós-produção (`bin/stitch_and_master.py`).**
3. **Nomes de arquivo ASCII obrigatórios:** Ao enviar imagem de referência, use apenas `a-z`, `0-9`, `_` e `-` (ex.: `ref_c01.jpg`). Acentos ou espaços geram **HTTP 400** no upload.
4. **Consistência de rosto (face-lock):** O Muse não garante 100% de fidelidade facial em fotos realistas. Contorne com:
   - Estilos ilustrados/pintura chiaroscuro/colagem/papercraft (onde a identidade é muito mais estável);
   - Descrição literal **idêntica** (copy-paste) do personagem em todos os segmentos;
   - Ângulos 3/4, silhuetas e `resume_from_snapshot_id`.
5. **Cegueira de áudio/movimento do agente:** O agente avalia frames estáticos (`extract_frames.py`), mas **não assiste ao vídeo em tempo real nem ouve o áudio**. Sempre informe ao usuário quais itens exigem revisão final (sincronia de voz, fluidez de movimento fino).

---

## 2. Protocolo de QA Visual em 4 Níveis (Obrigatório Antes de Entregar)
Rode `python bin/extract_frames.py <pasta_do_projeto>` e inspecione a folha de contato gerada:
- **Checklist por segmento:**
  - [ ] Sem texto fantasma, letras rabiscadas ou marca d'água;
  - [ ] Proporção e enquadramento corretos (`9:16` ou `16:9`) com zona inferior (25%) limpa para legendas;
  - [ ] Sem rosto derretido, mãos com 7 dedos, objetos fundidos ou "cabeça de ovo";
  - [ ] Continuidade de paleta, luz e figurino nas emendas (`±1s` entre segmentos).
- **Veredito obrigatório:**
  1. `APROVADO` — pronto para entrega/agendamento no TVLAbs.
  2. `AJUSTE LEVE` — aprovado visualmente, apenas ajuste de corte/áudio na pós.
  3. `REFAZER SEGMENTO N` — apenas 1 bloco falhou; regenere só ele sem refazer o filme todo.
  4. `REPROVAR` — quebra grave de estilo/continuidade; revisar prompt antes de regenerar.

---

## 3. Padrão de Áudio & Exportação Vollare (Pós-Produção)
- **Loudness:** `-14.0 LUFS` (±0.5) e **True Peak ≤ `-1.5 dBTP`** (aplicar alvo `-1.9 dBTP` antes do encode AAC para absorver overshoot do codec).
- **Trilha musical:** somente trilhas 100% limpas (sem voz/marca d'água Artlist).
- **Formato padrão Reels/Instagram (decisão aprovada pelo Theo):**
  - 1 passada leve: **`720×1280`, H.264 `yuv420p`, `CRF 24`, `maxrate 1800k`, `movflags +faststart`** (~12–25 MB por vídeo de 1–2 min).
  - Validar sempre `ffmpeg -v error -i <saida.mp4> -f null -` → exit code `0`.
- **Disco obrigatório:** salvar tudo em **`L:\`** (nunca gravar projetos/renders pesados em `C:\`).
