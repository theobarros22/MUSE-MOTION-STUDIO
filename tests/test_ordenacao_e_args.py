"""Ordenação natural, parse de --resolucao e --vol-trilha."""
from pathlib import Path

import pytest

from extract_frames import _natural_key as chave_extract
from stitch_and_master import _natural_key as chave_stitch
from stitch_and_master import build_parser, parse_resolucao


def test_ordenacao_natural_seg2_antes_seg10():
    nomes = [Path("seg10.mp4"), Path("seg1.mp4"), Path("seg2.mp4")]
    ordenado = [p.name for p in sorted(nomes, key=chave_stitch)]
    assert ordenado == ["seg1.mp4", "seg2.mp4", "seg10.mp4"]
    assert [p.name for p in sorted(nomes, key=chave_extract)] == ordenado


def test_ordenacao_natural_mistura_letras_numeros():
    nomes = [Path("c10.jpg"), Path("c2.jpg"), Path("c1.jpg")]
    assert [p.name for p in sorted(nomes, key=chave_stitch)] == ["c1.jpg", "c2.jpg", "c10.jpg"]


def test_parse_resolucao_ok():
    assert parse_resolucao("720:1280") == (720, 1280)
    assert parse_resolucao("1080:1920") == (1080, 1920)


@pytest.mark.parametrize("invalida", ["720x1280", "720", "720:1280:1", "abc:def", "0:1280", "720:0", "", "720:"])
def test_parse_resolucao_invalida(invalida):
    with pytest.raises(ValueError):
        parse_resolucao(invalida)


def test_parser_rejeita_resolucao_invalida():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["--pasta", ".", "--saida", "x.mp4", "--resolucao", "720x1280"])


@pytest.mark.parametrize("invalido", ["1.5", "-0.1", "2"])
def test_parser_rejeita_vol_trilha_fora_de_0_1(invalido):
    with pytest.raises(SystemExit):
        build_parser().parse_args(["--pasta", ".", "--saida", "x.mp4", "--vol-trilha", invalido])


def test_parser_aceita_vol_trilha_limites():
    for v in ("0", "1", "0.14"):
        args = build_parser().parse_args(["--pasta", ".", "--saida", "x.mp4", "--vol-trilha", v])
        assert args.vol_trilha == float(v)
