# Trabalho 3 — Sistemas Especialistas (Expert SINTA)

Fundamentos da Inteligência Artificial — UTFPR Santa Helena (prof. Thiago Naves).

Alunos: Lucas Scheffer Hundsdorfer (RA 2651149) e Gabriel Lima Scheffler (RA 2677180).

Dois sistemas especialistas em formato `.bcm`, prontos para abrir no Expert SINTA:

| Sistema | Arquivo | Regras | Premissas | Variáveis | Valores |
|---|---|---:|---:|---:|---:|
| Recomendador de **intelectuais** (191 pessoas) | `entrega/intelectuais.bcm` | 1.535 | 2.670 | 11 | 613 |
| Recomendador de **filmes** (188 filmes) | `entrega/filmes.bcm` | 4.773 | 8.596 | 15 | 1.083 |

`entrega/*.txt` traz as regras em texto legível (sintaxe SE/E/ENTÃO do SINTA), útil para
conferir e para apresentar.

## Como executar

1. Abra o Expert SINTA (`ExSINTA.exe`; no Linux via Wine: `wine ExSINTA.exe`).
2. `Arquivo | Abrir` e escolha o `.bcm`.
3. `Consulta | Executar` (botão ▶) e responda às perguntas.
4. Os resultados aparecem em janelas de objetivo, com o CNF (confiança) de cada indicação.

## Sistema 1 — Intelectuais

Foco em cientistas, filósofos e pensadores (Antiguidade ao século XXI), com forte presença
de brasileiros e de mulheres da ciência.

- **Perguntas:** área de interesse (multi), época, região, tipo de contribuição (multi),
  destacar mulheres, quer Nobel, quer pensador vivo.
- **Objetivos:** `intelectual recomendado`, `obra recomendada`, `contribuição principal`.
- **Encadeamento:** `área → grande área`; `intelectual → obra / contribuição`.

## Sistema 2 — Filmes

Filmes nacionais e internacionais (incluindo documentários), de 1922 a 2024.

- **Perguntas:** gênero (multi), tom (multi), década, origem (multi), duração, ocasião,
  classificação máxima, ator favorito (multi), diretor favorito (multi), Oscar, fatos reais.
- **Objetivos:** `filme recomendado`, `sinopse do filme`, `ficha técnica`.
- **Encadeamento:** `década → era do cinema`; `filme → sinopse / ficha`.

## Como o conhecimento é modelado

- **Encadeamento para trás:** o SINTA parte dos objetivos e só pergunta o que nenhuma regra
  consegue concluir.
- **Fatores de confiança (CNF):** cada regra conclui com CNF próprio (ex.: área+época = 90%,
  região = 70%). As premissas multiplicam; duas regras que concluem o mesmo valor acumulam
  como `a + b − a·b`. Quanto mais critérios casam, maior o CNF no ranking.
- **Uma regra por combinação**, porque o SINTA não tem parênteses (E/OU misturados são ambíguos).
  Isso explica o número alto de regras.
- Época/região/etc. são critérios **suaves** (aumentam a confiança), não filtros rígidos.

## Estrutura do projeto

```
comum/bcm.py           escritor/leitor do formato .bcm (deduzido do código Delphi do SINTA)
base_intelectuais/     dados.py (fonte do conhecimento), gerar.py (regras), construir.py
base_filmes/           idem
construir_tudo.py      regenera tudo e popula entrega/
relatorio/             gera o relatório em PDF (figuras.py + gerar_relatorio.py)
```

Para mudar o conhecimento (adicionar uma pessoa ou um filme): edite `dados.py` da base e rode
`python3 construir_tudo.py`.
Para regenerar o relatório: `cd relatorio && python3 figuras.py && python3 gerar_relatorio.py`
(gera `entrega/Relatório - Trabalho 3.pdf`; requer `reportlab`, `matplotlib` e `Pillow`).

## Verificação no Expert SINTA

Os dois `.bcm` foram abertos e **consultados no Expert SINTA (sob Wine 9.0)**. As capturas de
tela estão em `entrega/prints/` (perguntas e resultados dos dois sistemas).

| Consulta | Resultado no SINTA | CNF calculado pelas fórmulas |
|---|---|---|
| Intelectuais: Física, século XX, Europa, teoria | 9 pessoas em 98,8% (Einstein, Noether, Hawking, Planck, Bohr, Heisenberg, Schrödinger, Meitner, Penrose) · Curie e Rutherford 97% · Feynman 96% | idem |
| Filmes: ficção científica, tenso, anos 2010 | Bacurau, A Origem, Mad Max, Gravidade 98,875% · Duna 95,5% · Interestelar, A Chegada, Blade Runner 2049, Vingadores 92,5% · Matrix 85% | idem |

O ranking do SINTA coincide com o cálculo pelas fórmulas; a diferença é só arredondamento e a ordem dos empates. O encadeamento também
funciona: a obra, a contribuição, a sinopse e a ficha técnica aparecem alinhadas ao filme/pessoa.

## Conferir os dados antes de entregar

- Durações, classificações indicativas, prêmios e épocas foram escritos de memória. Os pontos
  mais incertos: classificação indicativa dos filmes brasileiros, Toy Story (só tem Oscar
  honorário, marcado "não") e Titanic (marcado "não baseado em fatos reais" por ter
  personagens fictícios).
- Nomes de valor têm no máximo 255 caracteres (limite do formato); o `construir.py` avisa.
