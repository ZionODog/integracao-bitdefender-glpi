from datetime import datetime, timezone

import pytest
import requests

from conformidade.bitdefender import BitdefenderClient, ErroBitdefender, varredura_atrasada
from conformidade.config import Config
from conformidade.cruzamento import comparar
from conformidade.glpi import GlpiClient

AGORA = datetime(2026, 3, 10, 12, tzinfo=timezone.utc)


class Resposta:
    def __init__(self, corpo, status_code=200):
        self._corpo, self.status_code = corpo, status_code

    def json(self):
        return self._corpo

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))


class SessaoFalsa:
    """Devolve as respostas na ordem e guarda o que foi pedido."""

    def __init__(self, *respostas):
        self.respostas, self.pedidos = list(respostas), []
        self.headers, self.auth, self.verify = {}, None, None

    def _responder(self, url, **kwargs):
        self.pedidos.append((url, kwargs))
        return self.respostas.pop(0)

    get = post = _responder


def test_percorre_todas_as_paginas():
    sessao = SessaoFalsa(
        Resposta({"result": {"items": [{"id": "1"}], "pagesCount": 2}}),
        Resposta({"result": {"items": [{"id": "2"}], "pagesCount": 2}}),
    )
    client = BitdefenderClient("https://av.exemplo", "chave", sessao)
    assert [e["id"] for e in client.endpoints("grupo")] == ["1", "2"]
    assert [p[1]["json"]["params"]["page"] for p in sessao.pedidos] == [1, 2]


def test_erro_jsonrpc_com_http_200_vira_excecao():
    client = BitdefenderClient("https://av.exemplo", "chave", SessaoFalsa(
        Resposta({"error": {"message": "Invalid params"}})))
    with pytest.raises(ErroBitdefender, match="Invalid params"):
        client.iniciar_varredura(["1"])


@pytest.mark.parametrize("ultima,esperado", [
    (None, True),
    ({"date": "2026-03-10T00:00:00Z"}, False),
    ({"date": "2026-03-08T00:00:00Z"}, True),
    ({"date": "2026-03-08T00:00:00"}, True),
])
def test_varredura_atrasada(ultima, esperado):
    assert varredura_atrasada({"lastSuccessfulScan": ultima}, AGORA) is esperado


def test_glpi_pagina_e_encerra_a_sessao():
    sessao = SessaoFalsa(
        Resposta({"session_token": "s"}),
        Resposta([{"name": "PC-1", "entities_id": "Matriz &#62; TI"}], 206),
        Resposta([{"name": "PC-2", "entities_id": None}]),
        Resposta({}),
    )
    with GlpiClient("https://glpi.exemplo", "app", "user", sessao=sessao) as glpi:
        maquinas = glpi.computadores()
    assert [m["nome"] for m in maquinas] == ["PC-1", "PC-2"]
    assert maquinas[0]["unidade"] == "Matriz > TI"
    assert sessao.verify is True
    assert sessao.pedidos[-1][0].endswith("/killSession")


def test_cruzamento_ignora_dominio_e_caixa():
    r = comparar(["PC-01", "PC-02", ""], ["pc-01.empresa.local", "PC-03"])
    assert r.sem_antivirus == ["PC-02"]
    assert r.fora_do_inventario == ["PC-03"]


def test_config_nao_mostra_segredos():
    c = Config("https://a", "SEGREDO1", "g", "https://b", "SEGREDO2", "SEGREDO3")
    assert "SEGREDO" not in repr(c)
