"""CLI principal V2 do motor desenho_tinta_retro: --folha-design | --prova | --render [--entrega-chat]."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, List, Tuple
from PIL import Image, ImageDraw

MOTOR_DIR = Path(__file__).resolve().parent.parent
if str(MOTOR_DIR) not in sys.path:
    sys.path.insert(0, str(MOTOR_DIR))

from motor.acabamento import aplicar_acabamento_retro
from motor.audio_sync import mixar_eventos_sfx
from motor.compositor import aplicar_chicote
from motor.legendas import desenhar_legenda


def validar_projeto(mod: Any, pasta_projeto: Path) -> None:
    """Valida o contrato mínimo de producao.py com erro claro (antes: KeyError cru)."""
    faltando = [a for a in ("TOMADAS", "FPS", "TAMANHO_SAIDA") if not hasattr(mod, a)]
    if faltando:
        raise ValueError(f"Projeto inválido {pasta_projeto}: producao.py sem {', '.join(faltando)}")
    if not isinstance(mod.TOMADAS, (list, tuple)) or not mod.TOMADAS:
        raise ValueError(f"Projeto inválido {pasta_projeto}: TOMADAS deve ser uma lista não vazia")
    for i, tom in enumerate(mod.TOMADAS):
        for chave in ("duracao", "enquadramento"):
            if chave not in tom:
                raise ValueError(f"Projeto inválido {pasta_projeto}: TOMADAS[{i}] sem '{chave}'")
        if float(tom["duracao"]) <= 0:
            raise ValueError(f"Projeto inválido {pasta_projeto}: TOMADAS[{i}]['duracao'] deve ser > 0")


def carregar_modulo_projeto(pasta_projeto: Path) -> Any:
    arq = pasta_projeto / "producao.py"
    if not arq.exists():
        raise FileNotFoundError(f"Projeto sem producao.py: {arq}")
    spec = importlib.util.spec_from_file_location("projeto_producao", str(arq))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    validar_projeto(mod, pasta_projeto)
    return mod


def gerar_folha_contato(stills: List[tuple[str, Image.Image]], saida_png: Path) -> None:
    """Monta grade de pré-verificação visual com 1 quadro por tomada."""
    n = len(stills)
    cols = min(4, max(1, n))
    rows = (n + cols - 1) // cols
    tw, th = 360, 640
    pad = 24
    topo = 64
    canvas = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad + 34) + pad + topo), (23, 11, 8))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 20), "FOLHA DE CONTATO — PRE-VERIFICACAO VISUAL (1 QUADRO POR TOMADA)", fill=(255, 226, 26))

    for i, (titulo, img) in enumerate(stills):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = topo + pad + r * (th + pad + 34)
        thumb = img.resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x, y))
        draw.text((x, y + th + 6), titulo, fill=(245, 235, 214))

    saida_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(saida_png)


def renderizar_quadro(mod: Any, tomada: dict, t_local: float, frame_global: int, fps: int) -> Image.Image:
    raw = mod.renderizar_quadro_tomada(tomada, t_local, frame_global, fps)
    dur = tomada["duracao"]
    if tomada.get("chicote_saida", False) and (dur - t_local) <= (4.5 / fps):
        prog = 1.0 - max(0.0, (dur - t_local) / (4.5 / fps))
        raw = aplicar_chicote(raw, intensidade=prog, direcao=tomada.get("dir_chicote", "horizontal"))
    if tomada.get("chicote_entrada", False) and t_local <= (3.5 / fps):
        prog = 1.0 - (t_local / (3.5 / fps))
        raw = aplicar_chicote(raw, intensidade=prog, direcao=tomada.get("dir_chicote", "horizontal"))

    acabado = aplicar_acabamento_retro(raw, frame_idx=frame_global)

    # Legenda aplicada DEPOIS do filtro retrô (mantém texto nítido)
    for bloco in tomada.get("legendas", []):
        if bloco["ini"] <= t_local < bloco["fim"]:
            q_desde = 3 if frame_global == 0 else int(round((t_local - bloco["ini"]) * fps))
            acabado = desenhar_legenda(acabado, bloco["texto"], q_desde, y_ratio=bloco.get("y", 0.84))
            break
    return acabado


def _worker_tomada(args_tuple: Tuple[str, int, int, int, str]) -> Tuple[int, str, int]:
    """Worker isolado para codificar uma tomada em paralelo (libx264 CRF 17)."""
    proj_str, idx, frame_offset, fps, saida_mp4_str = args_tuple
    mod = carregar_modulo_projeto(Path(proj_str))
    tomada = mod.TOMADAS[idx]
    saida_mp4 = Path(saida_mp4_str)
    n_frames = max(1, int(round(tomada["duracao"] * fps)))
    w, h = mod.TAMANHO_SAIDA
    saida_mp4.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{w}x{h}",
        "-pix_fmt", "rgb24",
        "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264",
        "-crf", "17",
        "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(saida_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert proc.stdin is not None
    for f in range(n_frames):
        t_local = f / fps
        img = renderizar_quadro(mod, tomada, t_local, frame_offset + f, fps)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg falhou ao codificar {saida_mp4} (codigo {ret})")
    return idx, saida_mp4.name, n_frames


def gerar_versao_chat(master_mp4: Path, chat_mp4: Path, max_mb: float = 24.0) -> Path:
    """Exporta cópia leve (<= 29 MB) para envio rápido no chat."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(master_mp4),
        "-c:v", "libx264",
        "-crf", "23",
        "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart",
        str(chat_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return chat_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Motor Desenho Tinta Retrô V2 (Vollare)")
    parser.add_argument("projeto", type=Path, help="Pasta do projeto contendo producao.py")
    parser.add_argument("--folha-design", action="store_true", help="Gera folha de design")
    parser.add_argument("--prova", action="store_true", help="Gera folha de contato + Frame 0 capa")
    parser.add_argument("--render", action="store_true", help="Renderiza tomadas em paralelo + concat + áudio")
    parser.add_argument("--entrega-chat", action="store_true", help="Gera também versão leve <= 29 MB")
    parser.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 2), help="Processos paralelos")
    args = parser.parse_args()

    proj = args.projeto.resolve()
    saida = proj / "saida"
    saida.mkdir(parents=True, exist_ok=True)
    mod = carregar_modulo_projeto(proj)
    fps = getattr(mod, "FPS", 30)

    if args.folha_design:
        out = saida / "folha_design.png"
        mod.gerar_folha_design(out)
        print(f"FOLHA_DESIGN_OK: {out}")

    if args.prova:
        stills = []
        frame_acc = 0
        for idx, tom in enumerate(mod.TOMADAS):
            t_amostra = 0.0 if idx == 0 else tom["duracao"] * 0.45
            img = renderizar_quadro(mod, tom, t_amostra, frame_acc, fps)
            if idx == 0:
                img.save(saida / "frame_0_capa.png")
            img.save(saida / f"prova_t{idx + 1:02d}.png")
            stills.append((f"T{idx + 1:02d} ({tom['enquadramento']}) {tom['duracao']:.1f}s", img))
            frame_acc += int(round(tom["duracao"] * fps))
        contato = saida / "folha_contato.png"
        gerar_folha_contato(stills, contato)
        print(f"PROVA_OK: {contato}")
        print(f"FRAME0_OK: {saida / 'frame_0_capa.png'}")

    if args.render:
        pasta_tom = saida / "tomadas"
        pasta_tom.mkdir(exist_ok=True)
        tarefas = []
        frame_acc = 0
        dur_total = 0.0
        for idx, tom in enumerate(mod.TOMADAS):
            mp4 = pasta_tom / f"t{idx + 1:02d}.mp4"
            tarefas.append((str(proj), idx, frame_acc, fps, str(mp4)))
            frame_acc += max(1, int(round(tom["duracao"] * fps)))
            dur_total += tom["duracao"]

        n_workers = max(1, min(args.workers, len(tarefas)))
        print(f"Renderizando {len(tarefas)} tomadas em paralelo ({n_workers} workers)...")
        resultados = {}
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            futs = {pool.submit(_worker_tomada, t): t[1] for t in tarefas}
            for fut in as_completed(futs):
                idx, nome, nf = fut.result()
                resultados[idx] = nome
                print(f"  OK tomada {idx + 1}/{len(tarefas)}: {nome} ({nf} quadros)")

        lista_txt = pasta_tom / "lista.txt"
        lista_txt.write_text(
            "".join(f"file '{resultados[i]}'\n" for i in range(len(tarefas))),
            encoding="utf-8",
        )

        video_mudo = saida / "video_mudo.mp4"
        # P0: lista.txt tem nomes relativos (t01.mp4) — o concat precisa
        # rodar com cwd=pasta_tom, senão o ffmpeg não acha os arquivos.
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lista_txt), "-c", "copy", str(video_mudo)],
            check=True,
            cwd=str(pasta_tom),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        wav_mix = saida / "mix_final.wav"
        eventos = getattr(mod, "EVENTOS_SFX", [])
        voz_raw = getattr(mod, "VOZ_PATH", None)
        voz_path = Path(voz_raw) if voz_raw else None
        trilha_raw = getattr(mod, "TRILHA_PATH", None)
        trilha_path = Path(trilha_raw) if trilha_raw else None
        trilha_db = float(getattr(mod, "TRILHA_DB", -22.0))
        mixar_eventos_sfx(dur_total, eventos, wav_mix, voz_path=voz_path, trilha_path=trilha_path, trilha_db=trilha_db)

        nome_final = getattr(mod, "NOME_SAIDA", "video_final.mp4")
        final_mp4 = saida / nome_final
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(video_mudo),
                "-i", str(wav_mix),
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k",
                "-shortest",
                "-movflags", "+faststart",
                str(final_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"RENDER_OK: {final_mp4} ({dur_total:.2f}s, {frame_acc} quadros)")

        if args.entrega_chat:
            chat_mp4 = saida / (final_mp4.stem + "_chat.mp4")
            gerar_versao_chat(final_mp4, chat_mp4)
            mb = chat_mp4.stat().st_size / (1024 * 1024)
            print(f"CHAT_OK: {chat_mp4} ({mb:.1f} MB)")


if __name__ == "__main__":
    main()
