# domain/entities.py
#
# CAPA DE DOMINIO — El corazón de la aplicación.
#
# Aquí viven los objetos que representan conceptos del negocio.
# Esta capa NO sabe nada de FastAPI, Playwright, HTTP ni bases de datos.
# Es Python puro. Si mañana cambiás de Playwright a Selenium,
# o de FastAPI a Django, esta capa NO cambia.
#
# Regla de oro: el dominio no importa nada de afuera.

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class EstadoVenda(str, Enum):
    """
    Los posibles estados de venta de un partido.
    Usamos Enum para que no haya "strings mágicos" en el código.
    En vez de comparar txt == "Esgotado", comparamos con EstadoVenda.ESGOTADO.
    """
    DISPONIVEL = "À venda"
    ESGOTADO = "Esgotado"
    PRIORIDADE_SOCIOS = "Prioridade Sócios"
    BREVEMENTE = "Brevemente"
    DESCONHECIDO = "Desconhecido"


@dataclass
class Equipa:
    """
    Representa un equipo de fútbol.
    dataclass genera automáticamente __init__, __repr__, __eq__.
    """
    nome: str
    logo_url: Optional[str] = None


@dataclass
class Jogo:
    """
    Representa un partido — la entidad central del dominio.

    Notar que link_compra es Optional: puede no existir si
    el partido está esgotado o no está a la venta todavía.
    """
    equipa_casa: Equipa
    equipa_fora: Equipa
    estado_venda: EstadoVenda
    competicao: Optional[str] = None
    data_hora: Optional[str] = None
    estadio: Optional[str] = None
    hora: Optional[str] = None
    badges: list[str] = field(default_factory=list)
    link_compra: Optional[str] = None

    @property
    def nome(self) -> str:
        """Nombre legible del partido."""
        return f"{self.equipa_casa.nome} vs {self.equipa_fora.nome}"

    @property
    def bilhetes_disponiveis(self) -> bool:
        """
        Regla de negocio: los billetes están disponibles si el estado
        es DISPONIVEL o PRIORIDADE_SOCIOS.
        Esta lógica vive en el dominio, no en la API ni en el scraper.
        """
        return self.estado_venda in (
            EstadoVenda.DISPONIVEL,
            EstadoVenda.PRIORIDADE_SOCIOS
        )

    @property
    def es_jogo_fora(self) -> bool:
        """El Sporting juega de visitante."""
        return "Jogo Fora" in self.badges
