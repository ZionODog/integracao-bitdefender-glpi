"""Compara o inventário (GLPI) com o que o antivírus enxerga."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Divergencias:
    sem_antivirus: list[str]
    fora_do_inventario: list[str]


def normalizar(nome: str) -> str:
    """'pc-01.empresa.local' e 'PC-01' são a mesma máquina."""
    return nome.strip().split(".")[0].upper()


def comparar(inventario: list[str], antivirus: list[str]) -> Divergencias:
    no_glpi = {normalizar(n) for n in inventario} - {""}
    no_av = {normalizar(n) for n in antivirus} - {""}
    return Divergencias(sorted(no_glpi - no_av), sorted(no_av - no_glpi))
