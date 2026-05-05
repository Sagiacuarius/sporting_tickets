# domain/interfaces.py
#
# INTERFACES (también llamadas Ports en arquitectura hexagonal).
#
# Son contratos abstractos que definen QUÉ debe hacer cada componente,
# sin decir CÓMO lo hace.
#
# Ventaja clave: el caso de uso solo conoce la interfaz.
# Si mañana reemplazás Playwright por una API REST de Sporting,
# creás una nueva clase que implemente ScraperPort y listo —
# el resto del código no se toca.

from abc import ABC, abstractmethod
from typing import Optional
from domain.entities import Jogo


class JogoScraperPort(ABC):
    """
    Contrato que debe cumplir cualquier implementación de scraping.

    ABC = Abstract Base Class. No se puede instanciar directamente.
    Cualquier clase que herede de esta DEBE implementar get_jogo_atual().
    """

    @abstractmethod
    async def get_jogo_atual(self) -> Optional[Jogo]:
        """
        Obtiene el partido actual con todos sus datos.
        Retorna None si no hay partido disponible.
        """
        ...

    @abstractmethod
    async def get_link_compra(self, jogo: Jogo) -> Optional[str]:
        """
        Hace click en el botón de compra y captura la URL resultante.
        Solo se llama cuando bilhetes_disponiveis == True.
        """
        ...
