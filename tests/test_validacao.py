"""Validadores puros: nome ASCII, prompt 6 camadas, STYLE LOCK."""
from validacao import eh_nome_referencia_ascii, style_lock_presente, validar_prompt_6_camadas

STYLE_LOCK = "Matte Canson colored paper cutouts with short crisp dark drop shadows"

PROMPT_OK = """[1. FORMAT & DURATION]
10-second vertical 9:16 video. A paper guitarist plays.
[2. STYLE LOCK & IDENTITY]
Matte Canson colored paper cutouts with short crisp dark drop shadows
Character: Acoustic guitarist in ochre paper jacket.
[3. SETTING & LIGHTING]
Cozy warm studio room. Soft overhead tungsten light.
[4. TIMED ACTION BEATS (0-10s)]
0-3s: Right forearm pivots rigidly strumming.
3-7s: Boot taps cleanly flat to the floor on each beat.
7-10s: Gentle head nod in rhythm, holding clean frame.
[5. CAMERA & MOTION LANGUAGE]
Locked-off static front camera (tripod), 12fps stop-motion cadence.
[6. AMBIENT SOUND & STRICT CONSTRAINTS]
Ambient sound cue: Warm acoustic guitar strum.
STRICT CONSTRAINTS: Keep bottom 25% darker for subtitles. Strictly NO text, NO letters, NO watermarks, NO extra fingers.
"""


def test_nome_ascii_aceita_ref_c01():
    assert eh_nome_referencia_ascii("ref_c01.jpg")
    assert eh_nome_referencia_ascii("ref-c02.png")
    assert eh_nome_referencia_ascii("cena_10.webp")


def test_nome_ascii_rejeita_acentos_espacos():
    assert not eh_nome_referencia_ascii("referência c01.jpg")
    assert not eh_nome_referencia_ascii("ref c01.jpg")
    assert not eh_nome_referencia_ascii("ref_c01")
    assert not eh_nome_referencia_ascii("")
    assert not eh_nome_referencia_ascii("ref_c01.bmp")  # extensão não suportada
    assert not eh_nome_referencia_ascii("ação.jpg")


def test_prompt_6_camadas_ok():
    assert validar_prompt_6_camadas(PROMPT_OK) == []


def test_prompt_6_camadas_aponta_faltas():
    erros = validar_prompt_6_camadas("10-second video, sem camadas.")
    assert any("camada [1." in e for e in erros)
    assert any("camada [6." in e for e in erros)
    assert any("batida 0-3s" in e for e in erros)
    assert any("25% inferiores" in e for e in erros)
    assert validar_prompt_6_camadas("") == ["prompt vazio"]


def test_prompt_sem_reserva_inferior_e_rejeitado():
    sem_zona = PROMPT_OK.replace("Keep bottom 25% darker", "Keep the frame clean")
    assert any("25% inferiores" in e for e in validar_prompt_6_camadas(sem_zona))


def test_style_lock_verbatim():
    assert style_lock_presente(PROMPT_OK, STYLE_LOCK)
    assert not style_lock_presente(PROMPT_OK, STYLE_LOCK.replace("Matte", "Glossy"))
    assert not style_lock_presente(PROMPT_OK, "")
    assert not style_lock_presente("", STYLE_LOCK)
