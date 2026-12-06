"""Lip-sync automático a partir dos timestamps por palavra (narracao.json)."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import List, Tuple


class LipSyncTabela:
    """Devolve abertura de boca ('fechada' | 'media' | 'aberta') e piscada natural em qualquer t."""

    def __init__(self, json_path: Path | None) -> None:
        self.intervalos: List[Tuple[float, float]] = []
        if json_path and json_path.exists():
            dados = json.loads(json_path.read_text(encoding="utf-8"))
            for p in dados.get("palavras", []):
                self.intervalos.append((float(p["t0"]), float(p["t1"])))

    def boca_em(self, t_global: float) -> str:
        for t0, t1 in self.intervalos:
            if t0 <= t_global <= t1:
                # Pulsa em ~12 Hz durante a palavra falada (estilo desenho animado clássico)
                fase = math.sin((t_global - t0) * 34.0)
                if fase > 0.25:
                    return "aberta"
                return "media"
            if t0 > t_global:
                break
        return "fechada"

    @staticmethod
    def piscando_em(t_global: float, offset: float = 0.0, periodo: float = 3.1) -> bool:
        ciclo = (t_global + offset) % periodo
        return ciclo < 0.16
