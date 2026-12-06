"""Extrai frames de QA de segmentos MP4 do Meta Muse e monta uma folha de contato visual.
Uso:
  python bin/extract_frames.py <video_ou_pasta> [--por-clipe 3] [--saida qa_contato.jpg]

Correções P0 (2026-12-06):
- Ordenação natural (seg2 antes de seg10), não lexicográfica.
- Validação de --por-clipe, existência de ffmpeg/ffprobe e falhas de
  ffprobe/ffmpeg com erro claro em vez de traceback cru / crash.
- Folha de contato tolera frames de tamanhos diferentes (redimensiona
  todos para o tamanho do primeiro frame válido).
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image


def _natural_key(p: Path):
    """Ordena seg1, seg2, ..., seg10 (não seg1, seg10, seg2)."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def _check_tools() -> None:
    missing = [t for t in ("ffmpeg", "ffprobe") if shutil.which(t) is None]
    if missing:
        raise RuntimeError(f"Ferramenta(s) ausente(s) no PATH: {', '.join(missing)}")


def duracao(mp4: Path) -> float:
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", str(mp4)],
            text=True,
            stderr=subprocess.STDOUT,
        ).strip()
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"ffprobe falhou em {mp4.name}: {exc.output or exc}") from exc
    except FileNotFoundError as exc:
        raise RuntimeError("ffprobe não encontrado no PATH") from exc
    try:
        return max(0.2, float(out))
    except ValueError as exc:
        raise RuntimeError(f"ffprobe retornou duração inválida para {mp4.name}: {out!r}") from exc


def extrair_frame(mp4: Path, t: float, dst: Path) -> None:
    try:
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-q:v", "2", str(dst)],
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"ffmpeg falhou ao extrair frame de {mp4.name} em {t:.2f}s") from exc
    if not dst.exists() or dst.stat().st_size == 0:
        raise RuntimeError(f"ffmpeg não gerou frame para {mp4.name} em {t:.2f}s")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("alvo", type=Path, help="Arquivo MP4 ou pasta com segmentos *.mp4")
    ap.add_argument("--por-clipe", type=int, default=3, help="Frames por segmento (padrao: 3 = inicio/meio/fim)")
    ap.add_argument("--saida", type=Path, default=None, help="Caminho da folha de contato JPG")
    args = ap.parse_args(argv)

    if args.por_clipe < 1:
        print("--por-clipe deve ser >= 1.", file=sys.stderr)
        return 2
    if not args.alvo.exists():
        print(f"Alvo não encontrado: {args.alvo}", file=sys.stderr)
        return 2
    try:
        _check_tools()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    clips = [args.alvo] if args.alvo.is_file() else sorted(args.alvo.glob("*.mp4"), key=_natural_key)
    if not clips:
        print("Nenhum MP4 encontrado.", file=sys.stderr)
        return 1

    base_dir = args.alvo.parent if args.alvo.is_file() else args.alvo
    qa_dir = base_dir / "_qa_frames"
    qa_dir.mkdir(parents=True, exist_ok=True)
    frames: list[Path] = []

    for clip in clips:
        try:
            d = duracao(clip)
        except RuntimeError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        n = max(1, args.por_clipe)
        pontos = [d * (i + 0.5) / n for i in range(n)] if n > 1 else [d * 0.5]
        for idx, ts in enumerate(pontos, 1):
            out_jpg = qa_dir / f"{clip.stem}_f{idx:02d}.jpg"
            try:
                extrair_frame(clip, min(d - 0.1, max(0.05, ts)), out_jpg)
            except RuntimeError as exc:
                print(str(exc), file=sys.stderr)
                return 1
            frames.append(out_jpg)
        print(f"QA_FRAMES {clip.name}: {d:.2f}s -> {len(pontos)} frames")

    cols = min(5, len(frames))
    rows = (len(frames) + cols - 1) // cols
    try:
        first = Image.open(frames[0])
    except Exception as exc:
        print(f"Não foi possível abrir o primeiro frame {frames[0]}: {exc}", file=sys.stderr)
        return 1
    tw = 270
    th = int(round(tw * first.height / max(1, first.width)))
    first.close()
    sheet = Image.new("RGB", (tw * cols, th * rows), (18, 18, 18))
    for i, fp in enumerate(frames):
        try:
            with Image.open(fp) as im:
                im = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
                r, c = divmod(i, cols)
                sheet.paste(im, (c * tw, r * th))
        except Exception as exc:
            print(f"Aviso: ignorando frame corrompido {fp}: {exc}", file=sys.stderr)
            continue

    out_sheet = args.saida or (base_dir / "qa_folha_contato.jpg")
    sheet.save(out_sheet, quality=92)
    print(f"QA_CONTATO_OK: {out_sheet} ({len(frames)} frames)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
