"""Extrai frames de QA de segmentos MP4 do Meta Muse e monta uma folha de contato visual.
Uso:
  python bin/extract_frames.py <video_ou_pasta> [--por-clipe 3] [--saida qa_contato.jpg]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from PIL import Image


def duracao(mp4: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", str(mp4)],
        text=True,
    ).strip()
    return max(0.2, float(out))


def extrair_frame(mp4: Path, t: float, dst: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-q:v", "2", str(dst)],
        check=True,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("alvo", type=Path, help="Arquivo MP4 ou pasta com segmentos *.mp4")
    ap.add_argument("--por-clipe", type=int, default=3, help="Frames por segmento (padrao: 3 = inicio/meio/fim)")
    ap.add_argument("--saida", type=Path, default=None, help="Caminho da folha de contato JPG")
    args = ap.parse_args()

    clips = [args.alvo] if args.alvo.is_file() else sorted(args.alvo.glob("*.mp4"))
    if not clips:
        print("Nenhum MP4 encontrado.", file=sys.stderr)
        return 1

    base_dir = args.alvo.parent if args.alvo.is_file() else args.alvo
    qa_dir = base_dir / "_qa_frames"
    qa_dir.mkdir(parents=True, exist_ok=True)
    frames: list[Path] = []

    for clip in clips:
        d = duracao(clip)
        n = max(1, args.por_clipe)
        pontos = [d * (i + 0.5) / n for i in range(n)] if n > 1 else [d * 0.5]
        for idx, ts in enumerate(pontos, 1):
            out_jpg = qa_dir / f"{clip.stem}_f{idx:02d}.jpg"
            extrair_frame(clip, min(d - 0.1, max(0.05, ts)), out_jpg)
            frames.append(out_jpg)
        print(f"QA_FRAMES {clip.name}: {d:.2f}s -> {len(pontos)} frames")

    cols = min(5, len(frames))
    rows = (len(frames) + cols - 1) // cols
    first = Image.open(frames[0])
    tw = 270
    th = int(round(tw * first.height / max(1, first.width)))
    sheet = Image.new("RGB", (tw * cols, th * rows), (18, 18, 18))
    for i, fp in enumerate(frames):
        im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        sheet.paste(im, (c * tw, r * th))
        im.close()

    out_sheet = args.saida or (base_dir / "qa_folha_contato.jpg")
    sheet.save(out_sheet, quality=92)
    print(f"QA_CONTATO_OK: {out_sheet} ({len(frames)} frames)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
