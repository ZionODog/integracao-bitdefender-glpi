import argparse
import csv
import sys

from .bitdefender import BitdefenderClient, varredura_atrasada
from .config import Config
from .cruzamento import comparar
from .glpi import GlpiClient


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="conformidade", description="Relatório de conformidade do antivírus, em CSV.")
    parser.add_argument("--varrer", action="store_true",
                        help="inicia a varredura nas máquinas atrasadas (sem isso, só relata)")
    args = parser.parse_args()

    config = Config.do_ambiente()
    antivirus = BitdefenderClient(config.bitdefender_url, config.bitdefender_api_key)
    endpoints = list(antivirus.endpoints(config.bitdefender_grupo))
    with GlpiClient(config.glpi_url, config.glpi_app_token, config.glpi_user_token, config.glpi_ca) as glpi:
        inventario = glpi.computadores()

    atrasados = [e for e in endpoints if varredura_atrasada(e)]
    divergencias = comparar([c["nome"] for c in inventario], [e["name"] for e in endpoints])

    saida = csv.writer(sys.stdout)
    saida.writerow(["maquina", "situacao"])
    saida.writerows([e["name"], "varredura atrasada"] for e in atrasados)
    saida.writerows([n, "sem antivirus"] for n in divergencias.sem_antivirus)
    saida.writerows([n, "fora do inventario"] for n in divergencias.fora_do_inventario)

    if args.varrer and atrasados:
        antivirus.iniciar_varredura([e["id"] for e in atrasados])
        print(f"Varredura iniciada em {len(atrasados)} máquina(s).", file=sys.stderr)


if __name__ == "__main__":
    main()
