# Conformidade de Antivírus: BitDefender + GLPI

Cruza o que o antivírus enxerga (BitDefender GravityZone) com o inventário de TI (GLPI) e aponta, em CSV:

- máquinas com a varredura atrasada há mais de um dia, ou nunca varridas;
- máquinas no inventário sem antivírus;
- máquinas com antivírus fora do inventário.

> Versão pública, revista e sem marca, de um projeto que desenvolvi. Nomes, unidades e dados são fictícios.

## Uso

```bash
python -m venv .venv
.venv\Scripts\activate        # Linux e macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env        # Linux e macOS: cp

python -m conformidade > relatorio.csv    # só relata
python -m conformidade --varrer           # também inicia as varreduras
```

## Decisões técnicas

- **Relatar é o padrão.** Agir nas máquinas exige `--varrer`.
- **Erro com HTTP 200.** A API do BitDefender é JSON-RPC e devolve falhas com status 200. O cliente transforma isso em exceção, para o relatório não sair incompleto em silêncio.
- **TLS sempre verificado.** Para certificado interno, informe a CA em `GLPI_CA_BUNDLE`.
- **Nomes normalizados.** `pc-01.empresa.local` e `PC-01` contam como a mesma máquina.

Testes, com as APIs simuladas: `pip install -r requirements-dev.txt` e `pytest`.

## Limitações

- O cruzamento é pelo nome da máquina: nomes repetidos se confundem. O número de série seria mais confiável.
- Não há nova tentativa automática em falhas de rede.
