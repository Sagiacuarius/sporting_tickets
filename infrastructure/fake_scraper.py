# infrastructure/fake_scraper.py
from domain.entities import Jogo, Equipa, EstadoVenda
from domain.interfaces import JogoScraperPort

class FakeScraper(JogoScraperPort):
    async def get_jogo_atual(self):
        return Jogo(
            equipa_casa=Equipa(nome="Sporting CP", logo_url="https://example.com/scp.png"),
            equipa_fora=Equipa(nome="SL Benfica", logo_url="https://example.com/slb.png"),
            estado_venda=EstadoVenda.DISPONIVEL,
            competicao="Liga Portugal Betclic",
            hora="20:30",
            estadio="Estádio José Alvalade",
            badges=["Futebol"],
        )

    async def get_link_compra(self, jogo):
        return "https://tickets.sporting.pt/pt/evento/MND1LPOVOV1T"