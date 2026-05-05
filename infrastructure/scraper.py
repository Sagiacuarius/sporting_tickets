# infrastructure/scraper.py
#
# CAPA DE INFRAESTRUCTURA — Los detalles técnicos concretos.
#
# Aquí vive Playwright. Esta es la única capa que sabe cómo
# abrir un browser, hacer click y leer el HTML.
#
# Implementa JogoScraperPort (el contrato del dominio).
# Si mañana Playwright cambia su API, solo tocás este archivo.
#
# Regla: la infraestructura conoce el dominio, pero el dominio
# NO conoce la infraestructura.

from playwright.async_api import async_playwright, Page
from typing import Optional
from domain.entities import Jogo, Equipa, EstadoVenda
from domain.interfaces import JogoScraperPort
import logging

logger = logging.getLogger(__name__)

BASE_URL = "https://tickets.sporting.pt/pt"

def _parsear_estado(label: str) -> EstadoVenda:
    """
    Convierte el texto del botón al enum EstadoVenda.
    Función auxiliar privada (prefijo _).
    """
    label_lower = label.lower()
    if "esgotado" in label_lower:
        return EstadoVenda.ESGOTADO
    if "comprar" in label_lower or "venda" in label_lower:
        return EstadoVenda.DISPONIVEL
    if "prioridade" in label_lower:
        return EstadoVenda.PRIORIDADE_SOCIOS
    if "brevemente" in label_lower:
        return EstadoVenda.BREVEMENTE
    return EstadoVenda.DESCONHECIDO


async def _extraer_datos_pagina(page: Page) -> Optional[Jogo]:
    """
    Extrae todos los datos del partido desde la página ya cargada.
    Función auxiliar privada — no forma parte de la interfaz pública.
    """
    try:
        await page.wait_for_selector("next-games", timeout=15000)
    except Exception:
        logger.error("No se encontró el componente next-games en la página.")
        return None

    # Competición
    comp_el = await page.query_selector(".scp-font-regular.flex-grow-1")
    competicao = (await comp_el.inner_text()).strip() if comp_el else None

    # Hora
    hora_el = await page.query_selector(".game-time span")
    hora = (await hora_el.inner_text()).strip() if hora_el else None

     # ── Fecha desde el calendario ──────────────────────────────────────
    # El día seleccionado tiene data-date="YYYY-M-D" (mes y día sin cero)
    fecha_el = await page.query_selector(
        ".p-datepicker-day-selected[data-date]"
    )
    data_hora = None
    if fecha_el and hora:
        raw = await fecha_el.get_attribute("data-date")
        
        if raw:
            partes = raw.split("-")          
            ano = partes[0]
            mes = str(int(partes[1]) + 1).zfill(2) 
            dia = partes[2].zfill(2)        
            data_hora = f"{ano}-{mes}-{dia}T{hora}:00"
           

    # Equipos con logos
    clubs = await page.query_selector_all(".game-club")
    equipas = []
    for club in clubs[:2]:
        nombre_el = await club.query_selector("span.scp-font-regular")
        img_el = await club.query_selector("img")
        nombre = (await nombre_el.inner_text()).strip() if nombre_el else "Desconocido"
        logo = await img_el.get_attribute("src") if img_el else None
        equipas.append(Equipa(nome=nombre, logo_url=logo))

    if len(equipas) < 2:
        logger.warning("No se pudieron extraer ambos equipos.")
        return None

    # Badges
    badge_els = await page.query_selector_all(".game-badge")
    badges = [(await b.inner_text()).strip() for b in badge_els]

    # Estado del botón
    btn = await page.query_selector("next-games p-button button")
    estado_venda = EstadoVenda.DESCONHECIDO

    if btn:
        label_el = await btn.query_selector(".p-button-label")
        label = (await label_el.inner_text()).strip() if label_el else ""
        estado_venda = _parsear_estado(label)

    # Estadio (si es jogo fora, el estadio es del equipo casa)
    estadio = "Estádio José Alvalade"
    if "Jogo Fora" in badges:
        estadio = f"Estádio do {equipas[0].nome}"

    return Jogo(
        equipa_casa=equipas[0],
        equipa_fora=equipas[1],
        estado_venda=estado_venda,
        competicao=competicao,
        data_hora=data_hora,
        hora=hora,
        estadio=estadio,
        badges=badges,
    )


class PlaywrightScraper(JogoScraperPort):
    """
    Implementación concreta del JogoScraperPort usando Playwright.

    Esta clase implementa el contrato definido en el dominio.
    La capa de aplicación (use_cases.py) solo conoce JogoScraperPort,
    nunca PlaywrightScraper directamente.
    """

    async def get_jogo_atual(self) -> Optional[Jogo]:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()

            try:
                await page.goto(BASE_URL, wait_until="networkidle", timeout=30000)
                jogo = await _extraer_datos_pagina(page)
                return jogo
            except Exception as e:
                logger.error(f"Error al obtener el partido: {e}")
                return None
            finally:
                await browser.close()

    async def get_link_compra(self, jogo: Jogo) -> Optional[str]:
        """
        Abre el browser, hace click en 'Comprar bilhetes' y captura la URL.
        Solo se llama cuando bilhetes_disponiveis == True.
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()

            try:
                await page.goto(BASE_URL, wait_until="networkidle", timeout=30000)
                await page.wait_for_selector(
                    "next-games p-button button:not([disabled])",
                    timeout=10000
                )

                btn = await page.query_selector(
                    "next-games p-button button:not([disabled])"
                )
                if not btn:
                    return None

                async with page.expect_navigation(
                    wait_until="networkidle",
                    timeout=10000
                ):
                    await btn.click()

                return page.url

            except Exception as e:
                logger.error(f"Error al obtener link de compra: {e}")
                # Aunque falle la navegación, la URL puede haber cambiado
                return page.url if page.url != BASE_URL else None
            finally:
                await browser.close()
