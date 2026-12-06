"""Concatena segmentos MP4 do Meta Muse, mixa narracao PT-BR + trilha limpa (-14 LUFS) e exporta REELS_LEVE.mp4.
Uso:
  python bin/stitch_and_master.py --pasta <pasta_segs> --saida <final_REELS_LEVE.mp4> [--voz narracao.wav] [--trilha musica.wav]

Correções P0 (2026-12-06):
- Ordenação natural (seg2 antes de seg10), não lexicográfica.
- O concat inicial agora é feito UMA vez, COM áudio. O branch sem
  voz/trilha apenas normaliza o áudio do vídeo já concatenado
  (`-c:v copy`), em vez de refazer concat+scale do zero.
- Validação de --resolucao (regex ^\\d+:\\d+$), existência de
  --voz/--trilha e --vol-trilha entre 0 e 1, com erro claro (exit 2).
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

_RESOLUCAO_RE = re.compile(r"^(\d+):(\d+)$")


def _natural_key(p: Path):
    """Ordena seg1, seg2, ..., seg10 (não seg1, seg10, seg2)."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def parse_resolucao(valor: str) -> tuple[int, int]:
    """Valida '720:1280' e devolve (720, 1280). Levanta ValueError se inválido."""
    m = _RESOLUCAO_RE.match(valor.strip())
    if not m:
        raise ValueError(f"--resolucao inválida: {valor!r} (esperado '720:1280')")
    w, h = int(m.group(1)), int(m.group(2))
    if w <= 0 or h <= 0:
        raise ValueError(f"--resolucao inválida: {valor!r} (largura/altura devem ser > 0)")
    return w, h


def _resolucao_tipo(valor: str) -> str:
    parse_resolucao(valor)  # valida; argparse converte o erro em exit 2
    return valor


def _vol_trilha_tipo(valor: str) -> float:
    try:
        v = float(valor)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"--vol-trilha deve ser um número: {valor!r}") from exc
    if not 0.0 <= v <= 1.0:
        raise argparse.ArgumentTypeError(f"--vol-trilha deve estar entre 0 e 1: {valor!r}")
    return v


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta", required=True, type=Path, help="Pasta contendo seg1.mp4, seg2.mp4...")
    ap.add_argument("--saida", required=True, type=Path, help="Arquivo MP4 final (preferencialmente no disco L:)")
    ap.add_argument("--voz", type=Path, default=None, help="Audio de narracao/dialogo PT-BR opcional")
    ap.add_argument("--trilha", type=Path, default=None, help="Trilha musical limpa opcional (sem marca d'agua)")
    ap.add_argument("--vol-trilha", type=_vol_trilha_tipo, default=0.14)
    ap.add_argument("--fps", type=int, default=24, help="FPS final (padrao 24, nativo do Meta Muse; use 30 para motores 30fps)")
    ap.add_argument("--manter-ambiente", action="store_true", help="Mixa o som ambiente nativo do Muse por baixo da voz/trilha")
    ap.add_argument("--vol-ambiente", type=_vol_trilha_tipo, default=0.25, help="Volume do som ambiente nativo do Muse quando --manter-ambiente estiver ativo (0..1)")
    ap.add_argument("--pixel-crisp", action="store_true", help="Usa escala nearest-neighbor (flags=neighbor) p/ preservar pixel art 100% nitida (estilo PixelCore)")
    ap.add_argument("--legenda", type=Path, default=None, help="Arquivo .srt opcional p/ queimar legendas na zona segura inferior (estilo MoneyPrinterTurbo)")
    ap.add_argument("--resolucao", type=_resolucao_tipo, default="720:1280", help="Resolucao final (720:1280 p/ Reels leve ou 1080:1920)")
    return ap


def _validar_arquivos(args: argparse.Namespace) -> str | None:
    """Devolve mensagem de erro ou None se tudo ok."""
    if not args.pasta.is_dir():
        return f"Pasta não encontrada: {args.pasta}"
    if args.voz is not None and not args.voz.is_file():
        return f"Arquivo de voz não encontrado: {args.voz}"
    if args.trilha is not None and not args.trilha.is_file():
        return f"Arquivo de trilha não encontrado: {args.trilha}"
    if args.legenda is not None and not args.legenda.is_file():
        return f"Arquivo de legenda SRT não encontrado: {args.legenda}"
    if args.fps <= 0 or args.fps > 120:
        return f"--fps inválido: {args.fps} (esperado entre 1 e 120)"
    if shutil.which("ffmpeg") is None:
        return "ffmpeg não encontrado no PATH"
    return None


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    erro = _validar_arquivos(args)
    if erro:
        print(erro, file=sys.stderr)
        return 2

    segs = sorted(
        (p for p in args.pasta.glob("*.mp4") if "full" not in p.stem.lower() and "final" not in p.stem.lower()),
        key=_natural_key,
    )
    if not segs:
        print("Nenhum segmento MP4 encontrado.", file=sys.stderr)
        return 1

    lista = args.pasta / "_concat_list.txt"
    lista.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in segs) + "\n", encoding="utf-8")

    # 1. Concatena UMA vez, COM áudio, e normaliza geometria/fps (+ pixel-crisp / legenda SRT opcional).
    vid_concat = args.pasta / "_video_concat.mp4"
    w, h = parse_resolucao(args.resolucao)
    scale_flags = ":flags=neighbor" if args.pixel_crisp else ""
    vf_parts = [f"scale={w}:{h}:force_original_aspect_ratio=increase{scale_flags}", f"crop={w}:{h}", f"fps={args.fps}"]
    if args.legenda is not None:
        srt_esc = args.legenda.resolve().as_posix().replace(":", r"\:").replace("'", r"\'")
        vf_parts.append(
            f"subtitles='{srt_esc}':force_style='FontName=Arial,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2,MarginV=120'"
        )
    vf_parts.append("format=yuv420p")
    try:
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
            "-vf", ",".join(vf_parts),
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "1800k", "-bufsize", "3600k",
            "-c:a", "aac", "-b:a", "192k",
            str(vid_concat),
        ], check=True)
    except subprocess.CalledProcessError:
        print("ffmpeg falhou ao concatenar os segmentos (verifique se os MP4 têm áudio/vídeo válidos).", file=sys.stderr)
        return 1

    # 2. Audio: se tiver voz/trilha PT-BR externa, mixa e normaliza para -14 LUFS / -1.9 dBTP;
    #    senão, normaliza o áudio do vídeo já concatenado, copiando o vídeo.
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    try:
        if args.voz or args.trilha:
            cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(vid_concat)]
            flt = []
            idx = 1
            tags = []
            if args.manter_ambiente:
                flt.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={args.vol_ambiente:.2f}[amb]")
                tags.append("[amb]")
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
            if len(tags) >= 2:
                flt.append(f"{''.join(tags)}amix=inputs={len(tags)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.9:LRA=7[aout]")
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
                "ffmpeg", "-v", "error", "-y", "-i", str(vid_concat),
                "-af", "loudnorm=I=-14:TP=-1.9:LRA=7",
                "-map", "0:v:0", "-map", "0:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(args.saida),
            ], check=True)
    except subprocess.CalledProcessError:
        print("ffmpeg falhou na etapa de áudio/master.", file=sys.stderr)
        return 1

    # 3. Verificacao obrigatoria de integridade
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(args.saida), "-f", "null", "-"], check=True)
    except subprocess.CalledProcessError:
        print(f"Arquivo final inválido (falha na decodificação): {args.saida}", file=sys.stderr)
        return 1
    print(f"FINAL_OK: {args.saida} ({args.saida.stat().st_size / 1e6:.2f} MB, DECODE_EXIT=0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
