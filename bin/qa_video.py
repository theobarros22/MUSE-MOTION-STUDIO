"""Auditoria automática de QA de vídeo (inspirada em claude-animated-shorts/short_qa.py + padrão Vollare).

Verifica qualquer MP4 final antes da publicação:
1. Integridade de decodificação (`ffmpeg -v error -i <mp4> -f null -`)
2. Quadros pretos inesperados (`blackdetect`)
3. Trechos congelados (`freezedetect`, >= 0.5s — evita holds estáticos que derrubam retenção)
4. Metadados de vídeo (`resolucao`, `fps`, `duracao`) e áudio (`integrated_lufs`, `true_peak_dbtp`)

Uso:
  python bin/qa_video.py final_REELS_LEVE.mp4 [--json-out qa_report.json]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

_BLACK_RE = re.compile(r"black_start:(?P<start>[\d.]+)\s+black_end:(?P<end>[\d.]+)\s+black_duration:(?P<dur>[\d.]+)")
_FREEZE_START_RE = re.compile(r"freeze_start:\s*(?P<start>[\d.]+)")
_FREEZE_DUR_RE = re.compile(r"freeze_duration:\s*(?P<dur>[\d.]+)")
_LOUDNORM_JSON_RE = re.compile(r"\{[^{}]*\"input_i\"[^{}]*\}", re.S)


def _probe_video(mp4: Path) -> dict:
    r = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,width,height,r_frame_rate:format=duration",
            "-of", "json", str(mp4),
        ],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(r.stdout)
    vstream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    astream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    return {
        "width": int(vstream.get("width", 0)),
        "height": int(vstream.get("height", 0)),
        "fps": vstream.get("r_frame_rate", "0/1"),
        "duration_s": round(float(data.get("format", {}).get("duration", 0.0)), 3),
        "has_audio": astream is not None,
    }


def _detectar_preto_e_congelado(mp4: Path, freeze_min_s: float = 0.5) -> tuple[list[dict], list[dict]]:
    vf = f"blackdetect=d=0.15:pix_th=0.05,freezedetect=n=0.002:d={freeze_min_s}"
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(mp4), "-vf", vf, "-an", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    stderr = r.stderr or ""
    blacks = [
        {"start": float(m.group("start")), "end": float(m.group("end")), "duration": float(m.group("dur"))}
        for m in _BLACK_RE.finditer(stderr)
    ]
    starts = [float(m.group("start")) for m in _FREEZE_START_RE.finditer(stderr)]
    durs = [float(m.group("dur")) for m in _FREEZE_DUR_RE.finditer(stderr)]
    freezes = [{"start": s, "duration": d} for s, d in zip(starts, durs)]
    return blacks, freezes


def _medir_loudness(mp4: Path) -> dict | None:
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(mp4), "-vn", "-af", "loudnorm=I=-14:TP=-1.9:LRA=7:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = _LOUDNORM_JSON_RE.search(r.stderr or "")
    if not m:
        return None
    d = json.loads(m.group(0))
    def _f(k: str) -> float | None:
        v = d.get(k)
        try:
            return round(float(v), 2)
        except (TypeError, ValueError):
            return None
    return {
        "integrated_lufs": _f("input_i"),
        "true_peak_dbtp": _f("input_tp"),
        "lra_lu": _f("input_lra"),
    }


def auditar_video(
    mp4: Path,
    *,
    freeze_min_s: float = 0.5,
    lufs_alvo: float = -14.0,
    lufs_tol: float = 2.0,
    tp_max: float = -1.0,
    ignorar_freeze: bool = False,
) -> dict:
    """Executa auditoria completa e devolve relatório estruturado com veredito."""
    # 1. Decode check
    dec = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-f", "null", "-"], capture_output=True, text=True)
    decode_ok = dec.returncode == 0

    meta = _probe_video(mp4)
    blacks, freezes = _detectar_preto_e_congelado(mp4, freeze_min_s=freeze_min_s)
    audio = _medir_loudness(mp4) if meta["has_audio"] else None

    alertas: list[str] = []
    criticos: list[str] = []
    if not decode_ok:
        criticos.append("falha na decodificacao (ffmpeg exit != 0)")
    if blacks:
        alertas.append(f"{len(blacks)} trecho(s) preto(s) detectado(s)")
    if freezes and not ignorar_freeze:
        alertas.append(f"{len(freezes)} trecho(s) congelado(s) >= {freeze_min_s}s")
    if audio and audio["integrated_lufs"] is not None:
        if abs(audio["integrated_lufs"] - lufs_alvo) > lufs_tol:
            alertas.append(f"loudness fora do alvo ({audio['integrated_lufs']} LUFS; esperado {lufs_alvo}±{lufs_tol})")
        if audio["true_peak_dbtp"] is not None and audio["true_peak_dbtp"] > tp_max:
            alertas.append(f"true peak alto ({audio['true_peak_dbtp']} dBTP; limite <= {tp_max})")

    if criticos:
        veredito = "REPROVAR"
    elif alertas:
        veredito = "AJUSTE LEVE"
    else:
        veredito = "APROVADO"

    return {
        "arquivo": str(mp4),
        "veredito": veredito,
        "decode_ok": decode_ok,
        "meta": meta,
        "audio": audio,
        "black_frames": blacks,
        "frozen_spans": freezes,
        "criticos": criticos,
        "alertas": alertas,
    }


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Auditoria automática de QA para vídeos MP4 do Meta Muse / Vollare.")
    ap.add_argument("video", type=Path, help="Arquivo MP4 para auditar")
    ap.add_argument("--freeze-min", type=float, default=0.5, help="Duração mínima (s) para apontar congelamento")
    ap.add_argument("--ignorar-freeze", action="store_true", help="Ignora alerta de quadros congelados (útil para slides/stills)")
    ap.add_argument("--json-out", type=Path, default=None, help="Salva relatório completo em JSON")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.video.is_file():
        print(f"Arquivo não encontrado: {args.video}", file=sys.stderr)
        return 2
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("ffmpeg/ffprobe não encontrado no PATH", file=sys.stderr)
        return 2

    rel = auditar_video(args.video, freeze_min_s=args.freeze_min, ignorar_freeze=args.ignorar_freeze)
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(rel, ensure_ascii=False, indent=2), encoding="utf-8")

    aud_str = (
        f"{rel['audio']['integrated_lufs']} LUFS / {rel['audio']['true_peak_dbtp']} dBTP"
        if rel["audio"] else "sem audio"
    )
    print(
        f"QA_{rel['veredito'].replace(' ', '_')}: {args.video.name} | "
        f"{rel['meta']['width']}x{rel['meta']['height']} @ {rel['meta']['fps']} ({rel['meta']['duration_s']}s) | "
        f"{aud_str} | blacks={len(rel['black_frames'])} freezes={len(rel['frozen_spans'])}"
    )
    for item in rel["criticos"] + rel["alertas"]:
        print(f"  - {item}")
    return 0 if rel["veredito"] != "REPROVAR" else 1


if __name__ == "__main__":
    sys.exit(main())
