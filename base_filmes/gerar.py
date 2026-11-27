"""Regras do recomendador de filmes (sintaxe de produção do Expert SINTA).

Famílias de regras por filme (CNF entre parênteses):
  ator x gênero (90) | ator (80) | diretor (80) | gênero x tom (85) |
  gênero x década (75) | gênero x era (70) | gênero x origem (65) |
  gênero x duração (60) | gênero x ocasião (70) | gênero x classificação (60) |
  Oscar x gênero (85) | fatos reais x gênero (85)
Mais as derivadas década -> era e filme -> sinopse/ficha técnica (encadeamento).
Como o SINTA não tem parênteses, cada combinação vira uma regra.
"""
from pathlib import Path

from dados import (CLASSIFICACOES, DECADAS, DURACOES, ERA_DA_DECADA, ERAS,
                   FILMES, GENEROS, OCASIOES, ORIGENS, TONS)

V_GENERO = "gênero preferido"
V_TOM = "tom desejado"
V_DECADA = "década preferida"
V_ORIGEM = "origem preferida"
V_DURACAO = "duração desejada"
V_OCASIAO = "ocasião"
V_CLASSIF = "classificação máxima aceita"
V_ATOR = "ator ou atriz favorito"
V_DIRETOR = "diretor favorito"
V_OSCAR = "quer filme premiado com Oscar"
V_REAL = "quer filme baseado em fatos reais"
V_ERA = "era do cinema"
V_REC = "filme recomendado"
V_SINOPSE = "sinopse do filme"
V_FICHA = "ficha técnica"


def sinopse(f):
    return f"{f['titulo']}: {f['sinopse']}"


def ficha(f):
    return f"{f['titulo']} ({f['ano']}) · {f['diretor']} · {f['dur']} min · {f['origem']} · classificação {f['classif']}"


def atores():
    return sorted({a for f in FILMES for a in f["atores"]})


def diretores():
    return sorted({f["diretor"] for f in FILMES})


def montar_regras():
    regras = []
    for dec, era in ERA_DA_DECADA.items():
        regras.append((f"{dec} é {era}", [(V_DECADA, dec)], (V_ERA, era, 100)))

    for f in FILMES:
        t = f["titulo"]
        gs = f["generos"]
        g1 = gs[0]
        # ator e diretor
        for a in f["atores"]:
            regras.append((f"{t}: ator {a} e {g1}", [(V_ATOR, a), (V_GENERO, g1)], (V_REC, t, 90)))
            regras.append((f"{t}: ator {a}", [(V_ATOR, a)], (V_REC, t, 80)))
        regras.append((f"{t}: diretor", [(V_DIRETOR, f["diretor"])], (V_REC, t, 80)))
        # gênero x tom (todos os gêneros do filme, tom principal e secundário)
        for g in gs:
            for tom in f["tons"]:
                regras.append((f"{t}: {g} e tom {tom}", [(V_GENERO, g), (V_TOM, tom)], (V_REC, t, 85)))
        # gênero x década / era / origem / duração (dois primeiros gêneros)
        for g in gs[:2]:
            regras.append((f"{t}: {g} e década", [(V_GENERO, g), (V_DECADA, f["decada"])], (V_REC, t, 75)))
            regras.append((f"{t}: {g} e era", [(V_GENERO, g), (V_ERA, ERA_DA_DECADA[f["decada"]])], (V_REC, t, 70)))
            regras.append((f"{t}: {g} e origem", [(V_GENERO, g), (V_ORIGEM, f["origem"])], (V_REC, t, 65)))
            regras.append((f"{t}: {g} e duração", [(V_GENERO, g), (V_DURACAO, f["faixa"])], (V_REC, t, 60)))
            if f["oscar"]:
                regras.append((f"{t}: Oscar e {g}", [(V_OSCAR, "Sim"), (V_GENERO, g)], (V_REC, t, 85)))
            if f["real"]:
                regras.append((f"{t}: fatos reais e {g}", [(V_REAL, "Sim"), (V_GENERO, g)], (V_REC, t, 85)))
        # ocasião x gênero principal
        for o in f["ocasioes"]:
            regras.append((f"{t}: {o} e {g1}", [(V_OCASIAO, o), (V_GENERO, g1)], (V_REC, t, 70)))
        # classificação: vale para quem aceita a classificação do filme ou maior
        idx = CLASSIFICACOES.index(f["classif"])
        for c in CLASSIFICACOES[idx:]:
            regras.append((f"{t}: classificação {c} e {g1}", [(V_CLASSIF, c), (V_GENERO, g1)], (V_REC, t, 60)))
        # encadeamento: filme -> sinopse e ficha técnica
        regras.append((f"Sinopse de {t}", [(V_REC, t)], (V_SINOPSE, sinopse(f), 100)))
        regras.append((f"Ficha de {t}", [(V_REC, t)], (V_FICHA, ficha(f), 100)))
    return regras


def texto_regras(regras):
    linhas = []
    for i, (nome, prem, (var, val, cnf)) in enumerate(regras, 1):
        linhas.append(f"REGRA {i} - {nome}")
        for j, (v, x) in enumerate(prem):
            linhas.append(f"{'SE' if j == 0 else 'E '}  {v} = {x}")
        linhas.append(f"ENTÃO {var} = {val}" + (f" CNF {cnf}%" if cnf != 100 else ""))
        linhas.append("")
    return "\n".join(linhas)


def main():
    regras = montar_regras()
    destino = Path(__file__).with_name("base_filmes.txt")
    destino.write_text("# Base: Recomendador de Filmes (Expert SINTA)\n\n## REGRAS\n\n" + texto_regras(regras),
                       encoding="utf-8")
    print(f"filmes: {len(FILMES)}  regras: {len(regras)}")


if __name__ == "__main__":
    main()
