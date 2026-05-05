# api/schemas.py
#
# SCHEMAS — Los modelos de entrada y salida de la API.
#
# Pydantic valida automáticamente los tipos.
# Si un campo llega como string cuando debería ser bool,
# FastAPI rechaza el request con un error claro.
#
# Importante: estos schemas son DISTINTOS a las entidades del dominio.
# Las entidades son para la lógica interna.
# Los schemas son para la comunicación HTTP (lo que ve n8n).

from pydantic import BaseModel
from typing import Optional


class EquipaSchema(BaseModel):
    nome: str
    logo_url: Optional[str] = None


class JogoResponse(BaseModel):
    """
    Lo que devuelve la API a n8n.
    Todos los campos que necesitás en tu workflow.
    """
    jogo: str                          # "SL Benfica vs Sporting CP"
    competicao: Optional[str]
    equipa_casa: EquipaSchema
    equipa_fora: EquipaSchema
    data_hora: Optional[str]
    hora: Optional[str]
    estadio: Optional[str]
    estado_venda: str
    bilhetes_disponiveis: bool
    link_compra: Optional[str]
    badges: list[str]


class StatusResponse(BaseModel):
    """Respuesta simple para el healthcheck."""
    status: str
    version: str = "1.0.0"
