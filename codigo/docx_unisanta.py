"""Monta um .docx no formato da Unisanta Science and Technology, sem modelo de base.

A revista não publica modelo para baixar. O formato aqui segue os artigos publicados no v. 15, n. 1 (2026),
medidos nos PDFs (referencias/origem/unisanta/): página de 21,0 x 28,5 cm; margens de 2,0 cm (esq.),
1,9 cm (dir.), 2,9 cm (sup.) e 3,2 cm (inf.); Times New Roman; título com 19 pt em negrito; autores com 11 pt
em negrito; afiliações, e-mail, resumo, abstract e corpo com 10 pt; títulos de seção com 12 pt em negrito e
maiúsculas; o corpo em duas colunas; figuras em quadros com borda; referências numeradas entre colchetes.
Cabeçalho da primeira página com a linha da revista e o quadro com o logotipo; nas demais, o nome dos autores
centrado sobre um fio. Rodapé com o número da página e a linha "Copyright © ano ISESC".

Equações: equações nativas do Word (OMML), a partir de um subconjunto de LaTeX (o conversor é o do repositório
~/artigo-lpa2v-para-extrator, codigo/docx_sjee.py, com alguns símbolos a mais).
Marcação nos textos:  **negrito**  *itálico*  $matemática$  ^{sobrescrito}  _{subscrito}  __revisão__  [[texto revisto]]
(azul e sublinhado, aceita marcação interna; desligado com a variável de ambiente SEM_MARCA=1).
Só a biblioteca padrão.
"""
import os
import re
import struct
from pathlib import Path
import zipfile
from datetime import datetime, timezone
from xml.sax.saxutils import escape

# ---------------- geometria (twips: 1 cm = 567) ----------------
CM = 567
PAG_L, PAG_A = 11906, 16159                       # 21,0 x 28,5 cm
MARG = {"top": int(2.9 * CM), "right": int(1.9 * CM), "bottom": int(3.2 * CM), "left": int(2.0 * CM),
        "header": int(0.8 * CM), "footer": int(2.0 * CM)}
LARG_TEXTO = PAG_L - MARG["left"] - MARG["right"]  # 9696
ESPACO_COL = int(0.5 * CM)
LARG_COL = (LARG_TEXTO - ESPACO_COL) // 2          # 4706

NS = ('xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
      'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
      'xmlns:o="urn:schemas-microsoft-com:office:office" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
      'xmlns:v="urn:schemas-microsoft-com:vml" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:w10="urn:schemas-microsoft-com:office:word" '
      'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
      'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" '
      'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
      'mc:Ignorable="w14"')

# ---------------- matemática: subconjunto de LaTeX -> OMML ----------------
GREGAS = {"mu": "μ", "lambda": "λ", "theta": "θ", "varepsilon": "ε", "sigma": "σ", "Delta": "Δ",
          "le": "≤", "ge": "≥", "leq": "≤", "geq": "≥", "cdot": "·", "pm": "±", "approx": "≈", "in": "∈",
          "times": "×", "to": "→", "rightarrow": "→", "ne": "≠", "neq": "≠", "quad": "\u2003", ",": "\u2009",
          ";": "\u2005", "infty": "∞", "ldots": "…", "varphi": "φ", "phi": "φ", "alpha": "α", "beta": "β",
          "minus": "−", "pi": "π", "perp": "⊥", "top": "⊤", "bot": "⊥", "{": "{", "}": "}", "lfloor": "⌊",
          "rfloor": "⌋", "mid": "|", "sum": "∑", "leftarrow": "←", "gets": "←", "lt": "<", "gt": ">", "%": "%"}
FONTE_MAT = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'


def _mr(texto, estilo=None):
    if not texto:
        return ""
    pr = {"nor": "<m:rPr><m:nor/></m:rPr>", "p": '<m:rPr><m:sty m:val="p"/></m:rPr>', None: ""}[estilo]
    return f'<m:r>{pr}{FONTE_MAT}<m:t xml:space="preserve">{escape(texto)}</m:t></m:r>'


class _Mat:
    def __init__(self, s):
        self.s, self.i = s, 0

    def grupo(self):
        self.brancos()
        if self.s[self.i] == "{":
            self.i += 1
            x = self.expr("}")
            self.i += 1
            return x
        return self.atomo()

    def bruto(self):
        self.brancos()
        assert self.s[self.i] == "{", self.s[self.i:]
        j = self.s.index("}", self.i)
        t = self.s[self.i + 1:j]
        self.i = j + 1
        return t

    def brancos(self):
        while self.i < len(self.s) and self.s[self.i] == " ":
            self.i += 1

    def expr(self, fim=None):
        out = []
        while self.i < len(self.s):
            c = self.s[self.i]
            if fim and self.s.startswith(fim, self.i):
                break
            if c == " ":
                self.i += 1
                continue
            base = self.atomo()
            sub = sup = None
            while self.i < len(self.s) and self.s[self.i] in "_^":
                op = self.s[self.i]
                self.i += 1
                if op == "_":
                    sub = self.grupo()
                else:
                    sup = self.grupo()
            if sub and sup:
                base = f"<m:sSubSup><m:e>{base}</m:e><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup></m:sSubSup>"
            elif sub:
                base = f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"
            elif sup:
                base = f"<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>"
            out.append(base)
        return "".join(out)

    def atomo(self):
        c = self.s[self.i]
        if c == "{":
            return self.grupo()
        if c.isdigit():
            m = re.match(r"\d+([.,]\d+)?", self.s[self.i:])
            self.i += len(m.group(0))
            return _mr(m.group(0))
        if c != "\\":
            self.i += 1
            return _mr({"-": "−", "*": "·", "'": "′"}.get(c, c))
        m = re.match(r"\\([A-Za-z]+|.)", self.s[self.i:])
        nome = m.group(1)
        self.i += len(m.group(0))
        if nome == "frac":
            n, d = self.grupo(), self.grupo()
            return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"
        if nome == "sqrt":
            return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{self.grupo()}</m:e></m:rad>'
        if nome in ("text", "mathrm"):
            return _mr(self.bruto(), "nor" if nome == "text" else "p")
        if nome == "op":
            return _mr(self.bruto(), "p")
        if nome == "abs":
            return ('<m:d><m:dPr><m:begChr m:val="|"/><m:endChr m:val="|"/></m:dPr>'
                    f"<m:e>{self.grupo()}</m:e></m:d>")
        if nome == "paren":
            return f"<m:d><m:e>{self.grupo()}</m:e></m:d>"
        if nome == "colchete":
            return f'<m:d><m:dPr><m:begChr m:val="["/><m:endChr m:val="]"/></m:dPr><m:e>{self.grupo()}</m:e></m:d>'
        if nome in ("hat", "bar", "tilde"):
            chr_ = {"hat": "̂", "bar": "̅", "tilde": "̃"}[nome]
            return f'<m:acc><m:accPr><m:chr m:val="{chr_}"/></m:accPr><m:e>{self.grupo()}</m:e></m:acc>'
        if nome == "cases":
            self.brancos()
            assert self.s[self.i] == "{"
            prof, j = 0, self.i
            while True:
                prof += {"{": 1, "}": -1}.get(self.s[j], 0)
                if prof == 0:
                    break
                j += 1
            miolo = self.s[self.i + 1:j]
            self.i = j + 1
            corpo = ""
            for linha in miolo.split("\\\\"):
                partes = [_Mat(t).expr() for t in linha.split("&")]
                corpo += "<m:e>" + _mr("\u2003\u2003").join(partes) + "</m:e>"
            return ('<m:d><m:dPr><m:begChr m:val="{"/><m:endChr m:val=""/></m:dPr><m:e>'
                    f"<m:eqArr>{corpo}</m:eqArr></m:e></m:d>")
        if nome in ("log", "min", "max", "med", "sin", "se", "senão", "mediana"):
            return _mr(nome, "p")
        if nome == "_":
            return _mr("_")
        return _mr(GREGAS[nome])


def omml(tex):
    return f"<m:oMath>{_Mat(tex).expr()}</m:oMath>"


# ---------------- texto ----------------
MARCAR = os.environ.get("SEM_MARCA") is None


def _r(texto, b=False, i=False, sup=False, sub=False, rev=False, tam=None, fonte=None, azul=False):
    if not texto:
        return ""
    pr = ""
    if fonte:
        pr += f'<w:rFonts w:ascii="{fonte}" w:hAnsi="{fonte}" w:cs="{fonte}"/>'
    pr += ("<w:b/>" if b else "") + ("<w:i/>" if i else "")
    pr += '<w:color w:val="C00000"/><w:u w:val="single"/>' if rev else ""
    pr += '<w:color w:val="0000FF"/><w:u w:val="single"/>' if (azul and MARCAR) else ""
    pr += f'<w:sz w:val="{tam}"/><w:szCs w:val="{tam}"/>' if tam else ""
    pr += '<w:vertAlign w:val="superscript"/>' if sup else ('<w:vertAlign w:val="subscript"/>' if sub else "")
    pr = f"<w:rPr>{pr}</w:rPr>" if pr else ""
    partes = texto.split("\n")
    corpo = "<w:br/>".join(f'<w:t xml:space="preserve">{escape(p)}</w:t>' for p in partes)
    return f"<w:r>{pr}{corpo}</w:r>"


_TOKENS = re.compile(r"(\[\[.*?\]\]|\$[^$]+\$|__[^_]+__|\*\*[^*]+\*\*|\*[^*]+\*|\^\{[^}]*\}|_\{[^}]*\})")


def runs(marcado, b=False, i=False, tam=None, azul=False):
    """Converte **negrito**, *itálico*, $matemática$, ^{sup}, _{sub} e [[revisto]] em runs; b, i, tam e azul valem
    para todos."""
    out = []
    for tok in _TOKENS.split(marcado):
        if not tok:
            continue
        if tok.startswith("[[") and tok.endswith("]]"):
            out.append(runs(tok[2:-2], b=b, i=i, tam=tam, azul=True))
        elif tok.startswith("$") and len(tok) > 1:
            out.append(omml(tok[1:-1]))
        elif tok.startswith("__") and len(tok) > 4:
            out.append(_r(tok[2:-2], b=b, i=i, rev=True, tam=tam, azul=azul))
        elif tok.startswith("**"):
            out.append(runs(tok[2:-2], b=True, i=i, tam=tam, azul=azul))
        elif tok.startswith("*") and len(tok) > 1:
            out.append(runs(tok[1:-1], b=b, i=True, tam=tam, azul=azul))
        elif tok.startswith("^{"):
            out.append(_r(tok[2:-1], b=b, i=i, sup=True, tam=tam, azul=azul))
        elif tok.startswith("_{"):
            out.append(_r(tok[2:-1], b=b, i=i, sub=True, tam=tam, azul=azul))
        else:
            out.append(_r(tok, b=b, i=i, tam=tam, azul=azul))
    return "".join(out)


def p(estilo, marcado="", extra_ppr="", bruto="", **kw):
    return f'<w:p><w:pPr><w:pStyle w:val="{estilo}"/>{extra_ppr}</w:pPr>{runs(marcado, **kw)}{bruto}</w:p>'


def texto(marcado, recuo=True):
    return p("Corpo" if recuo else "CorpoSemRecuo", marcado)


def secao(titulo, num=None):
    rotulo = f"{num}.\t" if num is not None else ""
    return p("Secao", rotulo + titulo.upper())


def subsecao(num, titulo):
    return p("Subsecao", f"{num}\t{titulo}")


def equacao(tex, num, largura=LARG_COL):
    pr = (f'<w:tabs><w:tab w:val="center" w:pos="{largura // 2}"/><w:tab w:val="right" w:pos="{largura}"/>'
          '</w:tabs>')
    return (f'<w:p><w:pPr><w:pStyle w:val="Equacao"/>{pr}</w:pPr><w:r><w:tab/></w:r>{omml(tex)}'
            f'<w:r><w:tab/></w:r>{_r(f"({num})")}</w:p>')


def item(marcado):
    return p("Item", "•\t" + marcado)


def referencia(n, marcado):
    return p("Referencia", f"[{n}]\t{marcado}")


def _png_dim(dados):
    return struct.unpack(">II", dados[16:24])


def _jpeg_ou_png_dim(dados):
    if dados[:8] == b"\x89PNG\r\n\x1a\n":
        return _png_dim(dados)
    raise ValueError("só PNG")


def _bordas(sz=6, lados=("top", "left", "bottom", "right"), cor="000000"):
    return "".join(f'<w:{l} w:val="single" w:sz="{sz}" w:space="0" w:color="{cor}"/>' for l in lados)


def _drawing(rid, n, cx, cy, nome, rid_svg=None):
    """Imagem em linha. Com rid_svg, o Word 2016+ usa o SVG (vetorial, inclusive no PDF) e o PNG é a reserva."""
    blip = f'<a:blip r:embed="{rid}"/>' if not rid_svg else (
        f'<a:blip r:embed="{rid}"><a:extLst><a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}">'
        f'<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="{rid_svg}"/>'
        '</a:ext></a:extLst></a:blip>')
    return ('<w:r><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:docPr id="{n}" name="{nome}"/><wp:cNvGraphicFramePr>'
            '<a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/>'
            '</wp:cNvGraphicFramePr><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr>'
            f'<pic:cNvPr id="{n}" name="{nome}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill>'
            f'{blip}<a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm>'
            f'<a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/>'
            '</a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')


def caixa(conteudo, largura=LARG_COL, margem=85):
    """Quadro de uma célula com borda, como os das figuras publicadas na revista."""
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{largura}" w:type="dxa"/><w:jc w:val="center"/>'
            f'<w:tblBorders>{_bordas(6)}</w:tblBorders><w:tblLayout w:type="fixed"/>'
            f'<w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="{margem}" w:type="dxa"/>'
            f'<w:bottom w:w="40" w:type="dxa"/><w:right w:w="{margem}" w:type="dxa"/></w:tblCellMar>'
            f'</w:tblPr><w:tblGrid><w:gridCol w:w="{largura}"/></w:tblGrid>'
            f'<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:tcW w:w="{largura}" w:type="dxa"/></w:tcPr>'
            f'{conteudo}</w:tc></w:tr></w:tbl>')


def legenda(rotulo, n, marcado, ultimo=True):
    """Figura 1. texto  (rótulo em negrito, como nos artigos publicados)."""
    extra = "" if ultimo else "<w:keepNext/>"
    return p("Legenda", f"**{rotulo} {n}.** {marcado}", extra)


def tabela(linhas, larguras, cabecalho=1, alinhamento=None, sombra=(), tam=18, fios_extra=(), quebras=()):
    """Tabela com fios horizontais (acima, abaixo do cabeçalho e no fim), sem fios verticais.

    linhas: listas de textos marcados; larguras em twips; alinhamento: uma letra por coluna (l, c, r);
    sombra: células (linha, coluna) em cinza; fios_extra: índices de linhas com fio acima;
    quebras: índices de linhas depois das quais a tabela pode mudar de coluna ou página.
    """
    total = sum(larguras)
    alinhamento = alinhamento or "c" * len(larguras)
    x = (f'<w:tbl><w:tblPr><w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="center"/>'
         '<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
         '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/></w:tblBorders>'
         '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="45" w:type="dxa"/>'
         '<w:right w:w="45" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
         + "".join(f'<w:gridCol w:w="{w}"/>' for w in larguras) + "</w:tblGrid>")
    for k, linha in enumerate(linhas):
        x += '<w:tr><w:trPr><w:cantSplit/></w:trPr>'
        if len(linha) == 1 and len(larguras) > 1:          # uma célula só, mesclada em toda a largura
            fio = '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>' if k in fios_extra else ""
            x += (f'<w:tc><w:tcPr><w:tcW w:w="{total}" w:type="dxa"/><w:gridSpan w:val="{len(larguras)}"/>'
                  + (f"<w:tcBorders>{fio}</w:tcBorders>" if fio else "") + '<w:vAlign w:val="center"/></w:tcPr>'
                  + p("TabelaTexto", linha[0], '<w:jc w:val="left"/><w:keepNext/>', tam=tam) + "</w:tc></w:tr>")
            continue
        for c, (w, cel) in enumerate(zip(larguras, linha)):
            fio = ""
            if k == cabecalho - 1:
                fio = '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
            if k in fios_extra:
                fio += '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
            jc = {"l": "left", "c": "center", "r": "right"}[alinhamento[c]]
            x += (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>'
                  + (f"<w:tcBorders>{fio}</w:tcBorders>" if fio else "")
                  + ('<w:shd w:val="clear" w:color="auto" w:fill="E6E6E6"/>' if (k, c) in sombra else "")
                  + '<w:vAlign w:val="center"/></w:tcPr>'
                  + p("TabelaTexto", cel, f'<w:jc w:val="{jc}"/>' + ("<w:keepNext/>" if k < len(linhas) - 1 and k not in quebras else ""),
                      tam=tam, b=k < cabecalho)
                  + "</w:tc>")
        x += "</w:tr>"
    return x + "</w:tbl>"


def quadro_algoritmo(titulo_marcado, entrada, linhas, largura=LARG_COL, tam=17):
    """Pseudocódigo num quadro: legenda, entradas/saídas e passos numerados com recuo por nível."""
    def par(marc, esq=0, pend=0, ultimo=False):
        ind = (f'<w:ind w:left="{esq + pend}" w:hanging="{pend}"/>' if pend else f'<w:ind w:left="{esq}"/>')
        return p("Algoritmo", marc, ("" if ultimo else "<w:keepNext/>") + ind, tam=tam)
    corpo = p("Legenda", titulo_marcado, "<w:keepNext/>")
    corpo += "".join(par(c) for c in entrada)
    corpo += "".join(par(f"{k + 1}:\t{t}", esq=255 * nivel, pend=300, ultimo=k == len(linhas) - 1)
                     for k, (nivel, t) in enumerate(linhas))
    return caixa(corpo, largura)


# ---------------- estilos ----------------
def _estilo(sid, nome, rpr="", ppr="", base="Normal", nxt=None, tipo="paragraph"):
    return (f'<w:style w:type="{tipo}" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{nome}"/>'
            f'<w:basedOn w:val="{base}"/>' + (f'<w:next w:val="{nxt}"/>' if nxt else "") + '<w:qFormat/>'
            f'<w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


def _sz(meio_pts):
    return f'<w:sz w:val="{meio_pts}"/><w:szCs w:val="{meio_pts}"/>'


ESTILOS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    f'<w:styles {NS}>'
    '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="Times New Roman" '
    'w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="20"/><w:szCs w:val="20"/>'
    '<w:lang w:val="pt-BR" w:eastAsia="pt-BR" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>'
    '<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault>'
    '</w:docDefaults>'
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
    '<w:pPr><w:jc w:val="both"/></w:pPr></w:style>'
    '<w:style w:type="character" w:default="1" w:styleId="Fontepargpadro"><w:name w:val="Default Paragraph Font"/>'
    '<w:uiPriority w:val="1"/><w:semiHidden/></w:style>'
    '<w:style w:type="table" w:default="1" w:styleId="Tabelanormal"><w:name w:val="Normal Table"/><w:semiHidden/>'
    '<w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/>'
    '<w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/>'
    '</w:tblCellMar></w:tblPr></w:style>'
    + _estilo("TituloArtigo", "Unisanta título", "<w:b/>" + _sz(38),
              '<w:keepNext/><w:spacing w:before="120" w:after="120" w:line="228" w:lineRule="auto"/><w:jc w:val="center"/>')
    + _estilo("Autores", "Unisanta autores", "<w:b/>" + _sz(22), '<w:spacing w:after="160"/><w:jc w:val="center"/>')
    + _estilo("Afiliacao", "Unisanta afiliação", _sz(20), '<w:ind w:left="142" w:hanging="142"/><w:jc w:val="left"/>')
    + _estilo("Email", "Unisanta e-mail", _sz(20), '<w:spacing w:before="140"/><w:jc w:val="center"/>')
    + _estilo("Recebido", "Unisanta recebido", "<w:i/>" + _sz(20), '<w:spacing w:after="200"/><w:jc w:val="center"/>')
    + _estilo("Resumo", "Unisanta resumo", _sz(20), '<w:spacing w:after="100"/><w:jc w:val="both"/>')
    + _estilo("PalavrasChave", "Unisanta palavras-chave", _sz(20),
              '<w:spacing w:after="160"/><w:ind w:left="113"/><w:jc w:val="left"/>')
    + _estilo("Corpo", "Unisanta corpo", _sz(20), '<w:spacing w:after="100"/><w:ind w:firstLine="284"/><w:jc w:val="both"/>')
    + _estilo("CorpoSemRecuo", "Unisanta corpo sem recuo", _sz(20), '<w:spacing w:after="100"/><w:jc w:val="both"/>')
    + _estilo("Secao", "Unisanta seção", "<w:b/>" + _sz(24),
              '<w:keepNext/><w:keepLines/><w:spacing w:before="220" w:after="120"/><w:tabs><w:tab w:val="left" '
              'w:pos="397"/></w:tabs><w:ind w:left="397" w:hanging="397"/><w:jc w:val="left"/>', nxt="Corpo")
    + _estilo("Subsecao", "Unisanta subseção", "<w:b/>" + _sz(20),
              '<w:keepNext/><w:keepLines/><w:spacing w:before="140" w:after="80"/><w:tabs><w:tab w:val="left" '
              'w:pos="397"/></w:tabs><w:ind w:left="397" w:hanging="397"/><w:jc w:val="left"/>', nxt="Corpo")
    + _estilo("Equacao", "Unisanta equação", _sz(20), '<w:spacing w:before="60" w:after="100"/><w:jc w:val="left"/>')
    + _estilo("Item", "Unisanta item", _sz(20),
              '<w:spacing w:after="60"/><w:tabs><w:tab w:val="left" w:pos="454"/></w:tabs>'
              '<w:ind w:left="454" w:hanging="227"/><w:jc w:val="both"/>')
    + _estilo("Figura", "Unisanta figura", "", '<w:keepNext/><w:spacing w:before="40" w:after="60"/><w:jc w:val="center"/>')
    + _estilo("Legenda", "Unisanta legenda", _sz(20), '<w:spacing w:before="40" w:after="40"/><w:jc w:val="both"/>')
    + _estilo("TabelaTexto", "Unisanta tabela", _sz(18), '<w:suppressAutoHyphens/><w:spacing w:before="10" w:after="10"/><w:jc w:val="center"/>')
    + _estilo("Algoritmo", "Unisanta algoritmo", _sz(17), '<w:spacing w:before="0" w:after="10"/><w:jc w:val="left"/>')
    + _estilo("Referencia", "Unisanta referência", _sz(20),
              '<w:spacing w:after="30"/><w:tabs><w:tab w:val="left" w:pos="397"/></w:tabs>'
              '<w:ind w:left="397" w:hanging="397"/><w:jc w:val="left"/>')
    + _estilo("Cabecalho", "Unisanta cabeçalho", _sz(20), '<w:jc w:val="center"/>')
    + _estilo("Rodape", "Unisanta rodapé", _sz(18), '<w:jc w:val="left"/>')
    + "</w:styles>")


def _cabecalho_primeira(linha1, linha2, rid_logo):
    """Linha da revista à esquerda, sobre um fio; quadro com logotipo, nome e ISSN à direita."""
    esq, dir_ = LARG_TEXTO - int(3.6 * CM), int(3.6 * CM)
    logo = _drawing(rid_logo, 901, int(1.45 * 360000), int(1.45 * 360000 * 108 / 118), "logo") if rid_logo else ""
    cel_esq = (f'<w:tc><w:tcPr><w:tcW w:w="{esq}" w:type="dxa"/><w:tcBorders>'
               '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/></w:tcBorders>'
               '<w:vAlign w:val="bottom"/></w:tcPr>'
               f'{p("Rodape", linha1, tam=20, b=True, i=True)}{p("Rodape", linha2, tam=18)}</w:tc>')
    cel_dir = (f'<w:tc><w:tcPr><w:tcW w:w="{dir_}" w:type="dxa"/><w:tcBorders>{_bordas(6)}</w:tcBorders>'
               '<w:vAlign w:val="center"/></w:tcPr>'
               f'<w:p><w:pPr><w:pStyle w:val="Cabecalho"/><w:spacing w:before="40"/></w:pPr>{logo}</w:p>'
               f'{p("Cabecalho", "UNISANTA", tam=16, b=True)}'
               f'{p("Cabecalho", "Science and Technology", tam=16, b=True, i=True)}'
               f'{p("Cabecalho", "ISSN 2317-1316", tam=20, b=True)}</w:tc>')
    tbl = (f'<w:tbl><w:tblPr><w:tblW w:w="{LARG_TEXTO}" w:type="dxa"/><w:tblLayout w:type="fixed"/>'
           '<w:tblCellMar><w:left w:w="0" w:type="dxa"/><w:right w:w="40" w:type="dxa"/></w:tblCellMar>'
           f'</w:tblPr><w:tblGrid><w:gridCol w:w="{esq}"/><w:gridCol w:w="{dir_}"/></w:tblGrid>'
           f'<w:tr>{cel_esq}{cel_dir}</w:tr></w:tbl>')
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr {NS}>{tbl}<w:p><w:pPr><w:pStyle w:val="Cabecalho"/><w:spacing w:after="0" w:line="120" w:lineRule="exact"/></w:pPr></w:p></w:hdr>'


def _cabecalho_demais(autores):
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr {NS}>'
            '<w:p><w:pPr><w:pStyle w:val="Cabecalho"/><w:pBdr><w:bottom w:val="single" w:sz="8" w:space="1" '
            'w:color="000000"/></w:pBdr><w:spacing w:before="560" w:after="0"/></w:pPr>'
            f'{runs(autores, b=True)}</w:p></w:hdr>')


def _rodape(texto_esq, xml_revista):
    campo = ('<w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
             '<w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
             '<w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
             '<w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r>'
             '<w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>')
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {NS}>'
            '<w:p><w:pPr><w:pStyle w:val="Rodape"/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" '
            'w:color="000000"/></w:pBdr><w:jc w:val="right"/></w:pPr>' + campo + '</w:p>'
            f'<w:p><w:pPr><w:pStyle w:val="Rodape"/><w:tabs><w:tab w:val="left" w:pos="{int(4.6 * CM)}"/></w:tabs>'
            f'<w:spacing w:before="20"/></w:pPr>{runs(texto_esq, tam=18)}<w:r><w:tab/></w:r>'
            f'{xml_revista}</w:p></w:ftr>')


def _sect(colunas, primeira=False, continua=True):
    refs = ('<w:headerReference w:type="default" r:id="rIdH2"/><w:headerReference w:type="first" r:id="rIdH1"/>'
            '<w:footerReference w:type="default" r:id="rIdF2"/><w:footerReference w:type="first" r:id="rIdF1"/>')
    cols = (f'<w:cols w:num="2" w:space="{ESPACO_COL}"/>' if colunas == 2 else '<w:cols w:space="720"/>')
    return (f'<w:sectPr>{refs}' + ('<w:type w:val="continuous"/>' if continua else "")
            + f'<w:pgSz w:w="{PAG_L}" w:h="{PAG_A}"/>'
            f'<w:pgMar w:top="{MARG["top"]}" w:right="{MARG["right"]}" w:bottom="{MARG["bottom"]}" '
            f'w:left="{MARG["left"]}" w:header="{MARG["header"]}" w:footer="{MARG["footer"]}" w:gutter="0"/>'
            f'{cols}' + ("<w:titlePg/>" if primeira else "") + '<w:docGrid w:linePitch="360"/></w:sectPr>')


class Documento:
    """Corpo do artigo. A primeira parte (título a palavras-chave) vai em uma coluna; chame inicia_colunas()
    antes da introdução. largura_total_inicio()/fim() cercam uma figura ou tabela que ocupa as duas colunas."""

    def __init__(self):
        self.corpo = []
        self.imagens = []              # (rId, nome, bytes)
        self.n_desenho = 100
        self.secao_atual_primeira = True

    def add(self, *xml):
        self.corpo.extend(xml)

    def _quebra(self, colunas, primeira, continua=True):
        """Fecha a seção corrente (com `colunas` colunas) num parágrafo vazio e mínimo.

        A seção 1 (título a palavras-chave) e a seção 2 (início do corpo) começam na página 1 e têm primeira
        página diferente; as seções seguintes (em torno de uma figura larga) não, para que uma página que comece
        nelas não receba o cabeçalho da primeira página.
        """
        self.add('<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>'
                 f'{_sect(colunas, primeira=primeira, continua=continua)}</w:pPr></w:p>')

    def inicia_colunas(self):
        self._quebra(1, primeira=True, continua=False)          # fim da seção 1 (uma coluna)

    def largura_total_inicio(self):
        self._quebra(2, primeira=self.secao_atual_primeira)
        self.secao_atual_primeira = False

    def largura_total_fim(self):
        self._quebra(1, primeira=False)

    def imagem(self, caminho_png, largura_cm):
        """Insere o PNG; se houver um .svg de mesmo nome ao lado, embute-o também, e o Word usa o vetor."""
        caminho_png = Path(caminho_png)
        dados = caminho_png.read_bytes()
        w, h = _jpeg_ou_png_dim(dados)
        n = len(self.imagens) + 1
        rid = f"rIdImg{n}"
        self.imagens.append((rid, f"imagem{n}.png", dados))
        rid_svg = None
        svg = caminho_png.with_suffix(".svg")
        if svg.exists():
            rid_svg = f"rIdSvg{n}"
            self.imagens.append((rid_svg, f"imagem{n}.svg", svg.read_bytes()))
        cx = int(largura_cm * 360000)
        cy = int(cx * h / w)
        self.n_desenho += 1
        return (f'<w:p><w:pPr><w:pStyle w:val="Figura"/></w:pPr>'
                f'{_drawing(rid, self.n_desenho, cx, cy, f"Figura {n}", rid_svg)}</w:p>')

    def figura(self, caminho_png, n, legenda_marcada, largura_total=False, largura_cm=None):
        larg = LARG_TEXTO if largura_total else LARG_COL
        larg_cm = largura_cm or (larg - 2 * 85) / CM - 0.05
        # sem moldura, como as figuras do livro IARAP: imagem centrada, presa à legenda por keepNext
        img = self.imagem(caminho_png, larg_cm).replace('<w:pStyle w:val="Figura"/>', '<w:pStyle w:val="Figura"/><w:keepNext/>')
        self.add(img + legenda("Figura", n, legenda_marcada), p("CorpoSemRecuo", "", '<w:spacing w:after="60"/>'))

    def salva(self, destino, autores_cabecalho, revista, ano, titulo="", autor="", logo=None):
        cabeca = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  f'<w:document {NS}><w:body>')
        doc = cabeca + "".join(self.corpo) + _sect(2, primeira=self.secao_atual_primeira) + "</w:body></w:document>"
        rels = ['<Relationship Id="rIdEst" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
                '<Relationship Id="rIdCfg" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>',
                '<Relationship Id="rIdH1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>',
                '<Relationship Id="rIdH2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header2.xml"/>',
                '<Relationship Id="rIdF1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>',
                '<Relationship Id="rIdF2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer2.xml"/>']
        rels += [f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                 f'Target="media/{nome}"/>' for rid, nome, _ in self.imagens]
        rels_doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships '
                    'xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(rels)
                    + "</Relationships>")
        logo_bytes = open(logo, "rb").read() if logo else None
        rels_h1 = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships '
                   'xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   + ('<Relationship Id="rIdLogo" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                      'relationships/image" Target="media/logo.png"/>' if logo_bytes else "") + "</Relationships>")
        tipos = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 '<Default Extension="png" ContentType="image/png"/><Default Extension="svg" ContentType="image/svg+xml"/>'
                 '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                 '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
                 '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
                 + "".join(f'<Override PartName="/word/{x}.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.{t}+xml"/>'
                           for x, t in (("header1", "header"), ("header2", "header"), ("footer1", "footer"), ("footer2", "footer")))
                 + '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
                 '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
                 '</Types>')
        rels_pac = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships '
                    'xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
                    '</Relationships>')
        agora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties '
                'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
                'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
                f'<dc:title>{escape(titulo)}</dc:title><dc:creator>{escape(autor)}</dc:creator>'
                f'<cp:lastModifiedBy>{escape(autor)}</cp:lastModifiedBy><dc:language>pt-BR</dc:language>'
                f'<dcterms:created xsi:type="dcterms:W3CDTF">{agora}</dcterms:created>'
                f'<dcterms:modified xsi:type="dcterms:W3CDTF">{agora}</dcterms:modified></cp:coreProperties>')
        app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties '
               'xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
               '<Application>Microsoft Office Word</Application></Properties>')
        cfg = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               f'<w:settings {NS}><w:autoHyphenation/><w:consecutiveHyphenLimit w:val="2"/>'
               '<w:hyphenationZone w:val="284"/><w:defaultTabStop w:val="284"/>'
               '<w:characterSpacingControl w:val="doNotCompress"/><m:mathPr><m:mathFont m:val="Cambria Math"/>'
               '<m:dispDef/><m:lMargin m:val="0"/><m:rMargin m:val="0"/><m:defJc m:val="centerGroup"/>'
               '<m:wrapIndent m:val="1440"/><m:intLim m:val="subSup"/><m:naryLim m:val="undOvr"/></m:mathPr>'
               '<w:themeFontLang w:val="pt-BR"/><w:doNotAutoCompressPictures/><w:compat><w:compatSetting w:name="compatibilityMode" '
               'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>')
        linha1 = f"Unisanta Science and Technology, {ano}"
        linha2 = (f"Published Online {ano} {revista}\u2003\u2003http://periodicos.unisanta.br/index.php/sat")
        revista_rod = (_r("Unisanta Science and Technology", b=True, i=True, tam=18)
                       + _r(" (pp-pp) p.p.  ISSN 2317-1316", b=True, tam=18))
        partes = {
            "[Content_Types].xml": tipos, "_rels/.rels": rels_pac, "docProps/core.xml": core, "docProps/app.xml": app,
            "word/document.xml": doc, "word/styles.xml": ESTILOS, "word/settings.xml": cfg,
            "word/_rels/document.xml.rels": rels_doc, "word/_rels/header1.xml.rels": rels_h1,
            "word/header1.xml": _cabecalho_primeira(linha1, linha2, "rIdLogo" if logo_bytes else None),
            "word/header2.xml": _cabecalho_demais(autores_cabecalho),
            "word/footer1.xml": _rodape(f"Copyright © {ano} ISESC.", revista_rod),
            "word/footer2.xml": _rodape(f"Copyright © {ano} ISESC.", revista_rod),
        }
        with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zo:
            for nome, conteudo in partes.items():
                zo.writestr(nome, conteudo.encode("utf-8"))
            for _, nome, dados in self.imagens:
                zo.writestr(f"word/media/{nome}", dados)
            if logo_bytes:
                zo.writestr("word/media/logo.png", logo_bytes)
