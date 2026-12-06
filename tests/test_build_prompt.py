"""Testes do construtor e validador CLI de prompts 6 camadas (bin/build_prompt.py)."""
from pathlib import Path

import pytest

import build_prompt as bp
from validacao import style_lock_presente, validar_prompt_6_camadas


def test_carregar_style_locks_tem_todos_os_10_modos():
    modos = bp.carregar_style_locks()
    esperados = {
        "2D-PAPEL", "2D-TINTA", "2D-VOX", "2D-CLASSICO", "2D-PIXEL",
        "2.5D-CHIAROSCURO", "2.5D-CARTOON3D",
        "3D-CINEMA", "3D-CLAY", "REALISTA-ACAO",
    }
    assert set(modos.keys()) == esperados
    for codigo, info in modos.items():
        assert len(info["style_lock"]) > 40, f"STYLE LOCK curto demais para {codigo}"


def test_listar_modos_retorna_0(capsys):
    assert bp.main(["--listar-modos"]) == 0
    out = capsys.readouterr().out
    assert "2D-CLASSICO" in out
    assert "REALISTA-ACAO" in out
    assert "2.5D-CHIAROSCURO" in out


def test_gerar_prompt_valido_e_salvar(tmp_path):
    saida = tmp_path / "prompt_seg1.txt"
    rc = bp.main([
        "--modo", "3D-CINEMA",
        "--tema", "Dois patinhos pulando em poça arco-íris",
        "--personagem", "Lili com laço vermelho e Bento com boné azul",
        "--referencia", "ref_patinhos_01.jpg",
        "--saida", str(saida),
    ])
    assert rc == 0
    texto = saida.read_text(encoding="utf-8")
    assert validar_prompt_6_camadas(texto) == []
    lock = bp.carregar_style_locks()["3D-CINEMA"]["style_lock"]
    assert style_lock_presente(texto, lock)
    # Valida o arquivo salvo pelo próprio CLI
    assert bp.main(["--validar", str(saida)]) == 0


def test_segmento_continuacao_injeta_resume_from_snapshot_id(capsys):
    rc = bp.main([
        "--modo", "2.5D-CHIAROSCURO",
        "--tema", "Noivos sob vitral dourado na catedral",
        "--segmento", "2/3",
    ])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Continuation segment 2 of 3" in out
    assert "resume_from_snapshot_id" in out
    assert validar_prompt_6_camadas(out) == []


def test_referencia_nao_ascii_retorna_2():
    rc = bp.main([
        "--modo", "2D-PAPEL",
        "--tema", "Banda de papel",
        "--referencia", "foto_ação.jpg",
    ])
    assert rc == 2


def test_duracao_acima_de_10s_retorna_2():
    rc = bp.main([
        "--modo", "REALISTA-ACAO",
        "--tema", "Salto no telhado",
        "--duracao", "30",
    ])
    assert rc == 2


def test_modo_invalido_retorna_2():
    assert bp.main(["--modo", "4D-FAKE", "--tema", "Teste"]) == 2


def test_validar_arquivo_invalido_retorna_1(tmp_path):
    ruim = tmp_path / "ruim.txt"
    ruim.write_text("prompt incompleto sem camadas", encoding="utf-8")
    assert bp.main(["--validar", str(ruim)]) == 1
