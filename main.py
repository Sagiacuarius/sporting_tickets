# main.py
import sys
import asyncio

# 🔧 CRÍTICO para Windows: permite que Playwright lance subprocesos
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI
from infrastructure.scraper import PlaywrightScraper  # ← volvemos a importar el real
from application.use_cases import VerificarBilhetesUseCase
from api.routes import router

# Inyección de dependencias: ahora con el scraper real
scraper = PlaywrightScraper()
use_case = VerificarBilhetesUseCase(scraper)

app = FastAPI(
    title="Sporting Tickets API",
    description="Microservicio para verificar entradas del Sporting (scraping real con Playwright)",
    version="1.0.0"
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)