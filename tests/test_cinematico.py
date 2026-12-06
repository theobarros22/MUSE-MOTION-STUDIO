"""Motor Cinematico: funções puras + regressões dos bugs P0."""
import json
from pathlib import Path

import pytest

cv2 = pytest.importorskip("cv2", reason="cv2 (opencv) não instalado")

import montar_cinematico_9x16 as cine


def test_import_nao_exige_vollare_nem_caminho_windows():
    assert hasattr(cine, "entrega") and hasattr(cine, "qa")
    assert r"l:\vollare-studio" not in __import__("sys").path


def test_find_font_devolve_none_quando_nada_existe():
    assert cine._find_font([r"C:\Windows\Fonts\inexistente.ttf", "/nao/existe.ttf"]) is None


def test_fonte_tolerante_a_arquivo_ausente():
    fonte = cine._fonte(None, 30)
    assert fonte is not None
    from PIL import Image, ImageDraw
    draw = ImageDraw.Draw(Image.new("RGB", (100, 100)))
    assert draw.textlength("teste", font=fonte) > 0


def test_palavras_do_bloco_sem_json_distribui_por_tamanho():
    palavras = cine._palavras_do_bloco("Jesus chorou.", 10.0, 2.0, Path("/nao/existe.json"), "jesus")
    assert [p["w"] for p in palavras] == ["Jesus", "chorou."]
    assert palavras[0]["t0"] == pytest.approx(10.0)
    assert palavras[-1]["t1"] == pytest.approx(12.0)
    assert all(p["quem"] == "jesus" for p in palavras)
    # "chorou." é maior que "Jesus", então dura mais
    assert (palavras[1]["t1"] - palavras[1]["t0"]) > (palavras[0]["t1"] - palavras[0]["t0"])


def test_palavras_do_bloco_com_alignment_json(tmp_path):
    chars = list("Oi Deus")
    starts = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
    ends = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
    doc = {"alignment": {"characters": chars,
                         "character_start_times_seconds": starts,
                         "character_end_times_seconds": ends}}
    jp = tmp_path / "f1.json"
    jp.write_text(json.dumps(doc), encoding="utf-8")
    palavras = cine._palavras_do_bloco("Oi Deus", 5.0, 1.0, jp, "jesus")
    assert [p["w"] for p in palavras] == ["Oi", "Deus"]
    assert palavras[0]["t0"] == pytest.approx(5.0)
    assert palavras[1]["t1"] == pytest.approx(5.7)


def test_agrupar_legendas_max_4_e_troca_de_falante():
    def w(txt, quem, t0):
        return {"w": txt, "t0": t0, "t1": t0 + 0.5, "quem": quem}
    palavras = [w("um", "jesus", 0), w("dois", "jesus", 1), w("tres", "jesus", 2),
                w("quatro", "jesus", 3), w("cinco.", "jesus", 4), w("seis", "diabo", 5)]
    grupos = cine._agrupar_legendas(palavras, maxw=4)
    assert len(grupos[0]) == 4
    assert grupos[-1][0]["quem"] == "diabo"
    assert sum(len(g) for g in grupos) == 6


def test_agrupar_legendas_quebra_no_ponto():
    def w(txt, t0):
        return {"w": txt, "t0": t0, "t1": t0 + 0.5, "quem": "narrador"}
    grupos = cine._agrupar_legendas([w("Ele", 0), w("chorou.", 1), w("Depois", 2)], maxw=4)
    assert [[x["w"] for x in g] for g in grupos] == [["Ele", "chorou."], ["Depois"]]


def test_sem_filter_complex_invalido_no_fonte():
    src = Path(cine.__file__).read_text(encoding="utf-8")
    assert '"-/filter_complex"' not in src
    assert "-filter_complex_script" in src


def test_card_pergaminho_e_palavra_grande_renderizam():
    card = cine._card_pergaminho("JOÃO 11:35", 32)
    assert card.size[0] > 100 and card.size[1] > 30
    palavra = cine._palavra_grande("ESTÁ ESCRITO.", 106)
    assert palavra.size[0] > 200
    rotulo = cine._rotulo_ia()
    assert rotulo.size[1] == 38
