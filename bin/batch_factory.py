"""Fábrica em lote de storyboards e prompts 6 camadas para Meta Muse (inspirada em MoneyPrinterTurbo + claude-animated-shorts).

Recebe um manifesto JSON (1 ou vários vídeos) e gera deterministicamente:
- Prompts validados em 6 camadas por segmento (`seg1.txt`, `seg2.txt`, ..., `segN.txt`)
  com continuação automática `resume_from_snapshot_id` nos blocos 2..N;
- Plano de 6 estágios (`pipeline_plan.json`: script -> prompts -> muse_render -> qa_frames -> stitch_master -> qa_video)
  com comandos prontos de QA e masterização.

Uso:
  python bin/batch_factory.py --template > manifesto_exemplo.json
  python bin/batch_factory.py --manifesto manifesto.json --saida-dir ./lote_out
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_prompt import carregar_style_locks, montar_prompt
from validacao import eh_nome_referencia_ascii, validar_prompt_6_camadas

PIPELINE_STAGES = ("script", "prompts", "muse_render", "qa_frames", "stitch_master", "qa_video")
MAX_BATCH_ITEMS = 50

TEMPLATE_MANIFESTO = {
    "lote": "exemplo_muse_lote_01",
    "videos": [
        {
            "id": "v01_dois_patinhos_30s",
            "modo": "3D-CINEMA",
            "formato": "9:16",
            "personagem": "Lili (cute yellow duckling with red polka-dot bow) and Bento (cute yellow duckling with bright blue cap)",
            "referencia": "ref_patinhos_01.jpg",
            "pixel_crisp": False,
            "manter_ambiente": True,
            "segmentos": [
                {
                    "tema": "Hook: Lili and Bento discover a glowing rainbow puddle after morning rain.",
                    "cenario": "Sunlit lush garden pond with lily pads, wildflowers, and warm morning rays.",
                    "batida_1": "Lili and Bento waddle excitedly toward the shimmering rainbow puddle.",
                    "batida_2": "Both ducklings jump in together sending colorful water droplets into the air.",
                    "batida_3": "They giggle happily, holding a clear joyful frame for seamless continuation.",
                    "som": "Playful water splash, cheerful morning birds, gentle breeze.",
                },
                {
                    "tema": "Escalation: They race paper boats across the rainbow ripples.",
                    "cenario": "Same sunlit garden pond with glowing rainbow reflections on the water.",
                    "batida_1": "Bento nudges a tiny folded paper boat onto the water with his beak.",
                    "batida_2": "Lili flaps her little wings making gentle waves that push both boats forward.",
                    "batida_3": "Both ducklings watch the boats glide side by side in golden sunlight.",
                    "som": "Soft water ripples, happy duckling chirps, warm breeze.",
                },
            ],
        }
    ],
}


def processar_manifesto(manifesto: dict, saida_dir: Path, repo_root: Path | None = None) -> dict:
    """Valida e materializa todos os prompts e planos de pipeline de um manifesto."""
    videos = manifesto.get("videos")
    if not isinstance(videos, list) or not videos:
        raise ValueError("Manifesto deve conter lista não-vazia em 'videos'.")
    if len(videos) > MAX_BATCH_ITEMS:
        raise ValueError(f"Limite máximo de {MAX_BATCH_ITEMS} vídeos por lote excedido.")

    modos = carregar_style_locks(repo_root) if repo_root else carregar_style_locks()
    saida_dir.mkdir(parents=True, exist_ok=True)
    resumo_videos: list[dict] = []

    for item in videos:
        vid = str(item.get("id", "")).strip()
        if not vid or not all(c.isalnum() or c in "_-" for c in vid):
            raise ValueError(f"id de vídeo inválido (use apenas ASCII a-z, 0-9, _ ou -): {vid!r}")

        modo = str(item.get("modo", "")).strip().upper()
        if modo not in modos:
            raise ValueError(f"Modo desconhecido em {vid}: {modo!r}. Disponíveis: {', '.join(modos)}")

        ref = item.get("referencia")
        if ref and not eh_nome_referencia_ascii(str(ref)):
            raise ValueError(f"Referência não-ASCII em {vid}: {ref!r}")

        segmentos = item.get("segmentos")
        if not isinstance(segmentos, list) or not segmentos:
            raise ValueError(f"Vídeo {vid} precisa de pelo menos 1 segmento em 'segmentos'.")

        formato = item.get("formato", "9:16")
        if formato not in ("9:16", "16:9"):
            raise ValueError(f"Formato inválido em {vid}: {formato!r}")

        personagem = str(item.get("personagem", "Expressive lead character")).strip()
        lock = modos[modo]["style_lock"]
        pasta_v = saida_dir / vid
        pasta_v.mkdir(parents=True, exist_ok=True)

        prompt_files: list[str] = []
        total = len(segmentos)
        for idx, seg in enumerate(segmentos, start=1):
            dur = int(seg.get("duracao", 10))
            if not 4 <= dur <= 10:
                raise ValueError(f"Duração fora de 4..10s em {vid} seg {idx}: {dur}")
            prompt_txt = montar_prompt(
                modo=modo,
                style_lock=lock,
                tema=str(seg.get("tema", f"Scene {idx}")),
                personagem=personagem,
                cenario=seg.get("cenario"),
                batida_1=seg.get("batida_1"),
                batida_2=seg.get("batida_2"),
                batida_3=seg.get("batida_3"),
                camera=seg.get("camera"),
                som=seg.get("som"),
                formato=formato,
                duracao=dur,
                segmento=(idx, total),
            )
            erros = validar_prompt_6_camadas(prompt_txt)
            if erros:
                raise ValueError(f"Prompt inválido em {vid} seg {idx}: {erros}")
            pfile = pasta_v / f"prompt_seg{idx}.txt"
            pfile.write_text(prompt_txt, encoding="utf-8")
            prompt_files.append(pfile.name)

        stitch_flags = [
            f"--pasta {pasta_v.as_posix()}",
            f"--saida {(pasta_v / f'{vid}_REELS_LEVE.mp4').as_posix()}",
        ]
        if item.get("manter_ambiente", True):
            stitch_flags.append("--manter-ambiente")
        if item.get("pixel_crisp") or modo == "2D-PIXEL":
            stitch_flags.append("--pixel-crisp")

        plano = {
            "id": vid,
            "modo": modo,
            "formato": formato,
            "total_segmentos": total,
            "referencia": ref,
            "prompts": prompt_files,
            "stages": {s: ("done" if s in ("script", "prompts") else "pending") for s in PIPELINE_STAGES},
            "comandos_pos": {
                "qa_frames": f"python bin/extract_frames.py {pasta_v.as_posix()} --por-clipe 3",
                "stitch_master": f"python bin/stitch_and_master.py {' '.join(stitch_flags)}",
                "qa_video": f"python bin/qa_video.py {(pasta_v / f'{vid}_REELS_LEVE.mp4').as_posix()}",
            },
        }
        (pasta_v / "pipeline_plan.json").write_text(json.dumps(plano, ensure_ascii=False, indent=2), encoding="utf-8")
        resumo_videos.append(plano)

    resumo = {"lote": manifesto.get("lote", "sem_nome"), "total_videos": len(resumo_videos), "videos": resumo_videos}
    (saida_dir / "batch_summary.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    return resumo


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Fábrica em lote de storyboards e prompts 6 camadas para Meta Muse.")
    ap.add_argument("--template", action="store_true", help="Imprime um manifesto JSON de exemplo e sai")
    ap.add_argument("--manifesto", type=Path, default=None, help="Arquivo JSON de manifesto do lote")
    ap.add_argument("--saida-dir", type=Path, default=None, help="Pasta onde gerar prompts e planos de pipeline")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.template:
        print(json.dumps(TEMPLATE_MANIFESTO, ensure_ascii=False, indent=2))
        return 0
    if not args.manifesto or not args.saida_dir:
        print("Informe --manifesto e --saida-dir (ou use --template).", file=sys.stderr)
        return 2
    if not args.manifesto.is_file():
        print(f"Manifesto não encontrado: {args.manifesto}", file=sys.stderr)
        return 2
    try:
        dados = json.loads(args.manifesto.read_text(encoding="utf-8"))
        resumo = processar_manifesto(dados, args.saida_dir)
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"ERRO no manifesto: {exc}", file=sys.stderr)
        return 2

    print(f"LOTE_OK: {resumo['lote']} ({resumo['total_videos']} vídeo(s)) -> {args.saida_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
