"""Carrega os dois sistemas e calcula as estatísticas citadas no relatório.

Os números do relatório saem daqui (não são digitados à mão), para o texto nunca
divergir dos arquivos .bcm entregues.
"""
import importlib.util
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "comum"))

from bcm import ler  # noqa: E402


def cnf_final(regras, respostas, fases, minimo=0.5):
    """CNF de cada valor pelas fórmulas do manual (seção 4.3 do relatório).

    Premissas em E: produto; conclusão: CNF da premissa x CNF da regra;
    mesmo valor concluído por várias regras: a + b - a*b.
    """
    fatos = {}
    for var, vals in respostas.items():
        for v in (vals if isinstance(vals, list) else [vals]):
            fatos[(var, v)] = 1.0
    for fase in fases:
        for _, prem, (var, val, cnf) in regras:
            if var not in fase:
                continue
            c = 1.0
            for pv, px in prem:
                c *= fatos.get((pv, px), 0.0)
            if c < minimo:
                continue
            c *= cnf / 100
            ant = fatos.get((var, val), 0.0)
            fatos[(var, val)] = ant + c - ant * c
    return fatos


def ordenar(fatos, var, n=5):
    return sorted(((c, v) for (x, v), c in fatos.items() if x == var), reverse=True)[:n]


def _carregar(pasta, prefixo):
    """Importa dados.py e gerar.py de uma pasta sob nomes distintos (evita colisão)."""
    base = RAIZ / pasta
    sys.path.insert(0, str(base))
    try:
        mods = {}
        for nome in ("dados", "gerar"):
            sys.modules.pop(nome, None)
        for nome in ("dados", "gerar"):
            spec = importlib.util.spec_from_file_location(f"{prefixo}_{nome}", base / f"{nome}.py")
            m = importlib.util.module_from_spec(spec)
            sys.modules[nome] = m          # gerar.py faz "from dados import ..."
            spec.loader.exec_module(m)
            mods[nome] = m
        return mods["dados"], mods["gerar"]
    finally:
        sys.path.remove(str(base))
        sys.modules.pop("dados", None)
        sys.modules.pop("gerar", None)


int_dados, int_gerar = _carregar("base_intelectuais", "int")
fil_dados, fil_gerar = _carregar("base_filmes", "fil")

INT_REGRAS = int_gerar.montar_regras()
FIL_REGRAS = fil_gerar.montar_regras()
INT_BCM = ler((RAIZ / "entrega" / "intelectuais.bcm").read_bytes())
FIL_BCM = ler((RAIZ / "entrega" / "filmes.bcm").read_bytes())
INT_FASES = [{int_gerar.V_GRANDE}, {int_gerar.V_REC}, {int_gerar.V_OBRA, int_gerar.V_RESUMO}]
FIL_FASES = [{fil_gerar.V_ERA}, {fil_gerar.V_REC}, {fil_gerar.V_SINOPSE, fil_gerar.V_FICHA}]


def familia(regra, mapa):
    """Classifica uma regra pelo conjunto de variáveis das premissas e a conclusão."""
    _, prem, (var, _, _) = regra
    chave = (frozenset(v for v, _ in prem), var)
    for (vars_, concl), rotulo in mapa:
        if chave == (frozenset(vars_), concl):
            return rotulo
    raise KeyError(chave)


g = int_gerar
INT_FAMILIAS = [
    ((( g.V_AREA,), g.V_GRANDE), "Área → grande área (derivada)"),
    (((g.V_AREA, g.V_EPOCA), g.V_REC), "Área × época"),
    (((g.V_AREA, g.V_REGIAO), g.V_REC), "Área × região"),
    (((g.V_CONTRIB, g.V_GRANDE), g.V_REC), "Contribuição × grande área"),
    (((g.V_MULHER, g.V_AREA), g.V_REC), "Preferência: mulheres × área"),
    (((g.V_NOBEL, g.V_AREA), g.V_REC), "Preferência: Nobel × área"),
    (((g.V_VIVO, g.V_AREA), g.V_REC), "Preferência: vivo × área"),
    (((g.V_REC,), g.V_OBRA), "Pessoa → obra (encadeamento)"),
    (((g.V_REC,), g.V_RESUMO), "Pessoa → contribuição (encadeamento)"),
]
f = fil_gerar
FIL_FAMILIAS = [
    (((f.V_DECADA,), f.V_ERA), "Década → era (derivada)"),
    (((f.V_ATOR, f.V_GENERO), f.V_REC), "Ator × gênero"),
    (((f.V_ATOR,), f.V_REC), "Ator"),
    (((f.V_DIRETOR,), f.V_REC), "Diretor"),
    (((f.V_GENERO, f.V_TOM), f.V_REC), "Gênero × clima"),
    (((f.V_GENERO, f.V_DECADA), f.V_REC), "Gênero × década"),
    (((f.V_GENERO, f.V_ERA), f.V_REC), "Gênero × era do cinema"),
    (((f.V_GENERO, f.V_ORIGEM), f.V_REC), "Gênero × origem"),
    (((f.V_GENERO, f.V_DURACAO), f.V_REC), "Gênero × duração"),
    (((f.V_GENERO, f.V_OCASIAO), f.V_REC), "Gênero × ocasião"),
    (((f.V_GENERO, f.V_CLASSIF), f.V_REC), "Gênero × classificação"),
    (((f.V_OSCAR, f.V_GENERO), f.V_REC), "Oscar × gênero"),
    (((f.V_REAL, f.V_GENERO), f.V_REC), "Fatos reais × gênero"),
    (((f.V_REC,), f.V_SINOPSE), "Filme → sinopse (encadeamento)"),
    (((f.V_REC,), f.V_FICHA), "Filme → ficha técnica (encadeamento)"),
]


def contar_familias(regras, mapa):
    c = Counter(familia(r, mapa) for r in regras)
    return [(rot, c[rot]) for _, rot in mapa]


INT_POR_FAMILIA = contar_familias(INT_REGRAS, INT_FAMILIAS)
FIL_POR_FAMILIA = contar_familias(FIL_REGRAS, FIL_FAMILIAS)
assert sum(n for _, n in INT_POR_FAMILIA) == len(INT_REGRAS)
assert sum(n for _, n in FIL_POR_FAMILIA) == len(FIL_REGRAS)


def regra_texto(regra, numero=None):
    nome, prem, (var, val, cnf) = regra
    linhas = [f"REGRA {numero} - {nome}" if numero else f"REGRA - {nome}"]
    for j, (v, x) in enumerate(prem):
        linhas.append(f"{'SE' if j == 0 else 'E '}  {v} = {x}")
    linhas.append(f"ENTÃO {var} = {val}" + (f"  CNF {cnf}%" if cnf != 100 else ""))
    return linhas


def achar(regras, nome):
    for i, r in enumerate(regras, 1):
        if r[0] == nome:
            return i, r
    raise KeyError(nome)
