# application/use_cases.py
#
# CASOS DE USO — La capa que orquesta el flujo de la aplicación.
#
# Esta capa responde a la pregunta: ¿Qué hace la aplicación?
# - "Verificar si hay entradas disponibles"
# - "Obtener el link de compra de un partido"
#
# El caso de uso CONOCE el dominio (entities, interfaces)
# pero NO conoce FastAPI ni Playwright.
# Solo habla con abstracciones (interfaces).
#
# Esto permite testear la lógica sin levantar un browser.

from typing import Optional
from domain.entities import Jogo, EstadoVenda
from domain.interfaces import JogoScraperPort
import logging

logger = logging.getLogger(__name__)


class VerificarBilhetesUseCase:
    """
    Caso de uso: Verificar disponibilidad de billetes para el partido actual.

    Recibe el scraper como dependencia (Dependency Injection).
    No sabe si es Playwright, Selenium, o una API — solo llama al contrato.
    """

    def __init__(self, scraper: JogoScraperPort):
        # Inyección de dependencia: recibimos la implementación concreta
        # pero la guardamos como el tipo abstracto (JogoScraperPort).
        self.scraper = scraper

    async def execute(self) -> Optional[Jogo]:
        """
        Flujo principal:
        1. Obtener datos del partido actual
        2. Si hay billetes disponibles, obtener el link de compra
        3. Retornar el partido completo (o None si no hay partido)
        """
        logger.info("Iniciando verificación de billetes...")

        # Paso 1: obtener partido
        jogo = await self.scraper.get_jogo_atual()

        if jogo is None:
            logger.warning("No se encontró ningún partido en la página.")
            return None

        logger.info(f"Partido encontrado: {jogo.nome} | Estado: {jogo.estado_venda}")

        # Paso 2: si hay billetes, buscar el link
        # Esta es una REGLA DE NEGOCIO: solo buscar el link si está disponible.
        # Vive aquí, no en el scraper ni en la API.
        if jogo.bilhetes_disponiveis:
            logger.info("Billetes disponibles — obteniendo link de compra...")
            link = await self.scraper.get_link_compra(jogo)
            jogo.link_compra = link
            logger.info(f"Link de compra: {link}")
        else:
            logger.info(f"Billetes no disponibles. Estado: {jogo.estado_venda}")

        return jogo


class MonitorearBilhetesUseCase:
    """
    Caso de uso: Monitorear continuamente hasta que haya billetes.

    Útil para correr en background y notificar cuando aparezcan entradas.
    Encapsula el loop de polling — la API no necesita saber de esto.
    """

    def __init__(
        self,
        scraper: JogoScraperPort,
        intervalo_segundos: int = 60,
        max_intentos: int = 100
    ):
        self.scraper = scraper
        self.intervalo = intervalo_segundos
        self.max_intentos = max_intentos
        self._verificar = VerificarBilhetesUseCase(scraper)

    async def execute(self) -> Optional[Jogo]:
        """
        Polling hasta encontrar billetes disponibles.
        Retorna el partido cuando hay billetes, o None si agotó los intentos.
        """
        import asyncio

        for intento in range(1, self.max_intentos + 1):
            logger.info(f"[Intento {intento}/{self.max_intentos}]")

            jogo = await self._verificar.execute()

            if jogo and jogo.bilhetes_disponiveis and jogo.link_compra:
                logger.info(f"✅ ¡Billetes encontrados! URL: {jogo.link_compra}")
                return jogo

            logger.info(f"⏳ Sin billetes. Reintentando en {self.intervalo}s...")
            await asyncio.sleep(self.intervalo)

        logger.warning("Se agotaron los intentos sin encontrar billetes.")
        return None
