"""Gera "Relatório - Trabalho 3.pdf" (A4, mesmo padrão do Relatório - Trabalho 1).

Uso: python3 figuras.py && python3 gerar_relatorio.py
Todos os números do texto vêm de carregar.py (dados e .bcm), nunca digitados à mão.
Exceção: os rankings "no SINTA" foram lidos das capturas de tela (entrega/prints).
"""
import textwrap
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)
from reportlab.platypus import Image as RLImage

import carregar as c

# ------------------------------------------------------------------ configuração
AUTORES = "Lucas Scheffer Hundsdorfer e Gabriel Lima Scheffler"
ALUNOS = ("Lucas Scheffer Hundsdorfer (RA 2651149) e "
          "Gabriel Lima Scheffler (RA 2677180)")
SAIDA = c.RAIZ / "entrega" / "Relatório - Trabalho 3.pdf"
FIG = Path(__file__).with_name("figuras")

F = "/usr/share/fonts/truetype/liberation/"
for nome, arq in (("Sans", "LiberationSans-Regular"), ("Sans-B", "LiberationSans-Bold"),
                  ("Sans-I", "LiberationSans-Italic"), ("Sans-BI", "LiberationSans-BoldItalic"),
                  ("Mono", "LiberationMono-Regular")):
    pdfmetrics.registerFont(TTFont(nome, F + arq + ".ttf"))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-B", italic="Sans-I", boldItalic="Sans-BI")

CORPO = ParagraphStyle("corpo", fontName="Sans", fontSize=10.5, leading=14.2, spaceAfter=5)
H1 = ParagraphStyle("h1", parent=CORPO, fontName="Sans-B", fontSize=12.5, leading=16, spaceBefore=12, spaceAfter=5, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=CORPO, fontName="Sans-B", fontSize=11, leading=14.5, spaceBefore=8, spaceAfter=3, keepWithNext=1)
TIT = ParagraphStyle("tit", parent=CORPO, fontName="Sans-B", fontSize=14, leading=18, alignment=TA_CENTER, spaceAfter=3)
SUB = ParagraphStyle("sub", parent=TIT, fontSize=12.5, leading=16, spaceAfter=10)
LEG = ParagraphStyle("leg", parent=CORPO, fontSize=9, leading=11.5, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10,
                     textColor=colors.HexColor("#333333"))
CEL = ParagraphStyle("cel", parent=CORPO, fontSize=8.8, leading=10.8, spaceAfter=0)
CELB = ParagraphStyle("celb", parent=CEL, fontName="Sans-B")
CEL_S = ParagraphStyle("cels", parent=CEL, fontSize=7.8, leading=9.4)
CODE = ParagraphStyle("code", fontName="Mono", fontSize=8.4, leading=10.6, leftIndent=14, spaceAfter=7,
                      textColor=colors.HexColor("#1a1a1a"))
BUL = ParagraphStyle("bul", parent=CORPO, leftIndent=18, bulletIndent=5, spaceAfter=2.5, bulletFontName="Sans")

LARG = A4[0] - 2 * 2.3 * cm          # largura útil
cont = Counter()
S = []                                # fluxo do documento


def P(t, st=CORPO):
    S.append(Paragraph(t, st))


def H(t, nivel=1):
    S.append(Paragraph(t, H1 if nivel == 1 else H2))


def bullets(itens):
    for i in itens:
        S.append(Paragraph(i, BUL, bulletText="-"))
    S.append(Spacer(1, 4))


def codigo(linhas):
    """Bloco de código monoespaçado; quebra linhas longas e mantém junto do parágrafo anterior."""
    saida = []
    for ln in linhas:
        saida += textwrap.wrap(ln, width=86, subsequent_indent="      ", replace_whitespace=False,
                               drop_whitespace=False, break_long_words=True) or [""]
    if S and isinstance(S[-1], Paragraph):
        S[-1].keepWithNext = 1
    S.append(Preformatted("\n".join(saida), CODE))


def fig(arq, largura_cm, legenda):
    cont["fig"] += 1
    w, h = Image.open(FIG / arq).size
    L = largura_cm * cm
    S.append(KeepTogether([RLImage(str(FIG / arq), width=L, height=L * h / w),
                           Paragraph(f"Figura {cont['fig']} - {legenda}", LEG)]))


def tabela(cabecalho, linhas, larguras, legenda=None, pequena=False, alinhar_dir=(), repetir=True):
    st = CEL_S if pequena else CEL
    stb = ParagraphStyle("b", parent=st, fontName="Sans-B")
    dados = [[Paragraph(escape(str(h)), stb) for h in cabecalho]]
    for ln in linhas:
        dados.append([Paragraph(escape(str(x)), st) for x in ln])
    ws = [LARG * w for w in larguras]
    t = Table(dados, colWidths=ws, repeatRows=1 if repetir else 0)
    estilo = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9a9a9a")),
              ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ececec")),
              ("VALIGN", (0, 0), (-1, -1), "TOP"),
              ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
              ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    t.setStyle(TableStyle(estilo))
    if legenda:
        cont["tab"] += 1
        S.append(t)
        S.append(Paragraph(f"Tabela {cont['tab']} - {legenda}", LEG))
    else:
        S.append(t)
        S.append(Spacer(1, 6))


def br(n, casas=0):
    s = f"{n:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x):
    return f"{x * 100:.1f}".replace(".", ",") + "%"


# ------------------------------------------------------------------ números
ID, FD = c.int_dados, c.fil_dados
IG, FG = c.int_gerar, c.fil_gerar
N_P, N_F = len(ID.PESSOAS), len(FD.FILMES)
IB, FB = c.INT_BCM, c.FIL_BCM
kb = lambda arq: (c.RAIZ / "entrega" / arq).stat().st_size / 1024


def resumo(b, arq):
    return dict(vars=len(b["vars"]), vals=len(b["valores"]), regras=len(b["regras"]), prem=len(b["tails"]),
                perg=len(b["perguntas"]), obj=len(b["objetivos"]), kb=kb(arq))


RI, RF = resumo(IB, "intelectuais.bcm"), resumo(FB, "filmes.bcm")


def explicar(regras, resp, fases, valor, var):
    """Regras que concluem var=valor e cujas premissas valem, com o CNF resultante."""
    fatos = c.cnf_final(regras, resp, fases)
    usadas = []
    for nome, prem, (v, x, cnf) in regras:
        if v == var and x == valor and all(fatos.get((pv, px), 0) >= 0.5 for pv, px in prem):
            usadas.append((nome, cnf / 100))
    total = 1.0
    for _, k in usadas:
        total *= (1 - k)
    return usadas, 1 - total


# ================================================================== CONTEÚDO
P("Relatório — Trabalho 3", TIT)
P("Sistemas Especialistas no Expert SINTA: Recomendador de Intelectuais e Recomendador de Filmes", SUB)
P("<b>Disciplina:</b> Fundamentos da Inteligência Artificial UTFPR Câmpus Santa Helena")
P("<b>Docente:</b> Thiago Naves")
P(f"<b>Alunos:</b> {ALUNOS}")

# ---- 1
H("1. Objetivo")
P("O trabalho consiste em implementar dois sistemas especialistas utilizando o shell Expert SINTA, com a base de "
  "conhecimento construída a partir de pesquisa e estudo sobre o tema de cada sistema, o máximo de regras possível "
  "e todos os objetivos e variáveis necessários, de modo que ambos executem de forma funcional no próprio SINTA. "
  "Os dois sistemas pedidos são:")
bullets([
    "<b>Sistema 1:</b> recomendar pessoas famosas a partir de suas características e obras de trabalho. O grupo "
    "restringiu o domínio a <b>intelectuais</b> (cientistas, filósofos, pensadores e escritores cuja obra contribuiu para o "
    "conhecimento), em vez de celebridades do entretenimento;",
    "<b>Sistema 2:</b> recomendar filmes a partir de estilo, duração, gênero, atores, ano e outras informações, "
    "incluindo filmes nacionais e internacionais.",
])
P("A Tabela 1 relaciona cada requisito do enunciado ao ponto do relatório em que é atendido.")
tabela(["Requisito do enunciado", "Como foi atendido", "Seção"], [
    ["Montar a base de dados o mais completa possível",
     f"{N_P} intelectuais e {N_F} filmes, cada um com {len(ID.PESSOAS[0]) - 1} e {len(FD.FILMES[0]) - 4} atributos de curadoria", "6 e 7"],
    ["Utilizar o máximo de regras possíveis",
     f"{br(RI['regras'])} regras no sistema 1 e {br(RF['regras'])} no sistema 2 ({br(RI['regras'] + RF['regras'])} no total)", "5, 6 e 7"],
    ["Estabelecer todos os objetivos e variáveis",
     f"{RI['vars']} variáveis e {RI['obj']} objetivos (sistema 1); {RF['vars']} variáveis e {RF['obj']} objetivos (sistema 2)", "6 e 7"],
    ["Executar o sistema de forma funcional pelo Expert SINTA",
     "Os dois arquivos .bcm foram abertos e consultados no SINTA; capturas de tela anexas", "9 e 10"],
    ["Elementos adicionais (novas abordagens, base, algoritmos)",
     "Geração programática da base e do próprio arquivo .bcm; "
     "encadeamento de regras para explicar a recomendação", "5 e 8"],
], [0.36, 0.52, 0.12], "Requisitos do enunciado e onde são atendidos.")

# ---- 2
H("2. Como executar")
P("Os arquivos entregues estão na pasta <font name='Mono'>entrega/</font>:")
bullets([
    "<font name='Mono'>intelectuais.bcm</font>: sistema 1;",
    "<font name='Mono'>filmes.bcm</font>: sistema 2;",
    "<font name='Mono'>base_intelectuais.txt</font> e <font name='Mono'>base_filmes.txt</font>: as regras em texto legível, "
    "na sintaxe SE/E/ENTÃO do SINTA, para conferência;",
    "<font name='Mono'>prints/</font>: capturas de tela das consultas executadas no SINTA.",
])
P("<b>No Windows:</b> abrir o Expert SINTA (<font name='Mono'>ExSINTA.exe</font>, versão 32 bits distribuída com o "
  "manual), escolher <i>Arquivo | Abrir</i> e selecionar o arquivo .bcm. Em seguida, <i>Consulta | Executar</i> "
  "(botão ►), responder às perguntas e ler os resultados nas janelas de objetivo.")
P("<b>No Linux:</b> o SINTA é um programa Windows e foi executado com o Wine (versão 9.0):")
codigo(["wine ExSINTA.exe filmes.bcm"])
P("<b>Para regenerar os arquivos</b> (Python 3, sem dependências além da biblioteca padrão), a partir da pasta do trabalho:")
codigo(["python3 construir_tudo.py       # gera os dois .bcm e atualiza entrega/"])

# ---- 3
H("3. Organização dos arquivos")
tabela(["Arquivo", "Responsabilidade"], [
    ["base_intelectuais/dados.py", f"Conhecimento do sistema 1: vocabulários e as {N_P} pessoas, com todos os atributos."],
    ["base_intelectuais/gerar.py", "Gera variáveis, objetivos e regras do sistema 1 a partir de dados.py."],
    ["base_intelectuais/construir.py", "Monta e grava intelectuais.bcm; relê o arquivo para autoverificação."],
    ["base_filmes/dados.py", f"Conhecimento do sistema 2: vocabulários e os {N_F} filmes, com todos os atributos."],
    ["base_filmes/gerar.py", "Gera variáveis, objetivos e regras do sistema 2."],
    ["base_filmes/construir.py", "Monta e grava filmes.bcm; relê o arquivo para autoverificação."],
    ["comum/bcm.py", "Escritor e leitor do formato .bcm do Expert SINTA (seção 8)."],
    ["construir_tudo.py", "Regenera tudo e popula a pasta entrega/."],
], [0.34, 0.66], "Arquivos do projeto.", pequena=True)

# ---- 4
H("4. O Expert SINTA e o modelo de conhecimento")
H("4.1 Regras de produção e encadeamento para trás", 2)
P("O Expert SINTA representa o conhecimento como regras de produção no formato SE premissas ENTÃO conclusões, e "
  "usa <b>encadeamento para trás</b>: a consulta parte de uma variável <i>objetivo</i>, procura as regras que podem "
  "concluí-la, avalia suas premissas (recursivamente, como objetivos intermediários) e só faz uma pergunta ao "
  "usuário quando uma variável não aparece na conclusão de nenhuma regra. A Figura 1 (adiante) mostra como os "
  "dois sistemas se encaixam nesse modelo.")
H("4.2 Variáveis", 2)
P("Cada variável tem um conjunto de valores predefinidos e é de um de três tipos: <b>univalorada</b> (assume um "
  "valor por consulta), <b>multivalorada</b> (acumula vários valores, cada um com seu grau de confiança) ou "
  "<b>lógica</b> (sem valores definidos, aceita apenas Sim e Não). Nos dois sistemas as variáveis objetivo são "
  "multivaloradas, pois a resposta é um ranking e não um único valor.")
H("4.3 Fatores de confiança (CNF)", 2)
P("O conhecimento de especialista raramente é determinístico, então cada conclusão carrega um grau de confiança. "
  "O SINTA usa uma abordagem possibilista, com as seguintes regras de cálculo (manual, seção 1.4.2):")
bullets([
    "<b>Conclusão de regra:</b> CNF final = CNF da premissa × CNF declarado na regra;",
    "<b>Conectivo E:</b> produto dos CNF das premissas;",
    "<b>Conectivo OU:</b> c1 + c2 − c1·c2;",
    "<b>Mesmo valor concluído por regras diferentes:</b> ca + cn − ca·cn, ou seja, as evidências se acumulam sem "
    "nunca ultrapassar 100%;",
    "<b>Limiar:</b> uma premissa só vale com CNF de pelo menos 50% (valor padrão, mantido).",
])
P("Quando o usuário marca uma opção sem informar o grau de confiança, o SINTA assume 100%. A acumulação "
  "a + b − a·b é a propriedade que os dois sistemas exploram: cada critério que combina com a pessoa ou o filme "
  "soma evidência ao ranking.")
fig("fluxo.png", 15.2, "Fluxo de inferência dos dois sistemas. O SINTA percorre o caminho no sentido contrário: "
    "parte do objetivo e só pergunta o que nenhuma regra consegue deduzir.")
H("4.4 Restrições do shell que influenciaram o projeto", 2)
bullets([
    "<b>Sem parênteses:</b> misturar E e OU em uma regra é ambíguo. Por isso cada combinação de critérios virou uma "
    "regra própria, o que também explica o número elevado de regras.",
    "<b>Sem verificação de inconsistência:</b> o SINTA não detecta regras contraditórias; a consistência foi "
    "garantida gerando as regras por código a partir de uma única fonte de dados.",
    "<b>Formato binário:</b> o SINTA só lê arquivos .bcm e não importa texto. Digitar milhares de regras na janela "
    "de edição seria inviável e sujeito a erro, o que motivou o gerador da seção 8.",
])

# ---- 5
H("5. Metodologia de construção das bases")
H("5.1 Geração programática", 2)
P("O conhecimento de cada sistema fica em um único arquivo de dados (<font name='Mono'>dados.py</font>), com uma "
  "linha por pessoa ou filme. Um gerador transforma esses registros em variáveis, valores e regras, e outro grava o "
  "arquivo .bcm. Acrescentar uma pessoa ou um filme exige editar uma linha e regenerar tudo, e todas as regras "
  "relacionadas (por época, região, gênero, ator etc.) são criadas automaticamente, sem esquecer nenhuma combinação.")
H("5.2 Papéis das variáveis", 2)
tabela(["Papel", "Descrição", "Exemplo"], [
    ["Perguntada", "Não é concluída por nenhuma regra; o SINTA pergunta ao usuário.", "área de interesse, gênero preferido"],
    ["Derivada", "Concluída por regras a partir de outras variáveis; é um objetivo intermediário.",
     "grande área, era do cinema"],
    ["Objetivo", "O que o usuário quer saber; as janelas de resultado mostram seus valores com o CNF.",
     "intelectual recomendado, filme recomendado"],
    ["Objetivo de apoio", "Concluída a partir do objetivo principal; explica cada recomendação.",
     "obra recomendada, sinopse do filme"],
], [0.17, 0.5, 0.33], "Papéis das variáveis nos dois sistemas.")
H("5.3 Famílias de regras e graus de confiança", 2)
P("As regras de recomendação seguem uma regra de projeto simples: <b>quanto mais específico e discriminante o "
  "critério, maior o CNF declarado</b>. Combinações de duas informações que quase identificam o item recebem os "
  "valores mais altos; critérios isolados e genéricos recebem os mais baixos. As preferências marcadas como pedido "
  "explícito do usuário (Nobel, mulheres, Oscar, fatos reais) funcionam como reforço, com CNF de 85%. Os valores "
  "foram escolhidos pelo grupo e não derivados de estatística; o que importa é a ordem relativa entre eles.")
H("5.4 Encadeamento para explicar a recomendação", 2)
P("Depois que um item é recomendado, regras de apoio concluem outras variáveis a partir dele (a obra principal e "
  "a contribuição da pessoa, a sinopse e a ficha técnica do filme). Assim a resposta não é só um nome: vem "
  "acompanhada do porquê e do que fazer em seguida. Essas regras têm CNF de 100%, de modo que cada item de apoio "
  "herda exatamente o CNF da recomendação.")
H("5.5 Exemplo de cálculo do CNF", 2)
resp_ex = {IG.V_AREA: ["Física"], IG.V_EPOCA: "Século XX", IG.V_REGIAO: "Europa", IG.V_CONTRIB: ["Teoria"],
           IG.V_MULHER: "Não", IG.V_NOBEL: "Não", IG.V_VIVO: "Não"}
usadas, total = explicar(c.INT_REGRAS, resp_ex, c.INT_FASES, "Albert Einstein", IG.V_REC)
P("Para a consulta <i>Física, Século XX, Europa, Teoria</i>, três regras concluem Albert Einstein:")
tabela(["Regra", "CNF declarado"], [[n, pct(k)] for n, k in usadas] +
       [["Acumulado: 1 − (1 − 0,90)(1 − 0,70)(1 − 0,60)", pct(total)]], [0.75, 0.25],
       "Cálculo do CNF de Albert Einstein (idêntico ao exibido pelo SINTA, 98,8%).")

# ---- 6
H(f"6. Sistema 1 — Recomendador de intelectuais")
H("6.1 Escopo e critério de seleção", 2)
P("O enunciado pede um sistema que recomende pessoas famosas. O grupo interpretou &quot;famosas&quot; como pessoas "
  "reconhecidas pela contribuição intelectual e escolheu o domínio dos <b>intelectuais</b>: cientistas, matemáticos, "
  "filósofos, pensadores das ciências humanas e sociais e escritores cuja obra influenciou o conhecimento. O "
  "objetivo é que o usuário, ao informar o que lhe interessa, descubra <i>quem</i> estudar e <i>por onde começar</i>. "
  "A base foi montada buscando diversidade de épocas, regiões e áreas, com atenção a mulheres da ciência e a "
  "pensadores brasileiros.")
P("O enunciado menciona também <i>características físicas</i>. Como a relevância de um intelectual não depende de "
  "traços físicos, o grupo modelou como características da pessoa os atributos que de fato servem para "
  "recomendar: época, região de origem, gênero (preferência por mulheres), se foi premiada com o Nobel e se está viva.")
H("6.2 Composição da base", 2)
P(f"A base tem {N_P} pessoas. Cada uma é descrita por áreas (de uma a três), época de atuação principal, região, "
  "tipos de contribuição, obra principal, uma frase de resumo e os marcadores mulher, Nobel e vivo.")
ep = Counter(p["epoca"] for p in ID.PESSOAS)
rg = Counter(p["regiao"] for p in ID.PESSOAS)
tabela(["Época", "Pessoas", "Região", "Pessoas"],
       [[ID.EPOCAS[i], ep[ID.EPOCAS[i]], ID.REGIOES[i] if i < len(ID.REGIOES) else "",
         rg[ID.REGIOES[i]] if i < len(ID.REGIOES) else ""] for i in range(len(ID.EPOCAS))],
       [0.37, 0.13, 0.37, 0.13], "Pessoas por época e por região.")
areas_ct = Counter(a for p in ID.PESSOAS for a in p["areas"])
grandes = Counter(ID.GRANDE_AREA[a] for p in ID.PESSOAS for a in set(p["areas"]))
M = sum(p["mulher"] for p in ID.PESSOAS)
NB = sum(p["nobel"] for p in ID.PESSOAS)
VV = sum(p["vivo"] for p in ID.PESSOAS)
P(f"Há {M} mulheres, {NB} ganhadores de prêmio Nobel (de ciências, economia, literatura ou paz), "
  f"{VV} pessoas vivas e {rg['Brasil']} brasileiros. As {len(ID.GRANDE_AREA)} áreas de interesse agrupam-se em "
  f"{len(set(ID.GRANDE_AREA.values()))} grandes áreas; as mais frequentes são "
  + ", ".join(f"{a} ({n})" for a, n in areas_ct.most_common(5)) + ". A lista completa está no Apêndice A.")
H("6.3 Variáveis e objetivos", 2)
tabela(["Variável", "Tipo", "Valores", "Papel"], [
    [IG.V_AREA, "multivalorada", f"{len(ID.GRANDE_AREA)} áreas", "perguntada"],
    [IG.V_EPOCA, "univalorada", f"{len(ID.EPOCAS)} épocas", "perguntada"],
    [IG.V_REGIAO, "univalorada", f"{len(ID.REGIOES)} regiões", "perguntada"],
    [IG.V_CONTRIB, "multivalorada", f"{len(ID.CONTRIBUICOES)} tipos", "perguntada"],
    [IG.V_MULHER + "; " + IG.V_NOBEL + "; " + IG.V_VIVO, "lógicas", "Sim / Não", "perguntadas"],
    [IG.V_GRANDE, "multivalorada", f"{len(set(ID.GRANDE_AREA.values()))} grandes áreas", "derivada"],
    [IG.V_REC, "multivalorada", f"{N_P} pessoas", "objetivo"],
    [IG.V_OBRA, "multivalorada", f"{N_P} obras", "objetivo de apoio"],
    [IG.V_RESUMO, "multivalorada", f"{N_P} resumos", "objetivo de apoio"],
], [0.4, 0.17, 0.23, 0.2], f"Variáveis do sistema 1 ({RI['vars']} no total, {br(RI['vals'])} valores).", pequena=True)
H("6.4 Regras", 2)
P(f"O sistema 1 tem {br(RI['regras'])} regras e {br(RI['prem'])} premissas. A Figura 2 mostra a distribuição por "
  "família de regra e a Tabela 7 resume o CNF de cada uma.")
fig("regras_intelectuais.png", 14.2, "Regras do sistema 1 por família.")
tabela(["Família", "Premissas", "CNF", "Ideia"], [
    ["Área → grande área", "área", "100%", "Agrupa áreas em grandes áreas (derivada)."],
    ["Área × época", "área, época", "90%", "Critério mais forte: o assunto e o tempo."],
    ["Área × região", "área, região", "70%", "Assunto e origem geográfica."],
    ["Contribuição × grande área", "tipo, grande área", "60%", "Critério amplo: tipo de contribuição no campo."],
    ["Preferências", "pedido, área", "85%", "Mulheres, Nobel ou vivo, dentro da área escolhida."],
    ["Pessoa → obra / contribuição", "pessoa", "100%", "Encadeamento: explica a recomendação."],
], [0.28, 0.22, 0.1, 0.4], "Famílias de regra e CNF no sistema 1.", pequena=True)
P("Exemplos de regras geradas, na sintaxe do SINTA:")
for nome in ("Albert Einstein: Física e época", "Marie Curie: quer premiado com Nobel e Física",
             "Albert Einstein: Teoria em Ciências Exatas"):
    i, r = c.achar(c.INT_REGRAS, nome)
    codigo(c.regra_texto(r, i))
i, r = c.achar(c.INT_REGRAS, "Obra de Albert Einstein")
codigo(c.regra_texto(r, i))
H("6.5 Interface com o usuário", 2)
P(f"O sistema faz {RI['perg']} perguntas, cada uma com texto próprio (por exemplo, &quot;Quais áreas do "
  "conhecimento mais lhe interessam? (marque uma ou mais)&quot;). A tela de abertura da base apresenta o sistema. "
  "As respostas em branco são aceitas: o critério simplesmente não contribui para o CNF.")

# ---- 7
H("7. Sistema 2 — Recomendador de filmes")
H("7.1 Escopo", 2)
P("O sistema recomenda filmes a partir do gênero, do clima desejado, da época, da origem, da duração, da ocasião, "
  "da classificação indicativa, de atores e diretores favoritos e de dois pedidos específicos: filme premiado com "
  "Oscar e filme baseado em fatos reais. A base reúne filmes nacionais e internacionais e privilegia títulos "
  "reconhecidos, com ênfase em cinema brasileiro, europeu e asiático além do americano, e inclui documentários. Séries e novelas, "
  "opcionais no enunciado, não foram incluídas.")
H("7.2 Composição da base", 2)
P(f"A base tem {N_F} filmes de {min(f['ano'] for f in FD.FILMES)} a {max(f['ano'] for f in FD.FILMES)}. Cada filme tem "
  "título, ano, origem, gêneros, duração, diretor, atores principais, climas, classificação indicativa, "
  "indicadores de Oscar e fatos reais, e sinopse. As ocasiões (em família, com amigos, a dois, sozinho) são "
  "derivadas por código a partir de gênero, classificação e clima.")
dc = Counter(f["decada"] for f in FD.FILMES)
og = Counter(f["origem"] for f in FD.FILMES)
gn = Counter(g for f in FD.FILMES for g in f["generos"])
cl = Counter(f["classif"] for f in FD.FILMES)
fx = Counter(f["faixa"] for f in FD.FILMES)
n_l = max(len(FD.DECADAS), len(FD.ORIGENS))
tabela(["Década", "Filmes", "Origem", "Filmes"],
       [[FD.DECADAS[i] if i < len(FD.DECADAS) else "", dc[FD.DECADAS[i]] if i < len(FD.DECADAS) else "",
         FD.ORIGENS[i] if i < len(FD.ORIGENS) else "", og[FD.ORIGENS[i]] if i < len(FD.ORIGENS) else ""]
        for i in range(n_l)], [0.37, 0.13, 0.37, 0.13], "Filmes por década e por origem.")
OS = sum(f["oscar"] for f in FD.FILMES)
RL = sum(f["real"] for f in FD.FILMES)
P(f"{OS} filmes ganharam ao menos um Oscar e {RL} são baseados em fatos reais. Por duração, há "
  + ", ".join(f"{fx[d]} {d.split(' (')[0].lower()}" for d in FD.DURACOES)
  + ". Os gêneros mais frequentes são "
  + ", ".join(f"{g} ({n})" for g, n in gn.most_common(5)) + ". A lista completa está no Apêndice B.")
H("7.3 Variáveis e objetivos", 2)
tabela(["Variável", "Tipo", "Valores", "Papel"], [
    [FG.V_GENERO, "multivalorada", f"{len(FD.GENEROS)} gêneros", "perguntada"],
    [FG.V_TOM, "multivalorada", f"{len(FD.TONS)} climas", "perguntada"],
    [FG.V_DECADA, "univalorada", f"{len(FD.DECADAS)} épocas", "perguntada"],
    [FG.V_ORIGEM, "multivalorada", f"{len(FD.ORIGENS)} origens", "perguntada"],
    [FG.V_DURACAO, "univalorada", f"{len(FD.DURACOES)} faixas", "perguntada"],
    [FG.V_OCASIAO, "univalorada", f"{len(FD.OCASIOES)} ocasiões", "perguntada"],
    [FG.V_CLASSIF, "univalorada", f"{len(FD.CLASSIFICACOES)} classificações", "perguntada"],
    [FG.V_ATOR, "multivalorada", f"{len(FG.atores())} atores", "perguntada"],
    [FG.V_DIRETOR, "multivalorada", f"{len(FG.diretores())} diretores", "perguntada"],
    [FG.V_OSCAR + "; " + FG.V_REAL, "lógicas", "Sim / Não", "perguntadas"],
    [FG.V_ERA, "multivalorada", f"{len(FD.ERAS)} eras", "derivada"],
    [FG.V_REC, "multivalorada", f"{N_F} filmes", "objetivo"],
    [FG.V_SINOPSE, "multivalorada", f"{N_F} sinopses", "objetivo de apoio"],
    [FG.V_FICHA, "multivalorada", f"{N_F} fichas", "objetivo de apoio"],
], [0.4, 0.17, 0.23, 0.2], f"Variáveis do sistema 2 ({RF['vars']} no total, {br(RF['vals'])} valores).", pequena=True)
H("7.4 Regras", 2)
P(f"O sistema 2 tem {br(RF['regras'])} regras e {br(RF['prem'])} premissas, em {len(c.FIL_FAMILIAS)} famílias "
  "(Figura 3). A mais numerosa é a de gênero × clima, pois cada gênero do filme é combinado com cada clima "
  "associado a ele.")
fig("regras_filmes.png", 14.2, "Regras do sistema 2 por família.")
tabela(["Família", "CNF", "Ideia"], [
    ["Ator × gênero", "90%", "Ator favorito dentro do gênero principal do filme."],
    ["Ator; Diretor", "80%", "Elenco e direção; critério de afinidade pessoal."],
    ["Gênero × clima; Oscar × gênero; Fatos reais × gênero", "85%", "Combinações que definem a experiência do filme."],
    ["Gênero × década", "75%", "Gênero e época do lançamento."],
    ["Gênero × era; Gênero × ocasião", "70%", "Critérios mais amplos e a ocasião de assistir."],
    ["Gênero × origem", "65%", "Nacionalidade da produção."],
    ["Gênero × duração; Gênero × classificação", "60%", "Restrições práticas, tratadas como reforço fraco."],
    ["Década → era; Filme → sinopse e ficha", "100%", "Derivação e encadeamento."],
], [0.4, 0.1, 0.5], "Famílias de regra e CNF no sistema 2.", pequena=True)
P("A classificação indicativa é modelada de modo a valer também para quem aceita classificações mais altas: um "
  "filme de 12 anos recebe a regra para os usuários que aceitam 12, 14, 16 ou 18 anos. Exemplos de regras geradas:")
for nome in ("Bacurau: Ficção científica e tom Tenso", "Bacurau: Ficção científica e década",
             "Bacurau: Ficção científica e era", "Sinopse de Bacurau"):
    i, r = c.achar(c.FIL_REGRAS, nome)
    codigo(c.regra_texto(r, i))

# ---- 8
H("8. Geração do arquivo .bcm")
P("O Expert SINTA só abre arquivos .bcm, um formato binário próprio, cuja estrutura não é descrita no manual. O formato foi "
  "deduzido do código-fonte em Delphi distribuído com o SINTA (rotinas <font name='Mono'>LoadFromFile</font> e "
  "<font name='Mono'>SaveToFile</font> da unidade <font name='Mono'>ExSystem</font>) e confirmado contra o arquivo de "
  "exemplo oficial <font name='Mono'>SECAJU.BCM</font>. O arquivo é uma sequência de seções, cada uma com um contador "
  "de 16 bits seguido de registros de tamanho fixo e sem alinhamento (Tabela 11).")
tabela(["Seção", "Conteúdo", "Tamanho"], [
    ["Cabeçalho", "10 bytes constantes; o último (34) indica a versão 1.1", "10 B"],
    ["Proteção", "senha, permissão e uso de senha (sem senha, permissão total)", "259 B"],
    ["Informações", "nome, autores, texto de abertura, arquivo de ajuda, fórmulas de CNF personalizadas", "variável"],
    ["Variáveis", "código, nome (string[255]), multivalorada, numérica", "260 B por item"],
    ["Valores", "código, nome, código da variável, posição", "262 B por item"],
    ["Cabeças", "código da regra, variável e valor concluídos, CNF em Real48", "12 B por item"],
    ["Caudas", "código da regra, variável, operador, valor, conectivo, negação (uma por premissa)", "12 B por item"],
    ["Regras", "código, nome, ordem de execução", "260 B por item"],
    ["Perguntas", "código da variável, texto, textos de “por que?”, uso de CNF", "261 B por item"],
    ["Objetivos", "código da variável e se mostra a janela de resultados", "3 B por item"],
    ["Opções gerais", "prioridade, CNF mínimo (50%), examinar todas as regras", "9 B"],
], [0.17, 0.62, 0.21], "Seções do arquivo .bcm e tamanho dos registros.", pequena=True)
P("Detalhes que exigiram atenção: strings no formato Pascal (um byte de comprimento e 255 de área fixa); o CNF "
  "como número de ponto flutuante de 6 bytes (<i>Real48</i>) do Delphi, escala de 0 a 1; os valores Sim e Não das "
  "variáveis lógicas, que usam os códigos fixos −2 e −3; os conectivos E, OU e ENTÃO, com códigos 0, 1 e 2, em que "
  "cada premissa guarda o conectivo que a segue; e a codificação de caracteres (página de código do Windows), para "
  "que os acentos apareçam corretamente.")

# ---- 9
H("9. Resultados")
P("As consultas abaixo foram executadas <b>no próprio Expert SINTA</b> (sob Wine 9.0), e as figuras são "
  "capturas de tela. Em cada consulta o SINTA fez as perguntas na ordem em que as regras as exigiram, o que "
  "pode diferir da ordem das tabelas deste relatório.")
H("9.1 Sistema 1 — Intelectuais", 2)
P("Consulta: <b>área = Física; contribuição = Teoria; época = Século XX; região = Europa; mulheres, Nobel e vivo = "
  "Não.</b> A Figura 4 mostra as perguntas e a Figura 5 os três objetivos.")
fig("montagem_perguntas_intelectuais.png", 15.2, "Perguntas do sistema 1 no Expert SINTA (consulta executada).")
fig("montagem_resultados_intelectuais.png", 14.0, "Resultados do sistema 1: intelectual recomendado, obra recomendada e "
    "contribuição principal, com o CNF de cada item.")
H("9.2 Sistema 2 — Filmes", 2)
P("Consulta: <b>gênero = Ficção científica; clima = Tenso; década = Anos 2010; fatos reais e Oscar = Não</b>; "
  "as demais perguntas foram deixadas em branco, o que o SINTA aceita. As listas de atores e diretores são roladas "
  "e aparecem recortadas na Figura 6.")
fig("montagem_perguntas_filmes.png", 13.8, "Perguntas do sistema 2 no Expert SINTA (as listas de atores e diretores "
    "estão recortadas).")
fig("montagem_resultados_filmes.png", 14.0, "Resultados do sistema 2: filme recomendado, sinopse e ficha técnica. "
    "Cada linha começa pelo título do filme.")
H("9.3 O ranking do SINTA coincide com o cálculo manual", 2)
P("Os valores exibidos pelo SINTA foram comparados com o CNF calculado pelas fórmulas da seção 4.3 a partir das regras que concluem cada item. "
  "Os dois coincidem em todos os itens (o SINTA exibe até três casas decimais). Quando vários itens empatam, "
  "a ordem entre eles pode variar.")
sinta_int = [("Albert Einstein", "98,8"), ("Stephen Hawking", "98,8"), ("Max Planck", "98,8"),
             ("Roger Penrose", "98,8"), ("Lise Meitner", "98,8"), ("Marie Curie", "97"),
             ("Ernest Rutherford", "97"), ("Richard Feynman", "96")]
sinta_fil = [("Bacurau", "98,875"), ("A Origem", "98,875"), ("Mad Max: Estrada da Fúria", "98,875"),
             ("Gravidade", "98,875"), ("Duna", "95,5"), ("Interestelar", "92,5"), ("A Chegada", "92,5"),
             ("Matrix", "85")]
f_int = c.cnf_final(c.INT_REGRAS, resp_ex, c.INT_FASES)
resp_f = {FG.V_GENERO: ["Ficção científica"], FG.V_TOM: ["Tenso"], FG.V_DECADA: "Anos 2010",
          FG.V_REAL: "Não", FG.V_OSCAR: "Não"}
f_fil = c.cnf_final(c.FIL_REGRAS, resp_f, c.FIL_FASES)


def sim(f, var, nome):
    v = f.get((var, nome), 0) * 100
    return br(v, 3).rstrip("0").rstrip(",")


linhas = []
for (n1, s1), (n2, s2) in zip(sinta_int[:8], sinta_fil[:8]):
    linhas.append([n1, s1 + "%", sim(f_int, IG.V_REC, n1) + "%", n2, s2 + "%", sim(f_fil, FG.V_REC, n2) + "%"])
tabela(["Intelectual", "SINTA", "Calculado", "Filme", "SINTA", "Calculado"], linhas,
       [0.2, 0.09, 0.11, 0.3, 0.09, 0.11], "CNF exibido pelo SINTA e CNF calculado pelas fórmulas (primeiros itens de cada ranking).",
       pequena=True)
usadas_b, total_b = explicar(c.FIL_REGRAS, resp_f, c.FIL_FASES, "Bacurau", FG.V_REC)
P("A coincidência é fácil de verificar à mão. Bacurau (98,875%) é concluído por três regras: " +
  "; ".join(f"{n.split(': ', 1)[1]} ({pct(k)})" for n, k in usadas_b) +
  f". Acumulando, 1 − (1 − 0,85)(1 − 0,75)(1 − 0,70) = {br(total_b * 100, 3)}%. Os filmes de "
  "ficção científica dos anos 2010 que não são tensos (Interestelar, A Chegada) combinam só em gênero × década (75%) e "
  "gênero × era do cinema (70%), que acumulam 92,5%. Duna, de 2021, combina em gênero e clima (85%) e na era do cinema "
  "contemporâneo (70%), o que dá 95,5%. Matrix e 2001 combinam só em gênero e clima e ficam em 85%.")
# ---- 10
H("10. Verificação")
bullets([
    "<b>Formato do arquivo.</b> Um leitor escrito à parte, a partir do código-fonte do SINTA, consumiu o arquivo "
    "oficial SECAJU.BCM (49.664 bytes) até o último byte, sem sobra, o que confirma o layout de cada seção.",
    f"<b>Autoverificação na geração.</b> Cada .bcm é relido por um leitor estrito logo após ser gravado; o programa "
    f"falha se sobrar ou faltar um byte. Resultado: intelectuais.bcm com {RI['vars']} variáveis, {br(RI['vals'])} valores, "
    f"{br(RI['regras'])} regras e {br(RI['prem'])} premissas ({br(RI['kb'], 0)} KB); filmes.bcm com {RF['vars']} variáveis, "
    f"{br(RF['vals'])} valores, {br(RF['regras'])} regras e {br(RF['prem'])} premissas ({br(RF['kb'], 0)} KB).",
    "<b>Abertura e consulta no SINTA.</b> Os dois arquivos foram abertos no Expert SINTA e consultados de ponta a "
    "ponta (perguntas, resultados e janelas de apoio), sem mensagem de erro ou arquivo corrompido.",
    "<b>Coerência dos rankings.</b> O CNF mostrado pelo SINTA coincide com o calculado pelas fórmulas e com o cálculo à mão da "
    "seção 9.3.",
    "<b>Ajuste motivado pelo teste.</b> Na primeira consulta de filmes, a sinopse e a ficha técnica apareciam sem o "
    "título do filme, o que impedia associar cada linha à recomendação. O título passou a abrir cada uma dessas "
    "linhas, e a consulta foi repetida para as capturas finais.",
])

# ---- 11
H("11. Decisões e limitações")
bullets([
    "<b>Domínio do sistema 1.</b> O grupo restringiu o domínio a intelectuais e não modelou características físicas "
    "(altura, cor de cabelo etc.), por não ajudarem a recomendar um pensador. As características usadas são época, região, "
    "gênero, Nobel e estar vivo (seção 6.1).",
    "<b>Origem dos dados.</b> A base foi compilada pelo grupo a partir de conhecimento geral sobre cada pessoa e filme. "
    "Durações, classificações indicativas, prêmios e a época de atuação são aproximados e não foram conferidos item a "
    "item em fontes primárias; a época indica o período de atuação principal e pode ser discutível em casos limítrofes.",
    "<b>Valores de CNF.</b> Foram escolhidos pelo grupo por critério de especificidade (seção 5.3), sem calibração "
    "estatística. O ranking depende da ordem entre eles, mais do que dos valores absolutos.",
    "<b>Critérios suaves.</b> Época, região, gênero etc. aumentam a confiança, mas não eliminam candidatos: "
    "um item que casa em um só critério ainda aparece, com CNF baixo. Isso é intencional (o usuário sempre recebe "
    "uma lista), mas significa, por exemplo, que filmes de classificação mais alta que a escolhida podem aparecer "
    "por outros critérios.",
    "<b>Escala.</b> São " + f"{N_P} pessoas e {N_F} filmes. A ampliação é simples (uma linha por item em dados.py), "
    "e o gerador cria todas as regras associadas.",
    "<b>Conteúdo não incluído.</b> Séries e novelas, previstas como opcionais, não foram modeladas.",
    "<b>Desempenho.</b> Mesmo com " + f"{br(RF['regras'])} regras, a consulta do sistema 2 foi concluída em poucos segundos (tempo não medido com precisão).",
    "<b>Indicador de vida.</b> A marcação de pessoa viva vale para a data de compilação da base e deve ser revista "
    "se a base for atualizada.",
    "<b>Plataforma.</b> O SINTA é um programa Windows; as capturas foram feitas sob Wine, o que não altera o "
    "comportamento da base.",
])

# ---- 12
H("12. Conclusão")
P(f"Os dois sistemas especialistas foram implementados e executam no Expert SINTA: um recomenda intelectuais e "
  f"suas obras, o outro recomenda filmes com sinopse e ficha técnica, somando {br(RI['regras'] + RF['regras'])} regras. "
  "O ponto central foi tratar a base de conhecimento como dados e gerar variáveis, regras e o próprio arquivo "
  "binário por código, o que garantiu consistência entre milhares de regras e tornou a base fácil de ampliar. "
  "O modelo de fatores de confiança do SINTA mostrou-se adequado a recomendações: cada critério que combina soma "
  "evidência, e o resultado é um ranking explicável, que pôde ser conferido à mão. A execução no SINTA confirmou "
  "o formato do arquivo gerado e o comportamento esperado das regras.")

# ---- Apêndices
S.append(PageBreak())
H("Apêndice A — Intelectuais da base")
lin = []
for p in sorted(ID.PESSOAS, key=lambda p: (ID.EPOCAS.index(p["epoca"]), p["nome"])):
    marc = "".join(m for m, k in (("♀", "mulher"), ("N", "nobel"), ("V", "vivo")) if p[k])
    lin.append([p["nome"], p["epoca"], p["regiao"], ", ".join(p["areas"]), p["obra"], marc])
tabela(["Nome", "Época", "Região", "Áreas", "Obra principal", "Marc."], lin,
       [0.15, 0.13, 0.11, 0.17, 0.37, 0.07], "Intelectuais por época. Marcadores: ♀ mulher, N Nobel, V vivo.",
       pequena=True)
S.append(PageBreak())
H("Apêndice B — Filmes da base")
lin = []
for f in sorted(FD.FILMES, key=lambda f: f["titulo"]):
    lin.append([f["titulo"], f["ano"], f["origem"], ", ".join(f["generos"]), f["diretor"], f"{f['dur']} min",
                f["classif"], ("O" if f["oscar"] else "") + ("R" if f["real"] else "")])
tabela(["Título", "Ano", "Origem", "Gêneros", "Diretor", "Duração", "Classif.", "Marc."], lin,
       [0.2, 0.06, 0.08, 0.19, 0.18, 0.1, 0.09, 0.1], "Filmes em ordem alfabética. Marcadores: O Oscar, R fatos reais.",
       pequena=True)


# ------------------------------------------------------------------ PDF
def rodape(canvas, doc):
    canvas.saveState()
    canvas.setFont("Sans", 9)
    canvas.drawCentredString(A4[0] / 2, 1.3 * cm, str(doc.page))
    canvas.restoreState()


doc = SimpleDocTemplate(str(SAIDA), pagesize=A4, leftMargin=2.3 * cm, rightMargin=2.3 * cm, topMargin=2.2 * cm,
                        bottomMargin=2.2 * cm, title="Relatório — Trabalho 3", author=AUTORES,
                        subject="Sistemas Especialistas — Expert SINTA")
doc.build(S, onFirstPage=rodape, onLaterPages=rodape)
print("gerado:", SAIDA.name, f"({SAIDA.stat().st_size // 1024} KB)")
