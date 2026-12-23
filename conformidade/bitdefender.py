"""Cliente mínimo da API JSON-RPC do BitDefender GravityZone."""
import uuid
from collections.abc import Iterator
from datetime import datetime, timedelta, timezone

import requests

TIMEOUT = 30


class ErroBitdefender(RuntimeError):
    pass


class BitdefenderClient:
    def __init__(self, url: str, api_key: str, sessao: requests.Session | None = None):
        self._url = f"{url}/api/v1.0/jsonrpc/network"
        self._sessao = sessao or requests.Session()
        self._sessao.auth = (api_key, "")  # a chave é o usuário, com senha vazia

    def _chamar(self, metodo: str, parametros: dict):
        resposta = self._sessao.post(self._url, timeout=TIMEOUT, json={
            "jsonrpc": "2.0", "id": str(uuid.uuid4()), "method": metodo, "params": parametros,
        })
        resposta.raise_for_status()
        corpo = resposta.json()
        if "error" in corpo:  # JSON-RPC devolve erro com HTTP 200
            raise ErroBitdefender(f"{metodo}: {corpo['error'].get('message', 'erro desconhecido')}")
        return corpo["result"]

    def endpoints(self, grupo: str) -> Iterator[dict]:
        pagina = total = 1
        while pagina <= total:
            resultado = self._chamar("getEndpointsList", {
                "parentId": grupo, "page": pagina, "perPage": 100, "isManaged": True,
                "options": {"includeScanLogs": True, "returnProductOutdated": True},
            })
            yield from resultado["items"]
            total = resultado["pagesCount"]
            pagina += 1

    def iniciar_varredura(self, ids: list[str]) -> None:
        self._chamar("createScanTask", {"targetIds": ids, "type": 1, "name": "Varredura automática"})


def varredura_atrasada(endpoint: dict, agora: datetime | None = None, limite=timedelta(days=1)) -> bool:
    """Quem nunca foi varrido também conta como atrasado."""
    ultima = (endpoint.get("lastSuccessfulScan") or {}).get("date")
    if not ultima:
        return True
    data = datetime.fromisoformat(ultima.replace("Z", "+00:00"))
    if data.tzinfo is None:
        data = data.replace(tzinfo=timezone.utc)
    return (agora or datetime.now(timezone.utc)) - data > limite
