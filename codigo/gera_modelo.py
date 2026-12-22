"""Modelo em branco no formato da Unisanta Science and Technology; gera manuscrito/modelo/Modelo_Unisanta_SAT.docx.

A revista não publica um modelo para baixar. Este arquivo reproduz o leiaute medido nos artigos do v. 15, n. 1
(2026) e as diretrizes antigas da página de submissões (2020). Antes de submeter, peça o modelo oficial à equipe
editorial, se houver, e confira as regras atuais na página da revista.
Uso (na raiz do repositório):  python3 codigo/gera_modelo.py
"""
from pathlib import Path

from docx_unisanta import (LARG_COL, Documento, caixa, equacao, legenda, p, referencia, secao, subsecao, tabela,
                           texto)

RAIZ = Path(__file__).resolve().parent.parent
LOGO = RAIZ / "referencias" / "origem" / "unisanta" / "logo_unisanta.png"     # só na cópia local


def monta():
    d = Documento()
    A = d.add

    A(p("TituloArtigo", "Título do Artigo em Português,\nem até Duas Linhas"))
    A(p("Autores", "Primeiro Autor^{1}, Segundo Autor^{2} e Terceiro Autor^{1}"))
    A(p("Afiliacao", "^{1} Instituição, Departamento ou Laboratório, Endereço, Cidade/UF, CEP."))
    A(p("Afiliacao", "^{2} Instituição, Departamento ou Laboratório, Endereço, Cidade/UF, CEP."))
    A(p("Email", "**E-mail:** autor.correspondente@instituicao.br"))
    A(p("Recebido", "Received Mmm, AAAA"))
    A(p("Resumo", "**Resumo:** Resumo em português, em um único parágrafo, com o objetivo, o método, os "
                  "principais resultados e a conclusão. O texto do resumo usa 10 pt e o rótulo, 11 pt em negrito.",
        tam=20).replace("<w:r><w:rPr><w:b/><w:sz w:val=\"20\"/>", "<w:r><w:rPr><w:b/><w:sz w:val=\"22\"/>", 1))
    A(p("PalavrasChave", "**Palavras-chave:** Termo 1, Termo 2, Termo 3").replace(
        "<w:r><w:rPr><w:b/></w:rPr>", "<w:r><w:rPr><w:b/><w:sz w:val=\"22\"/><w:szCs w:val=\"22\"/></w:rPr>", 1))
    A(p("TituloArtigo", "Paper Title in English,\nup to Two Lines", '<w:spacing w:before="200"/>'))
    A(p("Resumo", "**Abstract:** The abstract in English is always required, even when the paper is written in "
                  "Portuguese. It should be the translation of the Portuguese abstract."))
    A(p("PalavrasChave", "**Keywords:** Term 1, Term 2, Term 3"))
    d.inicia_colunas()

    A(secao("Introdução", 1))
    T = lambda s, recuo=True: A(texto(s, recuo))          # noqa: E731
    T("Este modelo reproduz o leiaute dos artigos publicados no v. 15, n. 1 (2026) da *Unisanta Science and "
      "Technology*. A revista não oferece um modelo para baixar; confirme as regras com a equipe editorial antes "
      "da submissão.")
    T("As diretrizes publicadas pela revista pedem artigos em português ou inglês, com título e resumo sempre também "
      "em inglês, no máximo 12 páginas, e referências numeradas entre colchetes na ordem de citação, como em [1] "
      "ou [1], [2]. A avaliação é duplo-cega: a versão submetida não deve identificar os autores, no texto nem nas "
      "propriedades do arquivo.")
    T("O corpo usa Times New Roman 10 pt, em duas colunas de 8,3 cm com 0,5 cm entre elas, com recuo de 0,5 cm na "
      "primeira linha de cada parágrafo. A página tem 21,0 cm × 28,5 cm. O cabeçalho, o rodapé, o volume e as "
      "páginas são preenchidos pela revista.")

    A(secao("Elementos do texto", 2))
    A(subsecao("2.1", "Equações"))
    T("As equações ficam centradas na coluna, com o número entre parênteses à direita:")
    A(equacao(r"D_{c}=\mu-\lambda,\quad D_{ct}=\mu+\lambda-1.", 1))
    T("e são citadas no texto como Equação (1).", recuo=False)

    A(subsecao("2.2", "Figuras e tabelas"))
    T("Figuras e tabelas ficam em quadros com borda. A legenda da figura vem abaixo dela e a da tabela, acima, "
      "com o rótulo em negrito. Um elemento largo pode ocupar a largura das duas colunas.")
    A(caixa(p("Figura", "[inserir a figura aqui]", '<w:spacing w:before="600" w:after="600"/><w:keepNext/>')
            + legenda("Figura", 1, "Legenda da figura, terminada em ponto."), LARG_COL),
      p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))
    tab = tabela([["Coluna 1", "Coluna 2", "Coluna 3"], ["a", "0,50", "1,00"], ["b", "0,25", "0,75"]],
                 [1500, 1400, 1400], alinhamento="lcc")
    A(caixa(legenda("Tabela", 1, "Legenda da tabela, terminada em ponto.", ultimo=False) + tab
            + p("CorpoSemRecuo", "", '<w:spacing w:after="0"/>'), LARG_COL),
      p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))

    A(secao("Conclusão", 3))
    T("Texto da conclusão.")

    A(secao("Agradecimentos"))
    T("Agradecimentos e fontes de financiamento, se houver. Na versão submetida para avaliação, omita o que "
      "identifique os autores.")

    A(secao("Referências"))
    A(referencia(1, "SOBRENOME, A. B.; SOBRENOME, C. D. Título do artigo. *Nome do Periódico*, v. 1, n. 2, "
                    "p. 10–20, 2026. DOI: https://doi.org/10.xxxx/xxxxx."))
    A(referencia(2, "SOBRENOME, A. B. *Título do livro*: subtítulo. 2. ed. Cidade: Editora, 2026."))
    A(referencia(3, "SOBRENOME, A. B. Título do trabalho. In: NOME DO EVENTO, 10., 2026, Cidade. *Anais* [...]. "
                    "Cidade: Editora, 2026. p. 1–6."))

    destino = RAIZ / "manuscrito" / "modelo" / "Modelo_Unisanta_SAT.docx"
    destino.parent.mkdir(parents=True, exist_ok=True)
    d.salva(destino, "Autor et al.", "Vol.XX NoX", "AAAA", titulo="Modelo Unisanta Science and Technology",
            autor="", logo=LOGO if LOGO.exists() else None)
    print("gravado", destino)


if __name__ == "__main__":
    monta()
