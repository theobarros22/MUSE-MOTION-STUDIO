r"""Montador cinematico 9:16 reutilizavel (estilos 'Ele chorou' dialogo + 'O Diabo na Biblia' sombrio).
Recursos oficiais:
- Pintura sacra chiaroscuro + parallax 3D leve por mapa de profundidade (OpenCV, ~30 MB RAM)
- Raios volumetricos girando, poeira flutuante, tremor de impacto, crossfade 0.6s, vinheta + grao 35mm
- Cartoes de versiculo em pergaminho (Cinzel/Georgia) + palavra grande final com glow
- Legenda palavra a palavra em serifa colorida por personagem (jesus=dourado, diabo=prata, pai=dourado, irmao/saul=ambar, narrador=marfim)
- Silencio dramatico no climax + eco cinematografico na fala-chave + trilha limpa com ducking + SFX reais (-14.0 LUFS, -1.9 dBTP)
- Render leve 1 passada (--so-leve: 720x1280, CRF 24, maxrate 1800k) direto no disco L:.
"""
from __future__ import annotations

import argparse
import gc
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# P0: caminho Windows só entra no sys.path se existir; `vollare` é
# externo e tem fallback local (motores/vollare_compat.py).
import os as _os
for _p in (r"l:\vollare-studio", _os.environ.get("VOLLARE_STUDIO_PATH", "")):
    if _p and Path(_p).exists() and _p not in sys.path:
        sys.path.insert(0, _p)
try:
    from vollare import entrega, qa
except ImportError:  # clone limpo / Linux / CI
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from vollare_compat import entrega, qa
    from vollare_compat import carregar_fonte
else:
    from vollare_compat import carregar_fonte

W, H, FPS = 1080, 1920, 30
SC = 1.12
BW, BH = int(W * SC), int(H * SC)
XF = 0.60

# Fontes serifa oficiais do Windows/repo (Cinzel/Georgia/Palatino).
# Devolve None se nenhuma existir — carregar_fonte() resolve o fallback.
def _find_font(cands: list[str]) -> str | None:
    for p in cands:
        if Path(p).exists():
            return p
    return None


def _fonte(caminho: str | None, tamanho: int):
    """Carrega a fonte pedida ou cai para DejaVu/load_default (nunca quebra)."""
    return carregar_fonte(caminho, tamanho)

F_CIN = _find_font([
    r"l:\vollare-studio\super_motor\motores\explicador_dialogo\fonts\fontsource-cinzel-5.3.0\package\files\cinzel-latin-700-normal.woff",
    r"C:\Windows\Fonts\georgiab.ttf",
    r"C:\Windows\Fonts\palab.ttf",
])
F_SERIF = _find_font([
    r"l:\vollare-studio\super_motor\motores\explicador_dialogo\fonts\fontsource-eb-garamond-5.3.0\package\files\eb-garamond-latin-500-normal.woff",
    r"C:\Windows\Fonts\georgia.ttf",
    r"C:\Windows\Fonts\pala.ttf",
])
F_SERIF_BOLD = _find_font([
    r"C:\Windows\Fonts\georgiab.ttf",
    r"C:\Windows\Fonts\palab.ttf",
])

SFX_DIR = Path(_os.environ.get("MUSE_MOTION_SOM_ROOT", r"L:\bibliotecas\SOM")) / "05_Transicoes_e_Impactos" / "SFX_Gratuitos_Pixabay"
SFX_MAP = {
    "bass_hit": SFX_DIR / "boom_cinematico.mp3",
    "drum_hit": SFX_DIR / "impacto_dramatico.mp3",
    "whoosh_low": SFX_DIR / "whoosh_grave.mp3",
    "air_burst": SFX_DIR / "whoosh_rapido.mp3",
}

COR_FALANTE = {
    "narrador": (250, 244, 230, 255),
    "jesus": (255, 224, 145, 255),
    "deus": (255, 228, 155, 255),
    "pai": (255, 222, 150, 255),
    "diabo": (190, 208, 235, 255),
    "saul": (255, 198, 175, 255),
    "samuel": (215, 225, 245, 255),
    "irmao": (255, 204, 178, 255),
    "ladrao": (235, 215, 195, 255),
    "centuriao": (225, 220, 210, 255),
    "gideao": (245, 220, 180, 255),
}

CAMERA_MODOS = ["push", "panr", "pull", "panl", "push", "drift", "pull", "panr", "push", "pull"]

# Precalcula grids e vinheta uma unica vez (baixo uso de RAM)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
FX0 = H - 640
FAIXA = (1.0 - 0.58 * np.clip((YY - FX0) / 260.0, 0.0, 1.0))[..., None].astype(np.float32)
VIN = (1.0 - 0.60 * np.clip((np.hypot((XX - W / 2) / (W / 2), (YY - H / 2) / (H / 2)) - 0.45) / 0.75, 0.0, 1.0) ** 1.6)[..., None].astype(np.float32)


def _raios_tex() -> np.ndarray:
    yy, xx = np.mgrid[-H:H, -W:W].astype(np.float32)
    ang = np.arctan2(yy, xx)
    rad = np.hypot(xx, yy)
    rng = np.random.default_rng(3)
    v = np.zeros_like(ang)
    for _ in range(12):
        a0 = rng.uniform(-np.pi, np.pi)
        wd = rng.uniform(0.025, 0.075)
        v += np.exp(-((np.angle(np.exp(1j * (ang - a0)))) / wd) ** 2) * rng.uniform(0.4, 1.0)
    v = cv2.GaussianBlur(np.clip(v, 0, 1), (0, 0), 9)
    return (v * np.exp(-rad / 1200.0) * np.clip((rad - 60.0) / 360.0, 0.0, 1.0)).astype(np.float32)


RAIOS = _raios_tex()
RNG = np.random.default_rng(7)
NP = 70
PART = np.c_[RNG.uniform(0, W, NP), RNG.uniform(0, H, NP), RNG.uniform(1.4, 3.4, NP), RNG.uniform(0, 6.28, NP), RNG.uniform(7, 22, NP)]


def _duracao_audio(p: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", str(p)],
        text=True,
    ).strip()
    return float(out)


def _palavras_do_bloco(texto: str, t0: float, dur: float, json_path: Path, quem: str) -> list[dict]:
    words: list[dict] = []
    if json_path.exists():
        try:
            d = json.loads(json_path.read_text(encoding="utf-8"))
            al = d.get("alignment") or d.get("normalized_alignment") or {}
            chars = al.get("characters") or []
            starts = al.get("character_start_times_seconds") or []
            ends = al.get("character_end_times_seconds") or []
            if chars and len(chars) == len(starts) == len(ends):
                cur_w, w0, w1 = [], None, None
                for ch, s, e in zip(chars, starts, ends):
                    if ch.isspace():
                        if cur_w:
                            words.append({"w": "".join(cur_w), "t0": t0 + w0, "t1": t0 + w1, "quem": quem})
                            cur_w, w0, w1 = [], None, None
                    else:
                        if w0 is None:
                            w0 = float(s)
                        w1 = float(e)
                        cur_w.append(ch)
                if cur_w:
                    words.append({"w": "".join(cur_w), "t0": t0 + w0, "t1": t0 + w1, "quem": quem})
        except Exception:
            words = []
    if not words:
        toks = texto.split()
        tot_len = sum(max(1, len(x)) for x in toks) or 1
        acc = 0.0
        for tok in toks:
            dt = dur * (max(1, len(tok)) / tot_len)
            words.append({"w": tok, "t0": t0 + acc, "t1": t0 + acc + dt, "quem": quem})
            acc += dt
    return words


def _carregar_timeline(roteiro_json: Path, voz_dir: Path):
    doc = json.loads(roteiro_json.read_text(encoding="utf-8"))
    falas_out = []
    words_all = []
    cur_t = 0.40
    for idx, f in enumerate(doc["falas"]):
        aud = voz_dir / f"{f['id']}.mp3"
        dur = _duracao_audio(aud)
        t0 = cur_t
        t1 = t0 + dur
        pausa = float(f.get("pausa_depois", 0.55))
        falas_out.append({
            **f,
            "audio": str(aud),
            "t0": round(t0, 3),
            "t1": round(t1, 3),
            "t_fim_bloco": round(t1 + pausa, 3),
        })
        words_all.extend(_palavras_do_bloco(f["texto"], t0, dur, voz_dir / f"{f['id']}.json", f["quem"]))
        cur_t = t1 + pausa

    # Agrupa cenas por id de cena (mantendo ordem cronologica)
    shots = []
    for f in falas_out:
        if not shots or shots[-1]["cena"] != f["cena"]:
            shots.append({
                "cena": f["cena"],
                "t0": 0.0 if not shots else max(0.0, f["t0"] - 0.20),
                "ref": f["ref"],
                "quem": f["quem"],
                "eco": bool(f.get("eco", False)),
            })
        else:
            if f.get("eco"):
                shots[-1]["eco"] = True
    dur_total = round(cur_t + 0.80, 3)
    for i, s in enumerate(shots):
        s["t1"] = shots[i + 1]["t0"] if i + 1 < len(shots) else dur_total
        s["modo"] = CAMERA_MODOS[i % len(CAMERA_MODOS)]
    return doc, falas_out, shots, words_all, dur_total


def _agrupar_legendas(words: list[dict], maxw: int = 4) -> list[list[dict]]:
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nx = words[i + 1]["quem"] if i + 1 < len(words) else None
        if re.search(r"[.!?:]$", w["w"]) or len(cur) >= maxw or (re.search(r",$", w["w"]) and len(cur) >= 3) or nx != w["quem"]:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _card_pergaminho(txt: str, size: int = 34) -> Image.Image:
    fn = _fonte(F_CIN, size)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = int(d0.textlength(txt, font=fn))
    pad = 22
    L = Image.new("RGBA", (w + pad * 2 + 16, size + pad * 2 + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rectangle((8, 8, L.width - 8, L.height - 8), fill=(236, 222, 190, 242), outline=(120, 85, 50, 255), width=3)
    d.rectangle((15, 15, L.width - 15, L.height - 15), outline=(160, 120, 80, 160), width=1)
    d.text((8 + pad, 8 + pad - int(size * 0.12)), txt, font=fn, fill=(65, 36, 20, 255))
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0))
    sh.putalpha(L.split()[-1].point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    o = Image.new("RGBA", (L.width + 20, L.height + 20), (0, 0, 0, 0))
    o.alpha_composite(sh, (12, 14))
    o.alpha_composite(L, (4, 4))
    return o


def _palavra_grande(txt: str, size: int = 112) -> Image.Image:
    fn = _fonte(F_CIN, size)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    bb = d0.textbbox((0, 0), txt, font=fn)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    if w > W - 140:
        size = int(size * (W - 140) / max(1, w))
        fn = _fonte(F_CIN, size)
        bb = d0.textbbox((0, 0), txt, font=fn)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
    M = 64
    L = Image.new("RGBA", (w + M * 2, h + M * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.text((M - bb[0], M - bb[1]), txt, font=fn, fill=(248, 238, 214, 255))
    g = Image.new("RGBA", L.size, (255, 218, 125, 0))
    g.putalpha(L.split()[-1].filter(ImageFilter.GaussianBlur(22)).point(lambda v: min(255, int(v * 1.9))))
    s2 = Image.new("RGBA", L.size, (0, 0, 0, 0))
    s2.putalpha(L.split()[-1].filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.85)))
    o = Image.new("RGBA", L.size, (0, 0, 0, 0))
    o.alpha_composite(g)
    o.alpha_composite(s2, (4, 6))
    o.alpha_composite(L)
    return o


def _rotulo_ia() -> Image.Image:
    fn = _fonte(F_SERIF, 24)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    tx = "ILUSTRAÇÕES E VOZES GERADAS POR IA"
    w = int(d0.textlength(tx, font=fn))
    L = Image.new("RGBA", (w + 24, 38), (0, 0, 0, 125))
    ImageDraw.Draw(L).text((12, 6), tx, font=fn, fill=(235, 230, 220, 240))
    return L


def _colar(fr: np.ndarray, L: Image.Image, x: float, y: float, al: float = 1.0) -> np.ndarray:
    a = np.asarray(L, np.float32)
    x0, y0 = int(x), int(y)
    x1, y1 = max(0, x0), max(0, y0)
    x2, y2 = min(W, x0 + L.width), min(H, y0 + L.height)
    if x2 <= x1 or y2 <= y1:
        return fr
    s = a[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    al_ = (s[..., 3:4] / 255.0) * al
    fr[y1:y2, x1:x2] = fr[y1:y2, x1:x2] * (1.0 - al_) + s[..., [2, 1, 0]] * al_
    return fr


def _load_cena_cached(cid: str, img_dir: Path, cache: dict) -> tuple[np.ndarray, np.ndarray]:
    if cid in cache:
        return cache[cid]
    if len(cache) >= 2:
        # Mantem no maximo 2 cenas em RAM (atual + anterior para crossfade)
        cache.pop(next(iter(cache)))
    img_p = img_dir / f"{cid}.jpg"
    if not img_p.exists():
        img_p = img_dir / f"{cid}.png"
    if not img_p.exists():
        img_p = img_dir / f"{cid}.jpeg"
    im = cv2.imread(str(img_p))
    if im is None:
        raise FileNotFoundError(f"Imagem nao encontrada: {img_p}")
    sc = max(BW / im.shape[1], BH / im.shape[0])
    nw, nh = int(round(im.shape[1] * sc)), int(round(im.shape[0] * sc))
    im_r = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_AREA)
    left, top = (nw - BW) // 2, (nh - BH) // 2
    base = im_r[top:top + BH, left:left + BW].copy()
    # Mapa de profundidade cinematico leve (combina luminancia + gradiente central para parallax 3D suave)
    gray = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    radial = 1.0 - np.clip(np.hypot((xx - BW / 2) / (BW * 0.65), (yy - BH * 0.45) / (BH * 0.65)), 0.0, 1.0)
    dep = cv2.GaussianBlur(0.55 * gray + 0.45 * radial, (0, 0), 19).astype(np.float32)
    cache[cid] = (base, dep)
    return base, dep


def _camera(cid: str, u: float, modo: str, img_dir: Path, cache: dict, forca: float = 0.85) -> np.ndarray:
    base, dep = _load_cena_cached(cid, img_dir, cache)
    e = 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, u)))
    if modo == "push":
        z, px, py = 1.0 + 0.075 * e, -18.0 * e, -5.0 * e
    elif modo == "pull":
        z, px, py = 1.075 - 0.075 * e, 16.0 * e, 4.0 * e
    elif modo == "panr":
        z, px, py = 1.04, 38.0 * (e - 0.5) * 2.0, 0.0
    elif modo == "panl":
        z, px, py = 1.04, -38.0 * (e - 0.5) * 2.0, 0.0
    else:
        z, px, py = 1.02 + 0.025 * e, 0.0, -18.0 * (e - 0.5) * 2.0
    gx = (BW / 2.0 + (XX - W / 2.0) / z).astype(np.float32)
    gy = (BH / 2.0 + (YY - H / 2.0) / z).astype(np.float32)
    k = cv2.remap(dep, gx, gy, cv2.INTER_LINEAR) - 0.42
    mx = gx - (px * k * 1.45 + (XX - W / 2.0) * (z - 1.0) * k * 0.85) * forca
    my = gy - (py * k * 1.45 + (YY - H / 2.0) * (z - 1.0) * k * 0.85) * forca
    return cv2.remap(base, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)


def _raios(fr: np.ndarray, t: float, cx: float, cy: float, cor: tuple[int, int, int], forca: float) -> np.ndarray:
    a = (t * 1.5) % 360.0
    M = cv2.getRotationMatrix2D((W, H), a, 1.0)
    M[0, 2] += cx - W
    M[1, 2] += cy - H
    r = cv2.warpAffine(RAIOS, M, (W, H)) * forca * 0.48 * (0.86 + 0.14 * math.sin(t * 1.3))
    return np.clip(fr + r[..., None] * np.array(cor, np.float32)[None, None], 0, 255)


def _poeira(fr: np.ndarray, t: float, cor: tuple[int, int, int]) -> np.ndarray:
    lay = np.zeros((H, W), np.float32)
    for x, y, s, ph, v in PART:
        px = int((x + v * t + 16.0 * math.sin(t * 0.4 + ph)) % W)
        py = int((y - v * 0.55 * t) % H)
        cv2.circle(lay, (px, py), int(s), 0.35 + 0.25 * math.sin(t * 2.0 + ph), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.5)
    return np.clip(fr + lay[..., None] * np.array(cor, np.float32)[None, None], 0, 255)


def _montar_audio(falas: list[dict], dur_total: float, proj_dir: Path, trilha: Path) -> Path:
    audio_norm = proj_dir / "audio_norm_14lufs.m4a"
    voz_wav = proj_dir / "voz_dialogo.wav"
    cmd_v = ["ffmpeg", "-v", "error", "-y"]
    f_parts = []
    for i, f in enumerate(falas):
        cmd_v += ["-i", f["audio"]]
        ms = int(round(f["t0"] * 1000))
        if f.get("eco"):
            # Eco cinematico na fala-chave (estilo 'Lazaro, vem para fora!')
            f_parts.append(
                f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,"
                f"aecho=0.8:0.85:320|680|1050:0.30|0.18|0.09,adelay={ms}|{ms}[v{i}]"
            )
        else:
            f_parts.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]")
    v_inputs = "".join(f"[v{i}]" for i in range(len(falas)))
    f_parts.append(f"{v_inputs}amix=inputs={len(falas)}:duration=longest:normalize=0,apad=whole_dur={dur_total:.3f},atrim=0:{dur_total:.3f}[vout]")
    cmd_v += ["-filter_complex", ";".join(f_parts), "-map", "[vout]", "-c:a", "pcm_s16le", str(voz_wav)]
    subprocess.run(cmd_v, check=True)

    # Silencio dramatico antes da fala com eco (trilha cai para quase zero e volta com forca!)
    eco_fala = next((f for f in falas if f.get("eco")), None)
    if eco_fala:
        t_sil0 = max(0.0, eco_fala["t0"] - 1.8)
        t_sil1 = eco_fala["t0"] + 0.15
        vol_expr = f"if(between(t,{t_sil0:.2f},{t_sil1:.2f}),0.01,if(gte(t,{eco_fala['t1']:.2f}),0.22,0.13))"
    else:
        vol_expr = "0.14"

    sfx_events = [(0.05, "bass_hit", 0.30)]
    if eco_fala:
        sfx_events.append((max(0.0, eco_fala["t0"] - 0.05), "drum_hit", 0.34))
        sfx_events.append((eco_fala["t1"] + 0.10, "whoosh_low", 0.28))

    mix_raw = proj_dir / "mix_bruto.wav"
    cmd_m = ["ffmpeg", "-v", "error", "-y", "-i", str(voz_wav), "-stream_loop", "-1", "-i", str(trilha)]
    flt = [
        "[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0[voz]",
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur_total:.3f},"
        f"afade=t=in:st=0:d=0.8,afade=t=out:st={max(0.0, dur_total - 2.2):.3f}:d=2.2,"
        f"volume='{vol_expr}':eval=frame[mus]",
    ]
    sfx_tags = []
    for idx, (ts, key, vol) in enumerate(sfx_events):
        p = SFX_MAP[key]
        if not p.exists():
            continue
        cmd_m += ["-i", str(p)]
        ms = int(round(ts * 1000))
        flt.append(f"[{2 + len(sfx_tags)}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:2.0,volume={vol:.2f},adelay={ms}|{ms}[s{idx}]")
        sfx_tags.append(f"[s{idx}]")

    flt.append(f"[voz][mus]{''.join(sfx_tags)}amix=inputs={2 + len(sfx_tags)}:duration=first:normalize=0,atrim=0:{dur_total:.3f}[mixout]")
    flt_path = proj_dir / "mix_filter.txt"
    flt_path.write_text(";\n".join(flt), encoding="utf-8")
    # P0: o flag antigo era inválido (barra antes de filter_complex) — o filtro está num arquivo.
    cmd_m += ["-filter_complex_script", str(flt_path), "-map", "[mixout]", "-c:a", "pcm_s16le", str(mix_raw)]
    subprocess.run(cmd_m, check=True)

    entrega.normalizar_audio_aac(str(mix_raw), str(audio_norm), alvo_lufs=-14.0, tp_max=-1.9)
    print(f"AUDIO_OK: {audio_norm}", flush=True)
    return audio_norm


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--proj-dir", required=True, type=Path)
    ap.add_argument("--prova", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--so-leve", action="store_true")
    args = ap.parse_args()

    proj_dir = args.proj_dir
    voz_dir = proj_dir / "voz"
    img_dir = proj_dir / "imagens_9x16"
    out_dir = proj_dir / "entrega"
    out_dir.mkdir(parents=True, exist_ok=True)

    doc, falas, shots, words, dur_total = _carregar_timeline(proj_dir / "roteiro_dialogo.json", voz_dir)
    blocos_leg = _agrupar_legendas(words, maxw=4)
    fl_font = _fonte(F_SERIF, 60)
    rot_ia = _rotulo_ia()
    cards = {s["cena"]: _card_pergaminho(s["ref"], 32) for s in shots}
    pal_final = _palavra_grande(doc.get("palavra_final", "ESTÁ ESCRITO."), 106)
    cena_cache: dict = {}
    leg_cache: dict = {"key": None, "img": None}

    print(f"Timeline {doc['projeto']}: {len(shots)} cenas, {len(falas)} falas, {dur_total:.2f}s", flush=True)

    def render_legenda(fr: np.ndarray, t: float) -> np.ndarray:
        for bi, b in enumerate(blocos_leg):
            if b[0]["t0"] - 0.12 <= t < b[-1]["t1"] + 0.30:
                k = sum(1 for w in b if w["t0"] <= t)
                key = (bi, k)
                if leg_cache["key"] != key:
                    txt = [w["w"] for w in b]
                    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
                    sp = d0.textlength(" ", font=fl_font)
                    ws = [d0.textlength(x, font=fl_font) for x in txt]
                    tw = sum(ws) + sp * (len(ws) - 1)
                    L = Image.new("RGBA", (int(tw) + 44, 110), (0, 0, 0, 0))
                    d = ImageDraw.Draw(L)
                    x = 22.0
                    cor_ativo = COR_FALANTE.get(b[0]["quem"], (250, 244, 230, 255))
                    for j, (xw, ww) in enumerate(zip(txt, ws)):
                        cor = cor_ativo if j < k else (155, 145, 135, 195)
                        d.text((x + 3, 20), xw, font=fl_font, fill=(0, 0, 0, 215))
                        d.text((x, 17), xw, font=fl_font, fill=cor)
                        x += ww + sp
                    leg_cache["key"] = key
                    leg_cache["img"] = L
                L = leg_cache["img"]
                return _colar(fr, L, W / 2.0 - L.width / 2.0, H - 510)
        return fr

    def quadro_cena(i: int, t: float) -> np.ndarray:
        s = shots[i]
        u = (t - s["t0"]) / max(0.1, (s["t1"] + XF) - s["t0"])
        forca = 0.50 if s["quem"] == "jesus" else 0.85
        fr = _camera(s["cena"], u, s["modo"], img_dir, cena_cache, forca=forca)
        if s["quem"] in ("jesus", "deus", "pai") or i == len(shots) - 1:
            fr = _raios(fr, t, 0.50 * W, 0.28 * H, (145, 215, 255), 0.72)  # BGR dourado-quente
            fr = _poeira(fr, t, (150, 215, 255))
        elif s["quem"] == "diabo":
            fr = _poeira(fr, t, (235, 215, 195))  # BGR prata-frio
        else:
            fr = _poeira(fr, t, (195, 215, 235))
        return fr

    def quadro(f_idx: int) -> np.ndarray:
        t = f_idx / FPS
        i = max([j for j, s in enumerate(shots) if s["t0"] <= t] or [0])
        fr = quadro_cena(i, t)
        if i > 0 and t < shots[i]["t0"] + XF:
            w = (t - shots[i]["t0"]) / XF
            w = w * w * (3.0 - 2.0 * w)
            fr = quadro_cena(i - 1, t) * (1.0 - w) + fr * w

        # Cartao de versiculo no topo esquerdo (entra suave nos primeiros 3.2s da cena)
        dt_c = t - shots[i]["t0"]
        if 0.10 <= dt_c < 3.60:
            al_c = min(1.0, (dt_c - 0.10) / 0.30) * min(1.0, (3.60 - dt_c) / 0.40)
            dy_c = int(14 * (1.0 - min(1.0, (dt_c - 0.10) / 0.30)) ** 2)
            fr = _colar(fr, cards[shots[i]["cena"]], 42, 72 + dy_c, al_c)

        # Palavra grande final nos ultimos 2.6 segundos
        t_fim_w = dur_total - 2.60
        if t >= t_fim_w:
            u_w = t - t_fim_w
            al_w = min(1.0, u_w / 0.35) * min(1.0, max(0.0, (dur_total - t) / 0.60))
            fr = _colar(fr, pal_final, W / 2.0 - pal_final.width / 2.0, H * 0.44 - pal_final.height / 2.0, al_w)

        fr = fr * FAIXA
        fr = render_legenda(fr, t)
        fr = _colar(fr, rot_ia, W - rot_ia.width - 24, 22, 0.78)
        fr = fr * VIN
        g = np.random.default_rng(f_idx // 2).normal(0, 5.5, (H // 2, W // 2)).astype(np.float32)
        fr = np.clip(fr + cv2.resize(g, (W, H))[..., None], 0, 255)
        if t < 0.45:
            fr = fr * (t / 0.45)
        if t > dur_total - 0.85:
            fr = fr * max(0.0, (dur_total - t) / 0.85)
        return fr.astype(np.uint8)

    if args.prova:
        cols = 5
        rows = (len(shots) + cols - 1) // cols
        sheet = Image.new("RGB", (270 * cols, 480 * rows), (18, 16, 15))
        for idx, s in enumerate(shots):
            ts = s["t0"] + min(1.2, (s["t1"] - s["t0"]) * 0.45)
            bgr = quadro(int(ts * FPS))
            rgb = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
            if idx == 0:
                rgb.save(out_dir / "frame_0_capa.png")
            r, c = divmod(idx, cols)
            sheet.paste(rgb.resize((270, 480), Image.Resampling.LANCZOS), (c * 270, r * 480))
        qa_sheet = out_dir / "prova_folha_contato.jpg"
        sheet.save(qa_sheet, quality=92)
        print(f"PROVA_OK: {qa_sheet}", flush=True)
        print(f"FRAME0_OK: {out_dir / 'frame_0_capa.png'}", flush=True)

    if args.render:
        audio_m4a = _montar_audio(falas, dur_total, proj_dir, Path(doc["trilha"]))
        nome = doc["projeto"]
        out_mp4 = out_dir / (f"{nome}_REELS_LEVE_14LUFS.mp4" if args.so_leve else f"{nome}_MASTER_14LUFS.mp4")
        total_frames = int(round(dur_total * FPS))
        cmd = [
            "ffmpeg", "-v", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
            "-i", str(audio_m4a),
            "-map", "0:v:0", "-map", "1:a:0",
        ]
        if args.so_leve:
            cmd += [
                "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "medium", "-crf", "24",
                "-maxrate", "1800k", "-bufsize", "3600k", "-threads", "2", "-pix_fmt", "yuv420p",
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
            fr = quadro(q)
            proc.stdin.write(fr.tobytes())
            del fr
            if q % 60 == 59:
                gc.collect()
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg falhou no render")
        med = qa.medir_audio(str(out_mp4))
        print("QA_AUDIO:", json.dumps(med, ensure_ascii=False), flush=True)
        print(f"RENDER_OK: {out_mp4} ({out_mp4.stat().st_size / 1e6:.2f} MB)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
