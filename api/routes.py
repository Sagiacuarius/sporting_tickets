# api/routes.py
from fastapi import APIRouter, HTTPException, Depends
from api.schemas import JogoResponse, EquipaSchema, StatusResponse
from application.use_cases import VerificarBilhetesUseCase
from domain.interfaces import JogoScraperPort

router = APIRouter()


def _jogo_to_response(jogo) -> JogoResponse:
    return JogoResponse(
        jogo=jogo.nome,
        competicao=jogo.competicao,
        equipa_casa=EquipaSchema(
            nome=jogo.equipa_casa.nome,
            logo_url=jogo.equipa_casa.logo_url
        ),
        equipa_fora=EquipaSchema(
            nome=jogo.equipa_fora.nome,
            logo_url=jogo.equipa_fora.logo_url
        ),
        data_hora=jogo.data_hora,
        hora=jogo.hora,
        estadio=jogo.estadio,
        estado_venda=jogo.estado_venda.value,
        bilhetes_disponiveis=jogo.bilhetes_disponiveis,
        link_compra=jogo.link_compra,
        badges=jogo.badges
    )


def get_use_case() -> VerificarBilhetesUseCase:
    """Dependencia que inyecta el caso de uso desde main.py"""
    from main import use_case
    return use_case


@router.get("/health", response_model=StatusResponse)
async def health():
    return StatusResponse(status="ok")


@router.get("/tickets", response_model=JogoResponse)
async def get_tickets(use_case: VerificarBilhetesUseCase = Depends(get_use_case)):
    """
    Endpoint principal.
    Retorna el partido actual con estado de venta y link de compra si disponible.
    """
    jogo = await use_case.execute()

    if jogo is None:
        raise HTTPException(
            status_code=404,
            detail="No se encontró ningún partido en la página."
        )

    return _jogo_to_response(jogo)