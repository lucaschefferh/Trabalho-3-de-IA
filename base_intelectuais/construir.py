"""Constrói intelectuais.bcm a partir de dados.py. Uso: python3 -I construir.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "comum"))

import gerar as g  # noqa: E402
from bcm import Base, ler  # noqa: E402
from dados import CONTRIBUICOES, EPOCAS, GRANDE_AREA, PESSOAS, REGIOES

SAIDA = Path(__file__).with_name("intelectuais.bcm")

PERGUNTAS = {
    g.V_AREA: "Quais áreas do conhecimento mais lhe interessam? (marque uma ou mais)",
    g.V_EPOCA: "De qual época você prefere conhecer um pensador?",
    g.V_REGIAO: "De qual região do mundo você prefere que seja o pensador?",
    g.V_CONTRIB: "Que tipo de contribuição lhe interessa? (marque uma ou mais)",
    g.V_MULHER: "Você quer dar destaque a pensadoras mulheres?",
    g.V_NOBEL: "Você quer alguém que tenha ganhado o Prêmio Nobel?",
    g.V_VIVO: "Você quer um pensador que ainda esteja vivo?",
}

ABERTURA = [
    "Recomendador de Intelectuais",
    "",
    "Responda sobre suas áreas de interesse, época, região e tipo de",
    "contribuição. O sistema recomenda cientistas, filósofos e pensadores,",
    "indicando também a obra principal e a contribuição de cada um.",
    "",
    "Dica: quanto mais critérios coincidirem, maior a confiança da indicação.",
]


def construir() -> Base:
    b = Base("Recomendador de Intelectuais",
             "Trabalho 3 - Fundamentos da Inteligência Artificial - Lucas Scheffer Hundsdorfer e Gabriel Lima Scheffler",
             ABERTURA)
    areas = sorted(GRANDE_AREA)
    b.var(g.V_AREA, multi=True, valores=areas)
    b.var(g.V_EPOCA, valores=EPOCAS)
    b.var(g.V_REGIAO, valores=REGIOES)
    b.var(g.V_CONTRIB, multi=True, valores=CONTRIBUICOES)
    for v in (g.V_MULHER, g.V_NOBEL, g.V_VIVO):
        b.var(v)  # lógicas Sim/Não
    b.var(g.V_GRANDE, multi=True, valores=sorted(set(GRANDE_AREA.values())))
    b.var(g.V_REC, multi=True, valores=[p["nome"] for p in PESSOAS])
    b.var(g.V_OBRA, multi=True, valores=[p["obra"] for p in PESSOAS])
    b.var(g.V_RESUMO, multi=True, valores=[p["resumo"] for p in PESSOAS])

    for nome, premissas, conclusao in g.montar_regras():
        b.regra(nome, premissas, conclusao)

    for var, texto in PERGUNTAS.items():
        b.perguntas[b._var_por_nome[var]] = texto
    b.objetivos = [b._var_por_nome[v] for v in (g.V_REC, g.V_OBRA, g.V_RESUMO)]
    return b


def main():
    b = construir()
    b.salvar(SAIDA)
    r = ler(SAIDA.read_bytes())  # autoverificação: releitura estrita
    print(f"{SAIDA.name}: {SAIDA.stat().st_size} bytes | variáveis {len(r['vars'])}, "
          f"valores {len(r['valores'])}, regras {len(r['regras'])}, "
          f"premissas {len(r['tails'])}, perguntas {len(r['perguntas'])}, objetivos {len(r['objetivos'])}")


if __name__ == "__main__":
    main()
