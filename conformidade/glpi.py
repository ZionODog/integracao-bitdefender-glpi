"""Cliente mínimo da API REST do GLPI."""
import html

import requests

TIMEOUT = 30
POR_PAGINA = 1000


class GlpiClient:
    """Use com `with`: a sessão do GLPI é aberta na entrada e encerrada na saída."""

    def __init__(self, url: str, app_token: str, user_token: str, ca: str | bool = True,
                 sessao: requests.Session | None = None):
        self._url = url
        self._user_token = user_token
        self._sessao = sessao or requests.Session()
        self._sessao.verify = ca
        self._sessao.headers["App-Token"] = app_token

    def __enter__(self) -> "GlpiClient":
        resposta = self._sessao.get(
            f"{self._url}/initSession", timeout=TIMEOUT,
            headers={"Authorization": f"user_token {self._user_token}"},
        )
        resposta.raise_for_status()
        self._sessao.headers["Session-Token"] = resposta.json()["session_token"]
        return self

    def __exit__(self, *_) -> None:
        self._sessao.get(f"{self._url}/killSession", timeout=TIMEOUT)

    def computadores(self) -> list[dict]:
        inicio, itens = 0, []
        while True:
            resposta = self._sessao.get(f"{self._url}/Computer/", timeout=TIMEOUT, params={
                "expand_dropdowns": "true", "range": f"{inicio}-{inicio + POR_PAGINA - 1}",
            })
            resposta.raise_for_status()
            pagina = resposta.json()
            itens += [{
                "nome": c.get("name") or "",
                "unidade": html.unescape(str(c.get("entities_id") or "")),
            } for c in pagina]
            if resposta.status_code != 206 or not pagina:  # 206: ainda há mais páginas
                return itens
            inicio += POR_PAGINA
