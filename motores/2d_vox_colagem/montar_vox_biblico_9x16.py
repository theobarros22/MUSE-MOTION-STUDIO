"""Montador reutilizável Vox Colagem 9:16 nativo para a série bíblica (10 vídeos virais).

Uso:
  # 1. Pré-verificação visual obrigatória ANTES do render (1 quadro por cena + Frame 0 capa)
  py -3.13 montar_vox_biblico_9x16.py --blocos <blocos.json> --proj-dir <C:\vollare_projetos\...> --capa-l1 "..." --capa-l2 "..." --prova

  # 2. Render completo (áudio -14 LUFS + master 1080x1920 30fps + prévia <= 29 MB + EDL)
  py -3.13 montar_vox_biblico_9x16.py --blocos <blocos.json> --proj-dir <C:\vollare_projetos\...> --capa-l1 "..." --capa-l2 "..." --render
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# P0: `vollare` é externo e não está neste repo — fallback local via ffmpeg.
try:
    from vollare import entrega, qa
except ImportError:  # clone limpo / Linux / CI
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from vollare_compat import entrega, qa
    from vollare_compat import carregar_fonte
else:
    from vollare_compat import carregar_fonte

FONT_HEAD = str(REPO_ROOT / "super_motor" / "motores" / "narrado_colagem" / "fonts" / "Anton-Regular.ttf")
FONT_MONO = str(REPO_ROOT / "super_motor" / "motores" / "narrado_colagem" / "fonts" / "CourierPrime-Bold.ttf")
FONT_SUB = str(REPO_ROOT / "docs" / "propostas" / "motor_reels" / "fonts" / "Poppins-Bold.ttf")

# Caminho da biblioteca de som pode ser sobrescrito por env (Linux/CI).
SOM_ROOT = Path(os.environ.get("MUSE_MOTION_SOM_ROOT", r"L:\bibliotecas\SOM"))
TRILHA_LIMPA_PADRAO = SOM_ROOT / "artlist_limpas" / "Adam Dib - Veils of Ruin_sem_assinatura.wav"

SFX_MAP = {
    "paper_rip": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\User Interface (UI)\Paper rip.wav",
    "paper_move": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\User Interface (UI)\Paper movement.wav",
    "stamp": SOM_ROOT / "escritorio_carimbo_papel_batida.wav",
    "drum_hit": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\Cinematic SFX\Copy of Hit Drum Reverb 01.wav",
    "bass_hit": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\Cinematic SFX\Copy of Bass Hit.wav",
    "air_burst": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\Cinematic SFX\Copy of Hit Fast Air Burst 01.wav",
    "pop": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\User Interface (UI)\Pop sound effect(MP3_160K).mp3",
    "click": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\User Interface (UI)\Click.wav",
    "whoosh_short": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\Whoosh\02 Short Whoosh (1).mp3",
    "whoosh_low": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\Whoosh\11 Low Quick.wav",
    "whoosh_swing": SOM_ROOT / r"drive-download-20260608T014539Z-3-001\Whoosh\14 Quick Swing.wav",
    "coins": SOM_ROOT / "dinheiro_moedas_caindo.mp3",
}

W, H, FPS = 1080, 1920, 30
GAP_S, TAIL_S = 0.14, 0.75

PALAVRAS_DESTAQUE = {
    "185", "CENTO", "OITENTA", "CINCO", "MIL", "SOLDADOS", "ANJO", "NOITE", "FLECHA",
    "ASSÍRIA", "JERUSALÉM", "SENAQUERIBE", "EZEQUIAS", "OURO", "PRATA", "TEMPLO",
    "MURALHA", "CARTA", "DEUS", "SENHOR", "ISAÍAS", "MADRUGADA", "SILÊNCIO",
    "NÍNIVE", "ESPADA", "NÃO", "NENHUMA", "IMPOSSÍVEL", "BÍBLIA", "SOL", "LUZ",
    "MOISÉS", "ANTICRISTO", "EUFRATES", "FORNALHA", "DINHEIRO", "MAL", "MÃO",
}

CAMERA_PRESETS = [
    ((1.00, 1.07), (0.000, 0.008)),
    ((1.02, 1.09), (-0.008, 0.008)),
    ((1.00, 1.08), (0.010, -0.008)),
    ((1.06, 1.00), (0.000, 0.000)),
    ((1.00, 1.09), (-0.010, 0.010)),
    ((1.01, 1.08), (0.008, -0.008)),
]


def _duracao_audio(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def _split_legenda_frases(texto: str, t0: float, t1: float, json_alinhamento: Path | None) -> list[tuple[float, float, str]]:
    partes = [p.strip() for p in re.split(r"(?<=[.?!:—])\s+", texto.strip()) if p.strip()]
    if not partes:
        return [(t0, t1, texto.strip())]
    finais: list[str] = []
    for p in partes:
        if len(p) > 62 and "," in p:
            idx = p.find(",", len(p) // 3)
            if idx != -1 and idx < len(p) - 10:
                finais.append(p[: idx + 1].strip())
                finais.append(p[idx + 1 :].strip())
                continue
        finais.append(p)

    if json_alinhamento and json_alinhamento.exists():
        try:
            al = json.loads(json_alinhamento.read_text(encoding="utf-8"))
            pals = al.get("palavras", [])
            if pals:
                out = []
                w_idx = 0
                for fi, f in enumerate(finais):
                    n_w = len(f.split())
                    if w_idx < len(pals):
                        s_t = t0 + float(pals[w_idx]["t0"])
                        e_idx = min(len(pals) - 1, w_idx + max(1, n_w) - 1)
                        e_t = t0 + float(pals[e_idx]["t1"])
                        if fi == len(finais) - 1:
                            e_t = max(e_t, t1)
                        out.append((s_t, e_t, f))
                        w_idx += n_w
                if len(out) == len(finais):
                    for i in range(len(out) - 1):
                        out[i] = (out[i][0], out[i + 1][0], out[i][2])
                    return out
        except Exception:
            pass

    total_len = max(1, sum(len(x) for x in finais))
    dur = max(0.2, t1 - t0)
    out, cur = [], t0
    for i, f in enumerate(finais):
        f_dur = dur * (len(f) / total_len) if i < len(finais) - 1 else (t1 - cur)
        out.append((cur, cur + f_dur, f))
        cur += f_dur
    return out


def _wrap_words(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines, cur = [], []
    for w in text.split():
        cand = " ".join(cur + [w])
        if draw.textlength(cand, font=font) <= max_w or not cur:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def _render_ticket_ref(ref_txt: str, font: ImageFont.FreeTypeFont) -> Image.Image:
    tmp = Image.new("RGBA", (800, 120), (0, 0, 0, 0))
    rw = int(ImageDraw.Draw(tmp).textlength(ref_txt, font=font)) + 44
    rh = 58
    card = Image.new("RGBA", (rw + 18, rh + 18), (0, 0, 0, 0))
    dc = ImageDraw.Draw(card, "RGBA")
    dc.rectangle([10, 10, rw + 10, rh + 10], fill=(28, 24, 22, 135))
    dc.rectangle([4, 4, rw + 4, rh + 4], fill=(246, 239, 226, 248), outline=(28, 24, 22, 255), width=3)
    dc.rectangle([4, 4, 16, rh + 4], fill=(250, 214, 64, 255))
    dc.text((26, 15), ref_txt, font=font, fill=(28, 24, 22, 255))
    return card.rotate(1.6, expand=True, resample=Image.Resampling.BICUBIC)


def _render_carimbo(st_txt: str, font: ImageFont.FreeTypeFont) -> Image.Image:
    tmp = Image.new("RGBA", (900, 140), (0, 0, 0, 0))
    sw = int(ImageDraw.Draw(tmp).textlength(st_txt, font=font)) + 52
    sh = 76
    card = Image.new("RGBA", (sw + 18, sh + 18), (0, 0, 0, 0))
    dc = ImageDraw.Draw(card, "RGBA")
    dc.rectangle([8, 8, sw + 8, sh + 8], fill=(28, 24, 22, 115))
    dc.rectangle([4, 4, sw + 4, sh + 4], fill=(246, 239, 226, 238), outline=(196, 30, 36, 250), width=5)
    dc.rectangle([11, 11, sw - 3, sh - 3], outline=(196, 30, 36, 210), width=2)
    dc.text((28, 10), st_txt, font=font, fill=(196, 30, 36, 255))
    return card.rotate(-2.4, expand=True, resample=Image.Resampling.BICUBIC)


def _render_capa_banner(l1: str, l2: str, f_head: ImageFont.FreeTypeFont) -> Image.Image:
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    w1 = int(d.textlength(l1, font=f_head)) + 68
    w2 = int(d.textlength(l2, font=f_head)) + 68
    x1, y1 = (W - w1) // 2, 1215
    d.rectangle([x1 + 7, y1 + 7, x1 + w1 + 7, y1 + 92], fill=(28, 24, 22, 175))
    d.rectangle([x1, y1, x1 + w1, y1 + 85], fill=(28, 24, 22, 246))
    d.text((x1 + 34, y1 + 6), l1, font=f_head, fill=(246, 239, 226, 255))
    x2, y2 = (W - w2) // 2, y1 + 94
    d.rectangle([x2 + 7, y2 + 7, x2 + w2 + 7, y2 + 92], fill=(28, 24, 22, 175))
    d.rectangle([x2, y2, x2 + w2, y2 + 85], fill=(250, 214, 64, 252))
    d.text((x2 + 34, y2 + 6), l2, font=f_head, fill=(196, 30, 36, 255))
    return ov


def _render_legenda_box(texto: str, f_sub: ImageFont.FreeTypeFont) -> Image.Image:
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not texto:
        return ov
    d = ImageDraw.Draw(ov, "RGBA")
    linhas = _wrap_words(d, texto, f_sub, int(W * 0.84))
    lh = 56
    box_h = len(linhas) * lh + 32
    y0 = 1455
    box_w = min(int(W * 0.92), int(max(d.textlength(ln, font=f_sub) for ln in linhas)) + 64)
    bx0 = (W - box_w) // 2
    d.rectangle([bx0 + 6, y0 + 6, bx0 + box_w + 6, y0 + box_h + 6], fill=(28, 24, 22, 145))
    d.rectangle([bx0, y0, bx0 + box_w, y0 + box_h], fill=(28, 24, 22, 236))
    d.rectangle([bx0, y0, bx0 + 14, y0 + box_h], fill=(250, 214, 64, 255))
    for li, ln in enumerate(linhas):
        lw = d.textlength(ln, font=f_sub)
        cur_x = (W - lw) / 2
        ty = y0 + 16 + li * lh
        words = ln.split(" ")
        for wi, w_str in enumerate(words):
            clean = re.sub(r"[^A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9]", "", w_str.upper())
            color = (250, 214, 64, 255) if clean in PALAVRAS_DESTAQUE else (246, 239, 226, 255)
            piece = w_str + (" " if wi < len(words) - 1 else "")
            d.text((cur_x, ty), piece, font=f_sub, fill=color)
            cur_x += d.textlength(piece, font=f_sub)
    return ov


def _render_selo_ia(f_selo: ImageFont.FreeTypeFont) -> Image.Image:
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    selo_txt = "ILUSTRAÇÃO GERADA POR IA"
    slw = int(d.textlength(selo_txt, font=f_selo)) + 24
    slx, sly = W - slw - 30, H - 52
    d.rectangle([slx, sly, slx + slw, sly + 32], fill=(28, 24, 22, 185))
    d.text((slx + 12, sly + 6), selo_txt, font=f_selo, fill=(246, 239, 226, 230))
    return ov


def _paste_scaled(canvas: Image.Image, sprite: Image.Image, cx: int, cy: int, scale: float) -> None:
    if scale <= 0.02:
        return
    sp = sprite.resize((max(1, int(round(sprite.width * scale))), max(1, int(round(sprite.height * scale)))), Image.Resampling.BILINEAR) if abs(scale - 1.0) > 0.01 else sprite
    canvas.alpha_composite(sp, (cx - sp.width // 2, cy - sp.height // 2))


def carregar_cenas(blocos_json: Path, voz_dir: Path) -> tuple[list[dict], float, str]:
    doc = json.loads(blocos_json.read_text(encoding="utf-8"))
    cenas, cur_t = [], 0.0
    blocos = doc["blocos"]
    for idx, b in enumerate(blocos):
        aud = voz_dir / f"{b['id']}.mp3"
        dur = _duracao_audio(aud)
        t0 = cur_t
        t1 = cur_t + dur + (TAIL_S if idx == len(blocos) - 1 else GAP_S)
        zoom, pan_x = CAMERA_PRESETS[idx % len(CAMERA_PRESETS)]
        cenas.append({
            "id": b["cena"],
            "bloco_id": b["id"],
            "ref": b["ref"],
            "carimbo": b["carimbo"],
            "sfx": b.get("sfx", "stamp"),
            "audio": str(aud),
            "t0": round(t0, 3),
            "t1": round(t1, 3),
            "zoom": zoom,
            "pan_x": pan_x,
            "falas": _split_legenda_frases(b["texto"], t0, t0 + dur, voz_dir / f"{b['id']}.json"),
        })
        cur_t = t1
    return cenas, round(cur_t, 3), doc.get("projeto", "vox_biblico")


def preparar_assets(cenas: list[dict], img_dir: Path, capa_l1: str, capa_l2: str):
    # P0: fontes tolerantes — caminho ausente cai para DejaVu/load_default.
    f_ref = carregar_fonte(FONT_MONO, 30)
    f_stamp = carregar_fonte(FONT_HEAD, 50)
    f_capa = carregar_fonte(FONT_HEAD, 72)
    f_sub = carregar_fonte(FONT_SUB, 42)
    f_selo = carregar_fonte(FONT_MONO, 19)

    tw, th = int(round(W * 1.12)), int(round(H * 1.12))
    img_paths = {}
    for c in cenas:
        img_p = img_dir / f"{c['id']}.png"
        if not img_p.exists():
            img_p = img_dir / f"{c['id']}.jpg"
        if not img_p.exists():
            img_p = img_dir / f"{c['id']}.jpeg"
        img_paths[c["id"]] = img_p

    tickets = {c["id"]: _render_ticket_ref(c["ref"], f_ref) for c in cenas}
    carimbos = {c["id"]: _render_carimbo(c["carimbo"], f_stamp) for c in cenas}
    capa_banner = _render_capa_banner(capa_l1, capa_l2, f_capa)
    selo_ia = _render_selo_ia(f_selo)
    cache = {"img_id": None, "img": None, "leg_key": None, "leg": None, "f_sub": f_sub, "tw": tw, "th": th}
    return img_paths, tickets, carimbos, capa_banner, selo_ia, cache


def _get_base_im(cena_id: str, img_paths: dict, cache: dict) -> Image.Image:
    if cache["img_id"] == cena_id and cache["img"] is not None:
        return cache["img"]
    if cache["img"] is not None:
        cache["img"].close()
    tw, th = cache["tw"], cache["th"]
    im = Image.open(img_paths[cena_id]).convert("RGB")
    sc = max(tw / im.width, th / im.height)
    nw, nh = int(round(im.width * sc)), int(round(im.height * sc))
    im_r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    im.close()
    left, top = (nw - tw) // 2, (nh - th) // 2
    cropped = im_r.crop((left, top, left + tw, top + th))
    im_r.close()
    cache["img_id"] = cena_id
    cache["img"] = cropped
    return cropped


def _get_legenda(key: tuple, txt: str, cache: dict) -> Image.Image:
    if cache["leg_key"] == key and cache["leg"] is not None:
        return cache["leg"]
    if cache["leg"] is not None:
        cache["leg"].close()
    leg = _render_legenda_box(txt, cache["f_sub"])
    cache["leg_key"] = key
    cache["leg"] = leg
    return leg


def compor_quadro(t: float, cenas: list[dict], assets) -> Image.Image:
    img_paths, tickets, carimbos, capa_banner, selo_ia, cache = assets
    cena = cenas[-1]
    for c in cenas:
        if c["t0"] <= t < c["t1"]:
            cena = c
            break
    dt = t - cena["t0"]
    prog = min(1.0, max(0.0, dt / max(0.05, cena["t1"] - cena["t0"])))
    z0, z1 = cena["zoom"]
    z = z0 + (z1 - z0) * prog
    px0, px1 = cena["pan_x"]
    px = px0 + (px1 - px0) * prog

    base_im = _get_base_im(cena["id"], img_paths, cache)
    bw, bh = base_im.size
    cw, ch = min(int(round(W / z * 1.12)), bw), min(int(round(H / z * 1.12)), bh)
    cx = max(0, min(bw - cw, int(round((bw - cw) / 2 + px * bw))))
    cy = (bh - ch) // 2
    fr = base_im.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.Resampling.BILINEAR).convert("RGBA")

    t_sc = 1.0 if (cena["id"] == "c01" or dt >= 0.18) else (0.75 + 0.25 * (dt / 0.18))
    tk = tickets[cena["id"]]
    _paste_scaled(fr, tk, 42 + tk.width // 2, 74 + tk.height // 2, t_sc)

    if cena["id"] == "c01":
        st_sc = 1.0
    elif dt < 0.40:
        st_sc = 0.0
    elif dt < 0.56:
        st_sc = 1.32 - 0.32 * ((dt - 0.40) / 0.16)
    else:
        st_sc = 1.0
    if st_sc > 0.02:
        cb = carimbos[cena["id"]]
        _paste_scaled(fr, cb, W - 42 - cb.width // 2, 70 + cb.height // 2, st_sc)

    if cena["id"] == "c01" and t < 2.40:
        fr.alpha_composite(capa_banner)

    for fi, (ft0, ft1, ftxt) in enumerate(cena["falas"]):
        if ft0 <= t < ft1:
            fr.alpha_composite(_get_legenda((cena["id"], fi), ftxt, cache))
            break

    fr.alpha_composite(selo_ia)
    out = fr.convert("RGB")
    fr.close()
    return out


def montar_audio_mix(cenas: list[dict], dur_total: float, proj_dir: Path, trilha: Path) -> Path:
    voz_wav = proj_dir / "voz_completa.wav"
    cmd_v = ["ffmpeg", "-v", "error", "-y"]
    f_parts = []
    for i, c in enumerate(cenas):
        cmd_v += ["-i", c["audio"]]
        ms = int(round(c["t0"] * 1000))
        f_parts.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]")
    v_inputs = "".join(f"[v{i}]" for i in range(len(cenas)))
    f_parts.append(f"{v_inputs}amix=inputs={len(cenas)}:duration=longest:normalize=0,apad=whole_dur={dur_total:.3f},atrim=0:{dur_total:.3f}[vout]")
    cmd_v += ["-filter_complex", ";".join(f_parts), "-map", "[vout]", "-c:a", "pcm_s16le", str(voz_wav)]
    subprocess.run(cmd_v, check=True)

    sfx_events: list[tuple[float, str, float]] = [(0.02, "bass_hit", 0.34)]
    for i, c in enumerate(cenas):
        t0 = c["t0"]
        if i > 0:
            tr_sfx = ["paper_rip", "whoosh_short", "paper_move", "whoosh_swing"][i % 4]
            sfx_events.append((max(0.0, t0 - 0.04), tr_sfx, 0.24))
            sfx_events.append((t0 + 0.42, c.get("sfx", "stamp"), 0.26))
        if len(c["falas"]) >= 2:
            sfx_events.append((c["falas"][1][0], "pop", 0.16))

    mix_raw = proj_dir / "mix_bruto.wav"
    cmd_m = ["ffmpeg", "-v", "error", "-y", "-i", str(voz_wav), "-stream_loop", "-1", "-i", str(trilha)]
    flt = [
        "[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0[voz]",
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur_total:.3f},afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.0, dur_total - 2.2):.3f}:d=2.2,volume=0.14[mus]",
    ]
    sfx_tags = []
    for idx, (ts, key, vol) in enumerate(sfx_events):
        # P0: SFX ausente é pulado (antes quebrava o ffmpeg com arquivo inexistente).
        p = SFX_MAP.get(key)
        if p is None or not Path(p).exists():
            continue
        cmd_m += ["-i", str(p)]
        ms = int(round(ts * 1000))
        tag = f"s{len(sfx_tags)}"
        flt.append(f"[{2 + len(sfx_tags)}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:1.6,volume={vol:.2f},adelay={ms}|{ms}[{tag}]")
        sfx_tags.append(f"[{tag}]")

    flt.append(f"[voz][mus]{''.join(sfx_tags)}amix=inputs={2 + len(sfx_tags)}:duration=first:normalize=0,atrim=0:{dur_total:.3f}[mixout]")
    flt_path = proj_dir / "mix_filter.txt"
    flt_path.write_text(";\n".join(flt), encoding="utf-8")
    # P0: o flag antigo era inválido (barra antes de filter_complex) — o filtro está num arquivo.
    cmd_m += ["-filter_complex_script", str(flt_path), "-map", "[mixout]", "-c:a", "pcm_s16le", str(mix_raw)]
    subprocess.run(cmd_m, check=True)

    audio_norm = proj_dir / "audio_norm_14lufs.m4a"
    entrega.normalizar_audio_aac(str(mix_raw), str(audio_norm), alvo_lufs=-14.0, tp_max=-1.5)
    print(f"AUDIO_OK: {audio_norm} ({len(sfx_events)} SFX reais)", flush=True)
    return audio_norm


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocos", required=True, type=Path)
    ap.add_argument("--proj-dir", required=True, type=Path)
    ap.add_argument("--capa-l1", required=True)
    ap.add_argument("--capa-l2", required=True)
    ap.add_argument("--trilha", type=Path, default=TRILHA_LIMPA_PADRAO)
    ap.add_argument("--prova", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--so-leve", action="store_true", help="Render unico leve (720x1280, -14 LUFS) ideal para Reels/Chat sem gerar 2 arquivos")
    args = ap.parse_args()

    voz_dir = args.proj_dir / "voz"
    img_dir = args.proj_dir / "imagens_9x16"
    out_dir = args.proj_dir / "entrega"
    out_dir.mkdir(parents=True, exist_ok=True)

    cenas, dur_total, nome_proj = carregar_cenas(args.blocos, voz_dir)
    assets = preparar_assets(cenas, img_dir, args.capa_l1, args.capa_l2)
    print(f"Timeline {nome_proj}: {len(cenas)} cenas, {dur_total:.2f}s", flush=True)

    if args.prova:
        cols = 5 if len(cenas) <= 15 else 6
        rows = (len(cenas) + cols - 1) // cols
        sheet = Image.new("RGB", (270 * cols, 480 * rows), (20, 20, 20))
        for idx, c in enumerate(cenas):
            ts = 0.0 if idx == 0 else (c["t0"] + min(1.0, (c["t1"] - c["t0"]) * 0.45))
            im = compor_quadro(ts, cenas, assets)
            if idx == 0:
                im.save(out_dir / "frame_0_capa.png")
            r, col = divmod(idx, cols)
            sheet.paste(im.resize((270, 480), Image.Resampling.LANCZOS), (col * 270, r * 480))
        qa_sheet = out_dir / "prova_folha_contato.jpg"
        sheet.save(qa_sheet, quality=92)
        print(f"PROVA_OK: {qa_sheet}", flush=True)
        print(f"FRAME0_OK: {out_dir / 'frame_0_capa.png'}", flush=True)

    if args.render:
        import gc
        audio_m4a = args.proj_dir / "audio_norm_14lufs.m4a"
        if not audio_m4a.exists():
            audio_m4a = montar_audio_mix(cenas, dur_total, args.proj_dir, args.trilha)
        else:
            print(f"AUDIO_REUSO: {audio_m4a}", flush=True)
        out_mp4 = out_dir / (f"{nome_proj}_REELS_LEVE_14LUFS.mp4" if args.so_leve else f"{nome_proj}_MASTER_14LUFS.mp4")
        total_frames = int(round(dur_total * FPS))
        cmd = [
            "ffmpeg", "-v", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
            "-i", str(audio_m4a),
            "-map", "0:v:0", "-map", "1:a:0",
        ]
        if args.so_leve:
            cmd += [
                "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "medium", "-crf", "24",
                "-maxrate", "1600k", "-bufsize", "3200k", "-threads", "2", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-movflags", "+faststart", str(out_mp4),
            ]
        else:
            cmd += [
                "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-threads", "2", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-movflags", "+faststart", str(out_mp4),
            ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        for q in range(total_frames):
            im_q = compor_quadro(q / FPS, cenas, assets)
            raw_q = im_q.tobytes()
            im_q.close()
            proc.stdin.write(raw_q)
            del raw_q, im_q
            if q % 60 == 59:
                gc.collect()
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg falhou no render")

        med = qa.medir_audio(str(out_mp4))
        print("QA_AUDIO:", json.dumps(med, ensure_ascii=False), flush=True)
        if args.so_leve:
            print(f"LEVE_OK: {out_mp4} ({out_mp4.stat().st_size / 1e6:.2f} MB)", flush=True)
        else:
            previa_mp4 = out_dir / f"{nome_proj}_PREVIA_CHAT.mp4"
            subprocess.run([
                "ffmpeg", "-v", "error", "-y", "-i", str(out_mp4),
                "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "medium", "-crf", "26",
                "-maxrate", "1300k", "-bufsize", "2600k", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(previa_mp4),
            ], check=True)
            print(f"MASTER_OK: {out_mp4} ({out_mp4.stat().st_size / 1e6:.2f} MB)", flush=True)
            print(f"PREVIA_OK: {previa_mp4} ({previa_mp4.stat().st_size / 1e6:.2f} MB)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
