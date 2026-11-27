"""Constrói filmes.bcm a partir de dados.py. Uso: python3 construir.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "comum"))

import gerar as g  # noqa: E402
from bcm import Base, ler  # noqa: E402
from dados import (CLASSIFICACOES, DECADAS, DURACOES, ERAS, FILMES, GENEROS,  # noqa: E402
                   OCASIOES, ORIGENS, TONS)

SAIDA = Path(__file__).with_name("filmes.bcm")

PERGUNTAS = {
    g.V_GENERO: "Quais gêneros de filme você quer assistir? (marque um ou mais)",
    g.V_TOM: "Que clima você procura no filme? (marque um ou mais)",
    g.V_DECADA: "De que época você prefere o filme?",
    g.V_ORIGEM: "De qual origem você prefere o filme? (marque um ou mais)",
    g.V_DURACAO: "Qual a duração que você aceita assistir?",
    g.V_OCASIAO: "Com quem você vai assistir?",
    g.V_CLASSIF: "Qual a classificação indicativa máxima que você aceita?",
    g.V_ATOR: "Tem algum ator ou atriz favorito? (marque quantos quiser)",
    g.V_DIRETOR: "Tem algum diretor favorito? (marque quantos quiser)",
    g.V_OSCAR: "Você quer um filme que tenha ganhado Oscar?",
    g.V_REAL: "Você quer um filme baseado em fatos reais?",
}

ABERTURA = [
    "Recomendador de Filmes",
    "",
    "Responda sobre gênero, clima, época, origem, duração, ocasião e",
    "preferências de elenco e direção. O sistema recomenda filmes",
    "nacionais e internacionais, com sinopse e ficha técnica.",
    "",
    "Quanto mais critérios coincidirem, maior a confiança da indicação.",
]


def construir() -> Base:
    b = Base("Recomendador de Filmes",
             "Trabalho 3 - Fundamentos da Inteligência Artificial - Lucas Scheffer Hundsdorfer e Gabriel Lima Scheffler",
             ABERTURA)
    b.var(g.V_GENERO, multi=True, valores=GENEROS)
    b.var(g.V_TOM, multi=True, valores=TONS)
    b.var(g.V_DECADA, valores=DECADAS)
    b.var(g.V_ORIGEM, multi=True, valores=ORIGENS)
    b.var(g.V_DURACAO, valores=DURACOES)
    b.var(g.V_OCASIAO, valores=OCASIOES)
    b.var(g.V_CLASSIF, valores=CLASSIFICACOES)
    b.var(g.V_ATOR, multi=True, valores=g.atores())
    b.var(g.V_DIRETOR, multi=True, valores=g.diretores())
    b.var(g.V_OSCAR)
    b.var(g.V_REAL)
    b.var(g.V_ERA, multi=True, valores=ERAS)
    b.var(g.V_REC, multi=True, valores=[f["titulo"] for f in FILMES])
    b.var(g.V_SINOPSE, multi=True, valores=[g.sinopse(f) for f in FILMES])
    b.var(g.V_FICHA, multi=True, valores=[g.ficha(f) for f in FILMES])

    for nome, premissas, conclusao in g.montar_regras():
        b.regra(nome, premissas, conclusao)
    for var, texto in PERGUNTAS.items():
        b.perguntas[b._var_por_nome[var]] = texto
    b.objetivos = [b._var_por_nome[v] for v in (g.V_REC, g.V_SINOPSE, g.V_FICHA)]
    return b


def main():
    b = construir()
    b.salvar(SAIDA)
    r = ler(SAIDA.read_bytes())
    print(f"{SAIDA.name}: {SAIDA.stat().st_size} bytes | variáveis {len(r['vars'])}, "
          f"valores {len(r['valores'])}, regras {len(r['regras'])}, premissas {len(r['tails'])}, "
          f"perguntas {len(r['perguntas'])}, objetivos {len(r['objetivos'])}")


if __name__ == "__main__":
    main()
