"""Gerador e validador CLI de prompts em 6 camadas para o Meta Muse (media.generate_video).

Carrega o STYLE LOCK oficial direto de `references/estilos_2d_desenho_muse.md` e
`references/estilos_3d_animacao_muse.md`, monta um prompt pronto para copiar no
Meta Muse (suportando blocos encadeados `resume_from_snapshot_id`) e valida
automaticamente via `bin/validacao.py`.

Exemplos:
  python bin/build_prompt.py --listar-modos
  python bin/build_prompt.py --modo 3D-CINEMA --tema "Dois patinhos na poça arco-íris" --personagem "Lili com laço vermelho e Bento com boné azul"
  python bin/build_prompt.py --modo 2.5D-CHIAROSCURO --tema "Confronto no deserto" --segmento 2/3 --referencia ref_c01.jpg
  python bin/build_prompt.py --validar meu_prompt.txt
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from validacao import eh_nome_referencia_ascii, style_lock_presente, validar_prompt_6_camadas

_MODO_HEADER_RE = re.compile(r"^##\s+\d+\.\s+`([A-Z0-9._-]+)`\s+[—-]\s+(.+)$")
_CAMERA_PADRAO: dict[str, str] = {
    "2D-PAPEL": "Locked-off static front camera (tripod), authentic 12fps stop-motion cadence with tiny 0.35px handmade paper micro-jitter.",
    "2D-TINTA": "Clean locked-off 2D staging with subtle punch-in on comedic beat, snappy 12-15fps timing.",
    "2D-VOX": "Smooth editorial camera pan and tactile paper-slide reveal across the kraft collage board.",
    "2D-CLASSICO": "Gentle follow pan at smooth 24fps with classic hand-drawn anticipation and settle.",
    "2D-PIXEL": "Crisp whole-pixel horizontal or vertical parallax scroll across depth planes with steady pixel-locked timing.",
    "2.5D-CHIAROSCURO": "Medium-wide shot transitioning via slow deliberate push-in (no handheld shake), revealing 3D parallax depth.",
    "2.5D-CARTOON3D": "Continuous smooth ease-out gliding camera with subtle creeping push-in on holds and 4-degree dynamic tilt on impact.",
    "3D-CINEMA": "Slow orbital push-in from medium shot to expressive close-up with smooth shallow depth-of-field rack focus.",
    "3D-CLAY": "Intimate macro miniature dolly push-in at charming 12fps stop-motion cadence.",
    "REALISTA-ACAO": "Dynamic yet physically grounded gimbal tracking shot at native 24fps with cinematic anamorphic lens depth.",
}


def carregar_style_locks(repo_root: Path = REPO_ROOT) -> dict[str, dict[str, str]]:
    """Lê os modos oficiais e seus STYLE LOCKs direto de `references/`."""
    modos: dict[str, dict[str, str]] = {}
    arquivos = [
        repo_root / "references" / "estilos_2d_desenho_muse.md",
        repo_root / "references" / "estilos_3d_animacao_muse.md",
    ]
    for arq in arquivos:
        if not arq.is_file():
            continue
        modo_atual: str | None = None
        titulo_atual = ""
        for linha in arq.read_text(encoding="utf-8").splitlines():
            m = _MODO_HEADER_RE.match(linha.strip())
            if m:
                modo_atual = m.group(1).strip()
                titulo_atual = m.group(2).strip()
                continue
            if modo_atual and linha.strip().startswith("> `") and linha.strip().endswith("`"):
                lock = linha.strip()[3:-1].strip()
                if modo_atual not in modos:
                    modos[modo_atual] = {"titulo": titulo_atual, "style_lock": lock, "fonte": arq.name}
    return modos


def parse_segmento(valor: str) -> tuple[int, int]:
    """Valida '1/3' ou '2/3' e retorna (indice, total)."""
    m = re.match(r"^(\d+)/(\d+)$", valor.strip())
    if not m:
        raise ValueError(f"--segmento inválido: {valor!r} (esperado formato '1/3')")
    idx, total = int(m.group(1)), int(m.group(2))
    if idx < 1 or total < 1 or idx > total:
        raise ValueError(f"--segmento fora do intervalo: {valor!r}")
    return idx, total


def montar_prompt(
    *,
    modo: str,
    style_lock: str,
    tema: str,
    personagem: str,
    cenario: str | None = None,
    batida_1: str | None = None,
    batida_2: str | None = None,
    batida_3: str | None = None,
    camera: str | None = None,
    som: str | None = None,
    formato: str = "9:16",
    duracao: int = 10,
    segmento: tuple[int, int] = (1, 1),
) -> str:
    """Monta um prompt completo em 6 camadas validado para o Meta Muse."""
    seg_idx, seg_total = segmento
    orientacao = "vertical 9:16" if formato == "9:16" else "widescreen 16:9"
    prefixo_cont = ""
    if seg_idx > 1:
        prefixo_cont = (
            f"Continuation segment {seg_idx} of {seg_total} (via resume_from_snapshot_id, do NOT re-upload reference image). "
            f"Seamlessly continue from the previous shot with the EXACT same character, outfit, lighting, and visual style.\n"
        )
    cenario_txt = cenario or f"Cohesive atmospheric environment supporting '{tema}', clear focal separation and balanced depth."
    b1 = batida_1 or f"Establishing motion: {personagem} enters the beat with clear silhouette and physical anticipation."
    b2 = batida_2 or f"Core action climax of '{tema}' with expressive acting, clean arcs, and zero abrupt morphing."
    b3 = batida_3 or "Controlled ease-out settle holding a clean, stable end pose ready for seamless transition."
    cam_txt = camera or _CAMERA_PADRAO.get(modo, "Slow deliberate cinematic camera movement at native 24fps, zero artificial jitter.")
    som_txt = som or "Natural atmospheric room tone and subtle foley matching the on-screen action."

    return (
        f"[1. FORMAT & DURATION]\n"
        f"{prefixo_cont}"
        f"{duracao}-second {orientacao} video at native 24fps. {tema.strip()}\n\n"
        f"[2. STYLE LOCK & IDENTITY]\n"
        f"{style_lock.strip()}\n"
        f"Character (verbatim across all segments): {personagem.strip()}\n\n"
        f"[3. SETTING & LIGHTING]\n"
        f"{cenario_txt.strip()}\n\n"
        f"[4. TIMED ACTION BEATS (0-{duracao}s)]\n"
        f"0-3s: {b1.strip()}\n"
        f"3-7s: {b2.strip()}\n"
        f"7-10s: {b3.strip()}\n\n"
        f"[5. CAMERA & MOTION LANGUAGE]\n"
        f"{cam_txt.strip()}\n\n"
        f"[6. AMBIENT SOUND & STRICT CONSTRAINTS]\n"
        f"Ambient sound cue: {som_txt.strip()}\n"
        f"STRICT CONSTRAINTS: Keep bottom 25% darker and uncluttered for subtitles. "
        f"Strictly NO text, NO letters, NO numbers, NO watermarks, NO face morphing, NO extra fingers.\n"
    )


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Construtor e validador de prompts 6 camadas para Meta Muse.")
    ap.add_argument("--listar-modos", action="store_true", help="Lista os 8 modos oficiais e sai")
    ap.add_argument("--validar", type=Path, default=None, help="Valida um arquivo .txt de prompt 6 camadas")
    ap.add_argument("--modo", type=str, default=None, help="Modo oficial (ex.: 2D-PAPEL, 2D-CLASSICO, 2.5D-CHIAROSCURO, 3D-CINEMA, REALISTA-ACAO)")
    ap.add_argument("--tema", type=str, default=None, help="Premissa curta da cena")
    ap.add_argument("--personagem", type=str, default="Expressive lead character with consistent wardrobe and silhouette", help="Ficha literal do personagem")
    ap.add_argument("--cenario", type=str, default=None, help="Cenário e iluminação")
    ap.add_argument("--batida-1", type=str, default=None, help="Ação 0-3s")
    ap.add_argument("--batida-2", type=str, default=None, help="Ação 3-7s")
    ap.add_argument("--batida-3", type=str, default=None, help="Ação 7-10s")
    ap.add_argument("--camera", type=str, default=None, help="Movimento de câmera e linguagem de motion")
    ap.add_argument("--som", type=str, default=None, help="Pista de som ambiente")
    ap.add_argument("--formato", choices=["9:16", "16:9"], default="9:16")
    ap.add_argument("--duracao", type=int, default=10, help="Duração em segundos (4 a 10s, limite real do Muse)")
    ap.add_argument("--segmento", type=str, default="1/1", help="Posição na sequência (ex.: 1/3, 2/3, 3/3)")
    ap.add_argument("--referencia", type=str, default=None, help="Nome da imagem de referência (validado como 100% ASCII)")
    ap.add_argument("--saida", type=Path, default=None, help="Opcional: grava o prompt gerado em arquivo .txt")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    modos = carregar_style_locks()

    if args.listar_modos:
        for codigo, info in modos.items():
            print(f"{codigo:<18} | {info['titulo']} ({info['fonte']})")
        return 0

    if args.validar is not None:
        if not args.validar.is_file():
            print(f"Arquivo não encontrado: {args.validar}", file=sys.stderr)
            return 2
        texto = args.validar.read_text(encoding="utf-8")
        erros = validar_prompt_6_camadas(texto)
        if erros:
            for e in erros:
                print(f"ERRO: {e}", file=sys.stderr)
            return 1
        print(f"PROMPT_OK: {args.validar}")
        return 0

    if not args.modo or not args.tema:
        print("Informe --modo e --tema (ou use --listar-modos / --validar <arquivo>).", file=sys.stderr)
        return 2

    modo_key = args.modo.strip().upper()
    if modo_key not in modos:
        print(f"Modo desconhecido: {args.modo!r}. Disponíveis: {', '.join(modos)}", file=sys.stderr)
        return 2

    if not 4 <= args.duracao <= 10:
        print(f"--duracao deve estar entre 4 e 10 segundos (limite real do Muse): {args.duracao}", file=sys.stderr)
        return 2

    try:
        seg = parse_segmento(args.segmento)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.referencia is not None and not eh_nome_referencia_ascii(args.referencia):
        print(
            f"--referencia inválida para o Meta Muse (precisa ser 100% ASCII sem espaços/acentos, ex. ref_c01.jpg): {args.referencia!r}",
            file=sys.stderr,
        )
        return 2

    lock = modos[modo_key]["style_lock"]
    prompt = montar_prompt(
        modo=modo_key,
        style_lock=lock,
        tema=args.tema,
        personagem=args.personagem,
        cenario=args.cenario,
        batida_1=args.batida_1,
        batida_2=args.batida_2,
        batida_3=args.batida_3,
        camera=args.camera,
        som=args.som,
        formato=args.formato,
        duracao=args.duracao,
        segmento=seg,
    )

    erros = validar_prompt_6_camadas(prompt)
    if erros or not style_lock_presente(prompt, lock):
        print(f"Falha interna de validação: {erros}", file=sys.stderr)
        return 1

    if args.saida is not None:
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        args.saida.write_text(prompt, encoding="utf-8")
        print(f"PROMPT_SALVO: {args.saida} ({modo_key}, segmento {seg[0]}/{seg[1]})")
    else:
        print(prompt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
