"""Gera a especificação textual da base do SINTA (variáveis, objetivos, regras).

Uso: python3 -I gerar.py  ->  escreve base_intelectuais.txt
A especificação segue a sintaxe do manual do Expert SINTA e serve de entrada
para o futuro escritor do .bcm (ou para digitação manual na janela KIB).
"""
from pathlib import Path

from dados import (CONTRIBUICOES, EPOCAS, GRANDE_AREA, PESSOAS, REGIOES)

# Nomes das variáveis (únicos pontos de mudança)
V_AREA = "área de interesse"
V_EPOCA = "época de interesse"
V_REGIAO = "região de interesse"
V_CONTRIB = "tipo de contribuição"
V_MULHER = "destacar mulheres"
V_NOBEL = "quer premiado com Nobel"
V_VIVO = "quer pensador vivo"
V_GRANDE = "grande área"
V_REC = "intelectual recomendado"
V_OBRA = "obra recomendada"
V_RESUMO = "contribuição principal"

CNF_FORTE, CNF_MEDIA, CNF_BOOST = 90, 70, 85
CNF_CONTRIB = 60


def montar_regras():
    regras = []  # (nome, [premissas], (var, valor, cnf))

    # 1) Derivadas: área -> grande área
    for area, grande in GRANDE_AREA.items():
        regras.append((f"{area} pertence a {grande}",
                       [(V_AREA, area)], (V_GRANDE, grande, 100)))

    # 2) Recomendação por pessoa
    for p in PESSOAS:
        n = p["nome"]
        # área x época (critério mais forte)
        for a in p["areas"]:
            regras.append((f"{n}: {a} e época",
                           [(V_AREA, a), (V_EPOCA, p["epoca"])],
                           (V_REC, n, CNF_FORTE)))
        # área x região
        for a in p["areas"]:
            regras.append((f"{n}: {a} e região",
                           [(V_AREA, a), (V_REGIAO, p["regiao"])],
                           (V_REC, n, CNF_MEDIA)))
        # tipo de contribuição x grande área (sem duplicatas)
        vistos = set()
        for c in p["contribuicoes"]:
            for a in p["areas"]:
                g = GRANDE_AREA[a]
                if (c, g) in vistos:
                    continue
                vistos.add((c, g))
                regras.append((f"{n}: {c} em {g}",
                               [(V_CONTRIB, c), (V_GRANDE, g)],
                               (V_REC, n, CNF_CONTRIB)))
        # preferências especiais (reforço)
        for flag, var in (("mulher", V_MULHER), ("nobel", V_NOBEL), ("vivo", V_VIVO)):
            if p[flag]:
                for a in p["areas"]:
                    regras.append((f"{n}: {var} e {a}",
                                   [(var, "Sim"), (V_AREA, a)],
                                   (V_REC, n, CNF_BOOST)))
        # encadeamento: pessoa -> obra e resumo
        regras.append((f"Obra de {n}", [(V_REC, n)], (V_OBRA, p["obra"], 100)))
        regras.append((f"Contribuição de {n}", [(V_REC, n)], (V_RESUMO, p["resumo"], 100)))
    return regras


def texto_regras(regras):
    linhas = []
    for i, (nome, premissas, (var, val, cnf)) in enumerate(regras, 1):
        linhas.append(f"REGRA {i} - {nome}")
        for j, (v, x) in enumerate(premissas):
            linhas.append(f"{'SE' if j == 0 else 'E '}  {v} = {x}")
        sufixo = f" CNF {cnf}%" if cnf != 100 else ""
        linhas.append(f"ENTÃO {var} = {val}{sufixo}")
        linhas.append("")
    return "\n".join(linhas)


def texto_variaveis():
    areas = sorted(GRANDE_AREA)
    pessoas = [p["nome"] for p in PESSOAS]
    obras = [p["obra"] for p in PESSOAS]
    resumos = [p["resumo"] for p in PESSOAS]
    logicas = (V_MULHER, V_NOBEL, V_VIVO)
    blocos = [
        ("PERGUNTADAS", [
            (V_AREA, "multivalorada", areas),
            (V_EPOCA, "univalorada", EPOCAS),
            (V_REGIAO, "univalorada", REGIOES),
            (V_CONTRIB, "multivalorada", CONTRIBUICOES),
            *[(v, "univalorada (lógica Sim/Não)", []) for v in logicas],
        ]),
        ("DERIVADAS", [
            (V_GRANDE, "multivalorada", sorted(set(GRANDE_AREA.values()))),
            (V_REC, "multivalorada [OBJETIVO]", pessoas),
            (V_OBRA, "multivalorada [OBJETIVO]", obras),
            (V_RESUMO, "multivalorada [OBJETIVO]", resumos),
        ]),
    ]
    out = []
    for titulo, vs in blocos:
        out.append(f"## VARIÁVEIS {titulo}\n")
        for nome, tipo, vals in vs:
            out.append(f"* {nome}  ({tipo})")
            out.extend(f"    - {v}" for v in vals)
            out.append("")
    return "\n".join(out)


def main():
    regras = montar_regras()
    destino = Path(__file__).with_name("base_intelectuais.txt")
    destino.write_text(
        "# Base: Recomendador de Intelectuais (Expert SINTA)\n\n"
        + texto_variaveis() + "\n## REGRAS\n\n" + texto_regras(regras),
        encoding="utf-8")
    por_tipo = {}
    for nome, _, (var, _, _) in regras:
        por_tipo[var] = por_tipo.get(var, 0) + 1
    print(f"pessoas: {len(PESSOAS)}  regras: {len(regras)}")
    for k, v in por_tipo.items():
        print(f"  conclui '{k}': {v}")


if __name__ == "__main__":
    main()
