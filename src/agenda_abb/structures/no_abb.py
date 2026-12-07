from __future__ import annotations
from dataclasses import dataclass
from agenda_abb.domain.contato import Contato


@dataclass
class NoABB:
    contato: Contato
    esquerda: NoABB | None = None
    direita: NoABB | None = None