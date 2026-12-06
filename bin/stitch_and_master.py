"""Concatena segmentos MP4 do Meta Muse, mixa narracao PT-BR + trilha limpa (-14 LUFS) e exporta REELS_LEVE.mp4.
Uso:
  python bin/stitch_and_master.py --pasta <pasta_segs> --saida <final_REELS_LEVE.mp4> [--voz narracao.wav] [--trilha musica.wav]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta", required=True, type=Path, help="Pasta contendo seg1.mp4, seg2.mp4...")
    ap.add_argument("--saida", required=True, type=Path, help="Arquivo MP4 final (preferencialmente no disco L:)")
    ap.add_argument("--voz", type=Path, default=None, help="Audio de narracao/dialogo PT-BR opcional")
    ap.add_argument("--trilha", type=Path, default=None, help="Trilha musical limpa opcional (sem marca d'agua)")
    ap.add_argument("--vol-trilha", type=float, default=0.14)
    ap.add_argument("--resolucao", default="720:1280", help="Resolucao final (720:1280 p/ Reels leve ou 1080:1920)")
    args = ap.parse_args()

    segs = sorted(p for p in args.pasta.glob("*.mp4") if "full" not in p.stem.lower() and "final" not in p.stem.lower())
    if not segs:
        print("Nenhum segmento MP4 encontrado.", file=sys.stderr)
        return 1

    lista = args.pasta / "_concat_list.txt"
    lista.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in segs) + "\n", encoding="utf-8")

    # 1. Concatena e normaliza geometria/fps para evitar travamento entre segmentos do Muse
    vid_concat = args.pasta / "_video_concat.mp4"
    w, h = args.resolucao.split(":")
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
        "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "1800k", "-bufsize", "3600k",
        "-an", str(vid_concat),
    ], check=True)

    # 2. Audio: se tiver voz/trilha PT-BR externa, mixa e normaliza para -14 LUFS / -1.9 dBTP; senao mantem audio do Muse normalizado
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    if args.voz or args.trilha:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(vid_concat)]
        flt = []
        idx = 1
        tags = []
        if args.voz:
            cmd += ["-i", str(args.voz)]
            flt.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0[voz]")
            tags.append("[voz]")
            idx += 1
        if args.trilha:
            cmd += ["-stream_loop", "-1", "-i", str(args.trilha)]
            flt.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={args.vol_trilha:.2f}[mus]")
            tags.append("[mus]")
            idx += 1
        if len(tags) == 2:
            flt.append("[voz][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.9:LRA=7[aout]")
        else:
            flt.append(f"{tags[0]}loudnorm=I=-14:TP=-1.9:LRA=7[aout]")
        cmd += [
            "-filter_complex", ";".join(flt),
            "-map", "0:v:0", "-map", "[aout]", "-shortest",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(args.saida),
        ]
        subprocess.run(cmd, check=True)
    else:
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
            "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30,format=yuv420p",
            "-af", "loudnorm=I=-14:TP=-1.9:LRA=7",
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "1800k", "-bufsize", "3600k",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(args.saida),
        ], check=True)

    # 3. Verificacao obrigatoria de integridade
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(args.saida), "-f", "null", "-"], check=True)
    print(f"FINAL_OK: {args.saida} ({args.saida.stat().st_size / 1e6:.2f} MB, DECODE_EXIT=0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
