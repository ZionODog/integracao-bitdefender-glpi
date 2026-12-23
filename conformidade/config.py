import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    bitdefender_url: str
    bitdefender_api_key: str
    bitdefender_grupo: str
    glpi_url: str
    glpi_app_token: str
    glpi_user_token: str
    # True usa as CAs do sistema; um caminho aponta para a CA interna da empresa.
    glpi_ca: str | bool = True

    def __repr__(self) -> str:  # evita que chaves apareçam em logs e tracebacks
        return f"Config(bitdefender_url={self.bitdefender_url!r}, glpi_url={self.glpi_url!r})"

    @classmethod
    def do_ambiente(cls) -> "Config":
        load_dotenv()
        nomes = {
            "bitdefender_url": "BITDEFENDER_URL", "bitdefender_api_key": "BITDEFENDER_API_KEY",
            "bitdefender_grupo": "BITDEFENDER_GRUPO_ID", "glpi_url": "GLPI_URL",
            "glpi_app_token": "GLPI_APP_TOKEN", "glpi_user_token": "GLPI_USER_TOKEN",
        }
        faltando = [env for env in nomes.values() if not os.getenv(env)]
        if faltando:
            raise SystemExit(f"Variáveis ausentes no .env: {', '.join(faltando)}")
        valores = {campo: os.environ[env].rstrip("/") for campo, env in nomes.items()}
        return cls(**valores, glpi_ca=os.getenv("GLPI_CA_BUNDLE") or True)
