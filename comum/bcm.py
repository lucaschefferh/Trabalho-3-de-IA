"""Leitor/escritor do formato .bcm do Expert SINTA (versão 1.1).

Formato deduzido do código-fonte Delphi (EXSYSTEM.PAS: LoadFromFile/SaveToFile)
e validado contra SECAJU.BCM (leitura consome o arquivo até o último byte).

Layout (little-endian, registros sem alinhamento):
  cabeçalho(10) | proteção(259) | info | variáveis | valores | cabeças | caudas |
  regras | fórmulas | perguntas | objetivos | contextos | opções
Strings são `string[255]` do Pascal: 1 byte de tamanho + 255 de área fixa.
Contadores e códigos são inteiros de 16 bits. CNF é `Real48` (0..1).
"""
import math
import struct

HEADER = bytes([45, 12, 189, 22, 99, 40, 243, 151, 202, 34])  # 34 = versão 1.1
YES, NO = -2, -3          # códigos dos valores de variáveis lógicas
AND, OR, THEN = 0, 1, 2   # conectivos


def pstr(s: str) -> bytes:
    raw = s.encode("cp1252")
    if len(raw) > 255:
        raise ValueError(f"string > 255 bytes: {s[:40]}...")
    return bytes([len(raw)]) + raw.ljust(255, b"\0")


def real48(x: float) -> bytes:
    """Codifica Real48 do Delphi (expoente com viés 129, mantissa de 39 bits)."""
    x = struct.unpack("<f", struct.pack("<f", x))[0]  # o SINTA grava singles
    if x == 0:
        return bytes(6)
    sign = 1 if x < 0 else 0
    x = abs(x)
    e = math.floor(math.log2(x))
    m = round((x / 2.0**e - 1.0) * 2**39)
    if m == 2**39:
        m, e = 0, e + 1
    m |= sign << 39
    return bytes([e + 129]) + m.to_bytes(5, "little")


def i16(n: int) -> bytes:
    return struct.pack("<h", n)


class Base:
    def __init__(self, nome, autores, abertura=(), ajuda=""):
        self.nome, self.autores, self.abertura, self.ajuda = nome, autores, list(abertura), ajuda
        self.vars = []      # (cod, nome, multi, numerica)
        self.valores = []   # (cod, nome, cod_var, posicao)
        self.regras = []    # (cod, nome, premissas[(cod_var, op, cod_val, neg)], cabeca(cod_var, cod_val, cnf))
        self.perguntas = {}  # cod_var -> texto
        self.objetivos = []  # cod_var
        self._var_por_nome, self._val_por_nome = {}, {}
        self._prox_val = 1

    # --- construção -----------------------------------------------------------
    def var(self, nome, multi=False, valores=()):
        cod = len(self.vars) + 1
        self.vars.append((cod, nome, multi, False))
        self._var_por_nome[nome] = cod
        for pos, v in enumerate(valores, 1):
            self.valores.append((self._prox_val, v, cod, pos))
            self._val_por_nome[(nome, v)] = self._prox_val
            self._prox_val += 1
        return cod

    def valor(self, var, val):
        if (var, val) in self._val_por_nome:
            return self._val_por_nome[(var, val)]
        if val in ("Sim", "Não") and not any(v[2] == self._var_por_nome[var] for v in self.valores):
            return YES if val == "Sim" else NO  # variável lógica
        raise KeyError(f"valor inexistente: {var} = {val}")

    def regra(self, nome, premissas, conclusao):
        """premissas: [(var, valor)]; conclusao: (var, valor, cnf_em_%)."""
        cod = len(self.regras) + 1
        tails = [(self._var_por_nome[v], "=", self.valor(v, x), False) for v, x in premissas]
        var, val, cnf = conclusao
        head = (self._var_por_nome[var], self.valor(var, val), cnf / 100)
        self.regras.append((cod, nome, tails, head))

    # --- serialização -----------------------------------------------------------
    def bytes(self) -> bytes:
        o = [HEADER]
        o.append(bytes(256) + i16(1) + b"\0")                # proteção: sem senha, permissão total, UsePassword=False
        o += [pstr(self.nome), pstr(self.autores), i16(len(self.abertura))]
        o += [pstr(l) for l in self.abertura]
        o += [pstr(self.ajuda), b"\0"]                       # arquivo de ajuda, ShowIntro=False
        o += [pstr("") + b"\1"] * 3                          # fórmulas personalizadas: usar padrão
        o.append(i16(len(self.vars)))
        o += [i16(c) + pstr(n) + bytes([m, u]) for c, n, m, u in self.vars]
        o.append(i16(len(self.valores)))
        o += [i16(c) + pstr(n) + i16(v) + i16(p) for c, n, v, p in self.valores]
        o.append(i16(len(self.regras)))                      # cabeças (1 por regra)
        o += [i16(c) + i16(h[0]) + i16(h[1]) + real48(h[2]) for c, _, _, h in self.regras]
        tails = []
        for c, _, ts, _ in self.regras:
            for i, (v, op, val, neg) in enumerate(ts):
                con = THEN if i == len(ts) - 1 else AND
                opb = bytes([len(op)]) + op.encode().ljust(2, b"\0")
                tails.append(i16(c) + i16(v) + opb + i16(val) + i16(con) + bytes([neg]))
        o += [i16(len(tails))] + tails
        o.append(i16(len(self.regras)))                      # regras (VarCode = ordem de execução)
        o += [i16(c) + pstr(n) + i16(c) for c, n, _, _ in self.regras]
        o.append(i16(0))                                     # fórmulas
        o.append(i16(len(self.perguntas)))
        o += [i16(c) + pstr(q) + i16(0) + b"\1" for c, q in sorted(self.perguntas.items())]
        o.append(i16(len(self.objetivos)))
        o += [i16(c) + b"\1" for c in self.objetivos]
        o.append(i16(0))                                     # contextos de ajuda
        o.append(i16(1) + real48(0.5) + b"\0")               # prioridade, CNF mínimo 50%, examinar tudo=não
        return b"".join(o)

    def salvar(self, caminho):
        with open(caminho, "wb") as f:
            f.write(self.bytes())


def ler(dados: bytes) -> dict:
    """Leitor estrito: falha se sobrar ou faltar byte. Usado para autoverificação."""
    o = 10
    assert dados[:9] == HEADER[:9] and dados[9] == 34, "cabeçalho inválido"
    o += 259

    def s():
        nonlocal o
        n = dados[o]
        t = dados[o + 1:o + 1 + n].decode("cp1252")
        o += 256
        return t

    def n16():
        nonlocal o
        v = struct.unpack_from("<h", dados, o)[0]
        o += 2
        return v

    r = {"nome": s(), "autores": s()}
    for _ in range(n16()):
        s()
    s(); o += 1
    for _ in range(3):
        s(); o += 1
    r["vars"] = []
    for _ in range(n16()):
        c = n16(); nm = s(); r["vars"].append((c, nm, dados[o], dados[o + 1])); o += 2
    r["valores"] = []
    for _ in range(n16()):
        c = n16(); nm = s(); r["valores"].append((c, nm, n16(), n16()))
    r["heads"] = []
    for _ in range(n16()):
        c, v, val = n16(), n16(), n16()
        m = int.from_bytes(dados[o + 1:o + 6], "little") & (2**39 - 1)
        cnf = 0.0 if dados[o] == 0 else (1 + m / 2**39) * 2.0**(dados[o] - 129)
        o += 6
        r["heads"].append((c, v, val, round(cnf, 4)))
    r["tails"] = []
    for _ in range(n16()):
        c, v = n16(), n16()
        op = dados[o + 1:o + 1 + dados[o]].decode(); o += 3
        r["tails"].append((c, v, op, n16(), n16(), dados[o])); o += 1
    r["regras"] = []
    for _ in range(n16()):
        c = n16(); nm = s(); r["regras"].append((c, nm, n16()))
    assert n16() == 0
    r["perguntas"] = []
    for _ in range(n16()):
        c = n16(); q = s(); assert n16() == 0; o += 1; r["perguntas"].append((c, q))
    r["objetivos"] = []
    for _ in range(n16()):
        r["objetivos"].append(n16()); o += 1
    assert n16() == 0
    o += 9
    assert o == len(dados), f"sobraram/faltaram {len(dados) - o} bytes"
    return r
