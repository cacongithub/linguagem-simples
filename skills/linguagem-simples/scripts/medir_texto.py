#!/usr/bin/env python3
"""Mede a clareza de um texto em português e confere uma reescrita.

Dois comandos:

    medir_texto.py analisar TEXTO
        Mede frases, parágrafos, legibilidade, voz passiva, jargões e siglas.

    medir_texto.py comparar ORIGINAL NOVO
        Mede os dois textos e confere se valores, datas, horários, prazos,
        números, e-mails e links do original continuam na versão nova.

TEXTO pode ser um arquivo .txt, .md ou .docx, ou "-" para ler da entrada
padrão. O script só lê os arquivos indicados e escreve o resultado na saída.
Não usa internet nem bibliotecas externas.

As medidas são aproximações feitas com regras simples. Servem para apontar
onde olhar, não para dar nota final: quem decide é a leitura de uma pessoa.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

LETRAS = "A-Za-zÀ-ÖØ-öø-ÿ"
MAIUSCULAS = "A-ZÀ-ÖØ-Þ"

LIMITE_FRASE = 25        # palavras: acima disso a frase é considerada longa
META_MEDIA_FRASE = 20    # palavras por frase, em média
LIMITE_PARAGRAFO = 100   # palavras
META_FLESCH = 50         # a partir daqui o texto é "fácil"

RE_TOKEN = re.compile(rf"[{LETRAS}]+(?:-[{LETRAS}]+)*|\d+(?:[.,/:\-]\d+)*")
RE_PALAVRA = re.compile(rf"[{LETRAS}]+")

# ---------------------------------------------------------------- leitura


def ler_docx(caminho: Path) -> str:
    """Extrai o texto dos parágrafos de um .docx sem bibliotecas externas."""
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(caminho) as pacote:
        raiz = ElementTree.fromstring(pacote.read("word/document.xml"))
    paragrafos = []
    for paragrafo in raiz.iter(ns + "p"):
        partes = []
        for no in paragrafo.iter():
            if no.tag == ns + "t":
                partes.append(no.text or "")
            elif no.tag == ns + "tab":
                partes.append(" ")
            elif no.tag in (ns + "br", ns + "cr"):
                partes.append("\n")
        paragrafos.append("".join(partes))
    return "\n\n".join(paragrafos)


def ler_texto(origem: str) -> str:
    if origem == "-":
        return sys.stdin.read()
    caminho = Path(origem)
    if not caminho.is_file():
        raise SystemExit(f"Arquivo não encontrado: {origem}")
    if caminho.suffix.lower() == ".docx":
        return ler_docx(caminho)
    dados = caminho.read_bytes()
    for codificacao in ("utf-8-sig", "cp1252"):
        try:
            return dados.decode(codificacao)
        except UnicodeDecodeError:
            continue
    return dados.decode("utf-8", errors="replace")


# ------------------------------------------------------- blocos e frases

RE_TITULO_MD = re.compile(r"^#{1,6}\s+(.*)$")
RE_ITEM = re.compile(
    r"^(?:[-*•–·▪◦]\s+|\(?\d{1,3}(?:\.\d{1,3})*[.)]\s+|[a-z]\)\s+|[IVXLC]{1,6}\s*[-–—.)]\s+|§\s*\d+[º°o]?\s*[-–.]?\s*)"
    r"(?P<resto>\S.*)$"
)
RE_LINHA_VAZIA_DE_TEXTO = re.compile(r"^[\s\-=_*|:~.]+$")
RE_FIM_DE_FRASE = re.compile(r"[.!?…:;,]$")

ABREVIATURAS_ANTES_DE_NOME = (
    "sr|sra|srs|sras|dr|dra|drs|dras|prof|profa|exmo|exma|ilmo|ilma|eng|adv|"
    "des|gov|pref|dep|sen|cia|ltda|av|rod|trav|tel|v|sa|exa|sas|exas"
)
RE_ABREV = re.compile(rf"\b({ABREVIATURAS_ANTES_DE_NOME})\.", re.IGNORECASE)
RE_ABREV_NUMERO = re.compile(r"\b(p|pp|pág|págs|pag|fl|fls|n|art|arts|inc|item|proc)\.(?=\s*[\dIVX])", re.IGNORECASE)
RE_INICIAL = re.compile(rf"\b([{MAIUSCULAS}])\.(?=\s+[{MAIUSCULAS}])")
RE_CORTE_FRASE = re.compile(
    rf"([.!?…]+[\"”’»)\]]*)\s+(?=[“\"‘«(\[]*[{MAIUSCULAS}0-9])"
)
PONTO_PROTEGIDO = "\u2024"


def limpar_marcas(linha: str) -> str:
    """Tira a marcação Markdown que não é texto para o leitor."""
    linha = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", linha)
    linha = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", linha)
    linha = re.sub(r"(\*\*|__|\*|`)", "", linha)
    return linha.strip()


def separar_blocos(texto: str) -> list[dict]:
    """Divide o texto em parágrafos, itens de lista e títulos."""
    blocos: list[dict] = []
    linhas_do_paragrafo: list[str] = []

    def fechar_paragrafo() -> None:
        if not linhas_do_paragrafo:
            return
        linhas = list(linhas_do_paragrafo)
        linhas_do_paragrafo.clear()
        # Cabeçalho, endereço, assinatura: várias linhas curtas sem pontuação.
        if len(linhas) > 1 and not any(RE_FIM_DE_FRASE.search(l) for l in linhas):
            blocos.extend({"tipo": "titulo", "texto": l} for l in linhas)
            return
        junto = " ".join(linhas)
        palavras = RE_TOKEN.findall(junto)
        letras = [c for c in junto if c.isalpha()]
        proporcao_maiusculas = (
            sum(1 for c in letras if c.isupper()) / len(letras) if letras else 0
        )
        termina_como_frase = bool(re.search(r"[.!?…:;]$", junto))
        if (not termina_como_frase and len(palavras) <= 12) or (
            proporcao_maiusculas >= 0.7 and len(palavras) <= 15
        ):
            blocos.append({"tipo": "titulo", "texto": junto})
        else:
            blocos.append({"tipo": "paragrafo", "texto": junto})

    for bruta in texto.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        linha = bruta.strip()
        if not linha or RE_LINHA_VAZIA_DE_TEXTO.match(linha):
            fechar_paragrafo()
            continue
        titulo = RE_TITULO_MD.match(linha)
        if titulo:
            fechar_paragrafo()
            blocos.append({"tipo": "titulo", "texto": limpar_marcas(titulo.group(1))})
            continue
        if linha.startswith("|"):
            fechar_paragrafo()
            for celula in linha.strip("|").split("|"):
                if celula.strip():
                    blocos.append({"tipo": "item", "texto": limpar_marcas(celula)})
            continue
        item = RE_ITEM.match(linha)
        if item:
            fechar_paragrafo()
            blocos.append({"tipo": "item", "texto": limpar_marcas(item.group("resto"))})
            continue
        continua_item = (
            blocos
            and blocos[-1]["tipo"] == "item"
            and not linhas_do_paragrafo
            and bruta[:1] in (" ", "\t")
        )
        if continua_item:
            blocos[-1]["texto"] += " " + limpar_marcas(linha)
            continue
        linhas_do_paragrafo.append(limpar_marcas(linha.lstrip("> ")))
    fechar_paragrafo()
    return blocos


def separar_frases(texto: str) -> list[str]:
    protegido = RE_ABREV.sub(lambda m: m.group(1) + PONTO_PROTEGIDO, texto)
    protegido = RE_ABREV_NUMERO.sub(lambda m: m.group(1) + PONTO_PROTEGIDO, protegido)
    protegido = RE_INICIAL.sub(lambda m: m.group(1) + PONTO_PROTEGIDO, protegido)
    partes = RE_CORTE_FRASE.sub("\\1\x01", protegido).split("\x01")
    frases = [p.replace(PONTO_PROTEGIDO, ".").strip() for p in partes]
    # Um pedaço sem nenhuma letra ("12.1.", "3)") é numeração, não frase.
    return [f for f in frases if RE_PALAVRA.search(f)]


# ------------------------------------------------------------ legibilidade

VOGAIS = set("aeiouáàâãéêíóôõúü")


def contar_silabas(palavra: str) -> int:
    """Conta sílabas de forma aproximada (núcleos de vogal, ditongos juntos)."""
    p = palavra.lower()
    p = re.sub(r"([qg])u(?=[aeioáéíóâêôã])", r"\1", p)
    total = 0
    i = 0
    while i < len(p):
        if p[i] not in VOGAIS:
            i += 1
            continue
        total += 1
        j = i + 1
        while j < len(p) and p[j] in VOGAIS:
            anterior, atual = p[j - 1], p[j]
            ditongo = atual in "iu" or (anterior in "ãõ" and atual in "eo")
            if not ditongo:
                total += 1
            j += 1
        i = j
    return max(total, 1)


def faixa_flesch(indice: float) -> str:
    if indice >= 75:
        return "muito fácil"
    if indice >= 50:
        return "fácil"
    if indice >= 25:
        return "difícil"
    return "muito difícil"


# ---------------------------------------------------------------- detectores

_AUXILIAR = (
    r"(?:é|são|foi|foram|era|eram|será|serão|seria|seriam|seja|sejam|fosse|"
    r"fossem|for|forem|sendo|sido|ser)"
)
_PARTICIPIO = (
    rf"[{LETRAS}]+(?:ad|id|íd)[oa]s?|feit[oa]s?|dit[oa]s?|escrit[oa]s?|vist[oa]s?|"
    r"post[oa]s?|abert[oa]s?|pag[oa]s?|entregues?|aceit[oa]s?|eleit[oa]s?|"
    r"impress[oa]s?|suspens[oa]s?|extint[oa]s?|inclus[oa]s?|cobert[oa]s?|"
    r"propost[oa]s?|dispost[oa]s?|compost[oa]s?|previst[oa]s?|inscrit[oa]s?|"
    r"descrit[oa]s?|expedid[oa]s?"
)
RE_PASSIVA = re.compile(
    rf"(?<![{LETRAS}])({_AUXILIAR})\s+"
    rf"(?:(?:[{LETRAS}]+mente|já|não|também|ainda|devidamente)\s+)?"
    rf"({_PARTICIPIO})(?![{LETRAS}])",
    re.IGNORECASE,
)
# Adjetivos e substantivos que parecem particípio mas não formam voz passiva.
NAO_PARTICIPIOS = {
    "lado", "estado", "passado", "resultado", "mercado", "cuidado", "advogado",
    "privado", "elevado", "delicado", "adequado", "errado", "obrigado",
    "obrigada", "sentido", "ouvido", "marido", "partido", "pedido", "conteúdo",
    "atrasado", "atrasada", "casado", "casada", "ocupado", "ocupada",
    "apaixonado", "cansado", "cansada", "engraçado", "complicado", "complicada",
    "comprido", "querido", "querida", "divertido", "parecido", "parecida",
}
RE_ACENTO_FORA_DO_PARTICIPIO = re.compile(r"[áéóúâêôàãõ]")

RE_SE = re.compile(rf"(?<![{LETRAS}-])([{LETRAS}]{{3,}}-se)(?![{LETRAS}-])", re.IGNORECASE)

_VERBO_LEVE = (
    r"(?:realiz|efetu|proced|promov|execut)[a-zà-ÿ]*|fazer|faz|fazem|fez|"
    r"fizeram|fará|farão|faça|façam|dar|dá|dão|deu|deram|dará|darão|dê|deem"
)
RE_NOMINALIZACAO = re.compile(
    rf"(?<![{LETRAS}])({_VERBO_LEVE})\s+"
    r"(?:(?:a|o|as|os|à|ao|às|aos|um|uma|seu|sua|seus|suas)\s+)?"
    rf"([{LETRAS}]+(?:ção|ções|são|sões|mento|mentos|agem|agens|ência|ências|"
    r"ância|âncias|tura|turas)|início|continuidade|andamento|prosseguimento|entrada|baixa)"
    rf"(?![{LETRAS}])",
    re.IGNORECASE,
)

RE_SIGLA = re.compile(rf"(?<![{LETRAS}0-9])([{MAIUSCULAS}]{{2}}[{MAIUSCULAS}0-9]{{0,6}})(?![{LETRAS}0-9])")
RE_ROMANO = re.compile(r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")
UFS = {
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS",
    "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC",
    "SP", "SE", "TO",
}
NAO_SIGLAS = {"LTDA", "ME", "EPP", "EIRELI", "SA", "OK", "NR", "OBS", "PS", "INFORMAR"}
SIGLAS_COMUNS = {
    "CPF", "RG", "CEP", "CNPJ", "CNH", "SUS", "INSS", "FGTS", "PIX", "SMS",
    "PDF", "TV", "ONG", "IPTU", "IPVA", "MEI", "ENEM", "PIS", "CLT", "SAC",
}


def carregar_glossario() -> list[dict]:
    caminho = Path(__file__).with_name("glossario.json")
    try:
        termos = json.loads(caminho.read_text(encoding="utf-8"))["termos"]
    except (OSError, ValueError, KeyError):
        return []
    preparados = []
    for termo in termos:
        padrao = termo.get("regex") or re.escape(termo["termo"])
        preparados.append(
            {
                "termo": termo["termo"],
                "sugestao": termo["sugestao"],
                "tipo": termo["tipo"],
                "re": re.compile(
                    rf"(?<![{LETRAS}-])(?:{padrao})(?![{LETRAS}-])", re.IGNORECASE
                ),
            }
        )
    # Termos mais longos primeiro, para "cumpre salientar" vencer "salientar".
    preparados.sort(key=lambda t: len(t["termo"]), reverse=True)
    return preparados


def achar_jargoes(texto: str, glossario: list[dict]) -> list[dict]:
    ocupado = [False] * len(texto)
    achados = []
    for termo in glossario:
        formas: list[str] = []
        for m in termo["re"].finditer(texto):
            if any(ocupado[m.start():m.end()]):
                continue
            for i in range(m.start(), m.end()):
                ocupado[i] = True
            formas.append(m.group(0))
        if formas:
            achados.append(
                {
                    "termo": termo["termo"],
                    "tipo": termo["tipo"],
                    "ocorrencias": len(formas),
                    "como_aparece": sorted({f.lower() for f in formas}),
                    "sugestao": termo["sugestao"],
                }
            )
    achados.sort(key=lambda a: (-a["ocorrencias"], a["termo"]))
    return achados


def achar_siglas(texto: str) -> list[dict]:
    """Lista as siglas e diz se o nome completo aparece antes delas."""
    linhas_normais = []
    for linha in texto.split("\n"):
        letras = [c for c in linha if c.isalpha()]
        maiusculas = sum(1 for c in letras if c.isupper())
        if len(letras) >= 8 and maiusculas / len(letras) >= 0.6:
            linhas_normais.append(" " * len(linha))   # linha toda em maiúsculas
        else:
            linhas_normais.append(linha)
    corpo = "\n".join(linhas_normais)

    contagem: dict[str, int] = {}
    primeira: dict[str, int] = {}
    for m in RE_SIGLA.finditer(corpo):
        sigla = m.group(1)
        if sigla in UFS or sigla in NAO_SIGLAS or RE_ROMANO.match(sigla):
            continue
        if corpo[max(0, m.start() - 2):m.start()] == "R$":
            continue
        contagem[sigla] = contagem.get(sigla, 0) + 1
        primeira.setdefault(sigla, m.start())

    resultado = []
    for sigla, total in contagem.items():
        s = re.escape(sigla)
        explicacao = re.search(
            rf"\(\s*{s}\s*\)|{s}\s*\(\s*[{LETRAS}]{{3,}}|{s}\s*[-–—]\s*[{MAIUSCULAS}][a-zà-ÿ]{{2,}}",
            texto,
        )
        if not explicacao:
            situacao = "sem nome completo"
        elif explicacao.start() <= primeira[sigla]:
            situacao = "ok"
        else:
            situacao = "nome completo só aparece depois do primeiro uso"
        resultado.append(
            {
                "sigla": sigla,
                "ocorrencias": total,
                "situacao": situacao,
                "muito_conhecida": sigla in SIGLAS_COMUNS,
            }
        )
    resultado.sort(key=lambda r: primeira[r["sigla"]])
    return resultado


def resumir(texto: str, limite: int = 160) -> str:
    texto = " ".join(texto.split())
    return texto if len(texto) <= limite else texto[: limite - 1].rstrip() + "…"


# ------------------------------------------------------------------ análise


def analisar(texto: str, glossario: list[dict] | None = None) -> dict:
    glossario = carregar_glossario() if glossario is None else glossario
    blocos = separar_blocos(texto)
    paragrafos = [b for b in blocos if b["tipo"] == "paragrafo"]
    itens = [b for b in blocos if b["tipo"] == "item"]
    titulos = [b for b in blocos if b["tipo"] == "titulo"]

    frases: list[str] = []
    for bloco in paragrafos + itens:
        frases.extend(separar_frases(bloco["texto"]))
    tamanhos = [len(RE_TOKEN.findall(f)) for f in frases]
    corrido = "\n".join(b["texto"] for b in blocos if b["tipo"] != "titulo")

    palavras = RE_PALAVRA.findall(corrido)
    total_tokens = sum(tamanhos)
    total_frases = len(frases)
    media_frase = total_tokens / total_frases if total_frases else 0.0
    silabas = sum(contar_silabas(p) for p in palavras)
    silabas_por_palavra = silabas / len(palavras) if palavras else 0.0
    # Índice de Flesch adaptado ao português (Martins et al., 1996).
    flesch = (
        248.835 - 1.015 * media_frase - 84.6 * silabas_por_palavra
        if palavras and total_frases
        else 0.0
    )

    longas = sorted(
        (
            {"palavras": n, "texto": resumir(f)}
            for f, n in zip(frases, tamanhos)
            if n > LIMITE_FRASE
        ),
        key=lambda d: -d["palavras"],
    )
    tamanhos_paragrafos = [len(RE_TOKEN.findall(p["texto"])) for p in paragrafos]
    paragrafos_longos = sorted(
        (
            {"palavras": n, "texto": resumir(p["texto"], 100)}
            for p, n in zip(paragrafos, tamanhos_paragrafos)
            if n > LIMITE_PARAGRAFO
        ),
        key=lambda d: -d["palavras"],
    )

    passivas = []
    for m in RE_PASSIVA.finditer(corrido):
        participio = m.group(2).lower()
        if participio in NAO_PARTICIPIOS:
            continue
        if RE_ACENTO_FORA_DO_PARTICIPIO.search(participio):
            continue   # válido, rápido, líquido: adjetivos, não particípios
        passivas.append(" ".join(m.group(0).split()))
    com_se = [m.group(1) for m in RE_SE.finditer(corrido)]
    nominalizacoes = [" ".join(m.group(0).split()) for m in RE_NOMINALIZACAO.finditer(corrido)]

    jargoes = achar_jargoes(corrido, glossario)
    graves = [j for j in jargoes if j["tipo"] != "formal"]
    siglas = achar_siglas(texto)
    siglas_pendentes = [
        s for s in siglas if s["situacao"] != "ok" and not s["muito_conhecida"]
    ]

    percentual_passiva = 100 * len(passivas) / total_frases if total_frases else 0.0
    metas = [
        {
            "meta": f"Média de até {META_MEDIA_FRASE} palavras por frase",
            "valor": round(media_frase, 1),
            "atingida": bool(total_frases) and media_frase <= META_MEDIA_FRASE,
        },
        {
            "meta": f"Nenhuma frase com mais de {LIMITE_FRASE} palavras",
            "valor": len(longas),
            "atingida": not longas,
        },
        {
            "meta": f"Nenhum parágrafo com mais de {LIMITE_PARAGRAFO} palavras",
            "valor": len(paragrafos_longos),
            "atingida": not paragrafos_longos,
        },
        {
            "meta": f"Índice de leitura de {META_FLESCH} ou mais (fácil)",
            "valor": round(flesch, 1),
            "atingida": bool(palavras) and flesch >= META_FLESCH,
        },
        {
            "meta": "Nenhum jargão, juridiquês, estrangeirismo ou frase de enchimento",
            "valor": sum(j["ocorrencias"] for j in graves),
            "atingida": not graves,
        },
        {
            "meta": "Toda sigla pouco conhecida vem depois do nome completo",
            "valor": len(siglas_pendentes),
            "atingida": not siglas_pendentes,
        },
        {
            "meta": "Voz passiva em no máximo 10% das frases",
            "valor": round(percentual_passiva, 1),
            "atingida": percentual_passiva <= 10,
        },
    ]

    return {
        "contagens": {
            "palavras": total_tokens,
            "frases": total_frases,
            "paragrafos": len(paragrafos),
            "itens_de_lista": len(itens),
            "titulos_e_linhas_soltas": len(titulos),
        },
        "frases": {
            "media_de_palavras": round(media_frase, 1),
            "maior_frase": max(tamanhos) if tamanhos else 0,
            "limite_para_frase_longa": LIMITE_FRASE,
            "total_de_frases_longas": len(longas),
            "frases_longas": longas[:15],
        },
        "paragrafos": {
            "media_de_palavras": round(
                sum(tamanhos_paragrafos) / len(tamanhos_paragrafos), 1
            )
            if tamanhos_paragrafos
            else 0.0,
            "limite_para_paragrafo_longo": LIMITE_PARAGRAFO,
            "paragrafos_longos": paragrafos_longos[:10],
        },
        "legibilidade": {
            "indice_flesch": round(flesch, 1),
            "faixa": faixa_flesch(flesch) if palavras and total_frases else "sem texto",
            "silabas_por_palavra": round(silabas_por_palavra, 2),
            "observacao": (
                "Índice de Flesch adaptado ao português: 75 a 100 muito fácil, "
                "50 a 75 fácil, 25 a 50 difícil, abaixo de 25 muito difícil. "
                "A contagem de sílabas é aproximada."
            ),
        },
        "voz_passiva": {
            "total": len(passivas),
            "percentual_das_frases": round(percentual_passiva, 1),
            "exemplos": passivas[:12],
        },
        "construcoes_com_se": {"total": len(com_se), "exemplos": sorted(set(com_se))[:12]},
        "substantivo_no_lugar_de_verbo": {
            "total": len(nominalizacoes),
            "exemplos": nominalizacoes[:12],
        },
        "termos_dificeis": {
            "total": sum(j["ocorrencias"] for j in graves),
            "termos": graves,
        },
        "palavras_formais": {
            "total": sum(j["ocorrencias"] for j in jargoes if j["tipo"] == "formal"),
            "termos": [j for j in jargoes if j["tipo"] == "formal"],
        },
        "siglas": siglas,
        "metas": metas,
        "metas_atingidas": f"{sum(1 for m in metas if m['atingida'])} de {len(metas)}",
    }


# -------------------------------------------------- conferência da reescrita

MESES = {
    "janeiro": 1, "fevereiro": 2, "março": 3, "marco": 3, "abril": 4, "maio": 5,
    "junho": 6, "julho": 7, "agosto": 8, "setembro": 9, "outubro": 10,
    "novembro": 11, "dezembro": 12,
}
_NOMES_MESES = "|".join(MESES)

RE_URL = re.compile(r"(?:https?://|www\.)[^\s<>()\[\]]+", re.IGNORECASE)
RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
RE_VALOR = re.compile(
    r"R\$\s*(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?"
    r"|(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?\s+rea(?:l|is)\b",
    re.IGNORECASE,
)
RE_DATA_NUMERICA = re.compile(r"(?<![\d/.-])(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})(?![\d/-])")
RE_DATA_EXTENSO = re.compile(
    rf"(?<!\d)(\d{{1,2}})[º°o]?\s+de\s+({_NOMES_MESES})(?:\s+de\s+(\d{{4}}))?", re.IGNORECASE
)
RE_MES_ANO = re.compile(rf"\b({_NOMES_MESES})(?:\s+de\s+|\s*/\s*)(\d{{4}})", re.IGNORECASE)
# "setembro e outubro de 2026": o ano vale para os dois meses.
RE_MESES_COM_UM_ANO = re.compile(
    rf"\b({_NOMES_MESES})((?:\s*,\s*(?:{_NOMES_MESES}))*\s+e\s+(?:{_NOMES_MESES})\s+de\s+(\d{{4}}))",
    re.IGNORECASE,
)
RE_DATA_SEM_ANO = re.compile(r"(?<![\d/.-])(\d{1,2})/(\d{1,2})(?![\d/.-])")
RE_HORA = re.compile(
    r"(?<![\d:,.])(\d{1,2})\s?h(?:\s?(\d{2}))?(?:min)?(?![a-zà-ÿ\d])"
    r"|(?<![\d:,.])(\d{1,2}):(\d{2})(?![\d:])"
    r"|(?<![\d:,.])(\d{1,2})\s+horas?\b",
    re.IGNORECASE,
)
RE_PERCENTUAL = re.compile(r"(\d+(?:,\d+)?)\s?%|(\d+(?:,\d+)?)\s+por\s+cento", re.IGNORECASE)
RE_NUMERO = re.compile(r"\d+(?:[.\-/]\d+)*(?:,\d+)?")
RE_MARCADOR_DE_LISTA = re.compile(r"(?m)^(\s*(?:[#>|*-]\s*)*)\(?\d{1,3}[.)](?=\s)")

_UNIDADES = {
    "zero": 0, "um": 1, "uma": 1, "dois": 2, "duas": 2, "três": 3, "quatro": 4,
    "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10,
    "onze": 11, "doze": 12, "treze": 13, "quatorze": 14, "catorze": 14,
    "quinze": 15, "dezesseis": 16, "dezessete": 17, "dezoito": 18,
    "dezenove": 19,
}
_DEZENAS = {
    "vinte": 20, "trinta": 30, "quarenta": 40, "cinquenta": 50, "sessenta": 60,
    "setenta": 70, "oitenta": 80, "noventa": 90,
}
_CENTENAS = {
    "cem": 100, "cento": 100, "duzentos": 200, "duzentas": 200, "trezentos": 300,
    "trezentas": 300, "quatrocentos": 400, "quatrocentas": 400, "quinhentos": 500,
    "quinhentas": 500, "seiscentos": 600, "seiscentas": 600, "setecentos": 700,
    "setecentas": 700, "oitocentos": 800, "oitocentas": 800, "novecentos": 900,
    "novecentas": 900,
}
_NUMERAIS = {**_UNIDADES, **_DEZENAS, **_CENTENAS, "mil": 1000}
RE_NUMERAL_POR_EXTENSO = re.compile(
    r"(?<![a-zà-ÿ])(?:" + "|".join(sorted(_NUMERAIS, key=len, reverse=True)) + r")"
    r"(?:\s+e\s+(?:" + "|".join(sorted(_NUMERAIS, key=len, reverse=True)) + r"))*(?![a-zà-ÿ])",
    re.IGNORECASE,
)


def numeros_por_extenso(texto: str) -> set[str]:
    """Valores escritos por extenso ("trinta", "cento e vinte"), como dígitos."""
    valores = set()
    for m in RE_NUMERAL_POR_EXTENSO.finditer(texto):
        partes = [p for p in re.split(r"\s+e\s+", m.group(0).lower()) if p]
        total = 0
        for parte in partes:
            valor = _NUMERAIS[parte]
            total = (total or 1) * 1000 if valor == 1000 else total + valor
        valores.add(str(total))
        valores.update(str(_NUMERAIS[p]) for p in partes)
    return valores


def _data_iso(dia: int, mes: int, ano: int | None) -> str | None:
    if not (1 <= dia <= 31 and 1 <= mes <= 12):
        return None
    if ano is None:
        return f"--{mes:02d}-{dia:02d}"
    if ano < 100:
        ano += 2000 if ano < 70 else 1900
    return f"{ano:04d}-{mes:02d}-{dia:02d}"


def extrair_itens_criticos(texto: str) -> dict[str, dict[str, str]]:
    """Itens que uma reescrita não pode perder, por tipo: {normalizado: como aparece}."""
    itens: dict[str, dict[str, str]] = {
        "link": {}, "e-mail": {}, "valor": {}, "data": {}, "horário": {},
        "percentual": {}, "número": {},
    }
    resto = RE_MARCADOR_DE_LISTA.sub(lambda m: m.group(1) + " ", texto)
    resto = RE_MESES_COM_UM_ANO.sub(
        lambda m: re.sub(
            rf"({_NOMES_MESES})(?=\s*,|\s+e\s)",
            lambda mes: f"{mes.group(1)} de {m.group(3)}",
            m.group(0),
            flags=re.IGNORECASE,
        ),
        resto,
    )

    def consumir(padrao: re.Pattern, tratar) -> None:
        nonlocal resto
        pedacos = []
        fim = 0
        for m in padrao.finditer(resto):
            chave = tratar(m)
            if chave is None:
                continue
            tipo, normalizado = chave
            itens[tipo].setdefault(normalizado, " ".join(m.group(0).split()))
            pedacos.append(resto[fim:m.start()])
            pedacos.append(" " * (m.end() - m.start()))
            fim = m.end()
        pedacos.append(resto[fim:])
        resto = "".join(pedacos)

    consumir(RE_URL, lambda m: ("link", m.group(0).rstrip(".,;:!?").lower().rstrip("/")))
    consumir(RE_EMAIL, lambda m: ("e-mail", m.group(0).rstrip(".").lower()))

    def valor(m):
        inteiro = (m.group(1) or m.group(3)).replace(".", "")
        centavos = (m.group(2) or m.group(4) or "0").ljust(2, "0")
        return ("valor", f"{int(inteiro)}.{centavos}")

    consumir(RE_VALOR, valor)

    def data_numerica(m):
        iso = _data_iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        return ("data", iso) if iso else None

    def data_extenso(m):
        ano = int(m.group(3)) if m.group(3) else None
        iso = _data_iso(int(m.group(1)), MESES[m.group(2).lower()], ano)
        return ("data", iso) if iso else None

    consumir(RE_DATA_NUMERICA, data_numerica)
    consumir(RE_DATA_EXTENSO, data_extenso)
    consumir(RE_MES_ANO, lambda m: ("data", f"{int(m.group(2)):04d}-{MESES[m.group(1).lower()]:02d}"))

    def hora(m):
        h = m.group(1) or m.group(3) or m.group(5)
        minutos = m.group(2) or m.group(4) or "00"
        if int(h) > 24 or int(minutos) > 59:
            return None
        return ("horário", f"{int(h):02d}:{minutos}")

    consumir(RE_HORA, hora)
    consumir(RE_PERCENTUAL, lambda m: ("percentual", (m.group(1) or m.group(2)) + "%"))

    def data_sem_ano(m):
        iso = _data_iso(int(m.group(1)), int(m.group(2)), None)
        return ("data", iso) if iso else None

    consumir(RE_DATA_SEM_ANO, data_sem_ano)
    consumir(RE_NUMERO, lambda m: ("número", m.group(0).replace(".", "").lstrip("0") or "0"))
    return itens


def _contexto(texto: str, trecho: str, margem: int = 50) -> str:
    posicao = texto.find(trecho)
    if posicao < 0:
        posicao = " ".join(texto.split()).find(trecho)
        texto = " ".join(texto.split())
    if posicao < 0:
        return trecho
    inicio = max(0, posicao - margem)
    fim = min(len(texto), posicao + len(trecho) + margem)
    recorte = " ".join(texto[inicio:fim].split())
    return ("…" if inicio > 0 else "") + recorte + ("…" if fim < len(texto) else "")


RE_OBRIGACAO = {
    "dever (deve, deverá, devem)": re.compile(r"(?<![a-zà-ÿ])dev(?:e|em|erá|erão|eria|eriam|a|am)(?![a-zà-ÿ])", re.IGNORECASE),
    "obrigatório, obrigado a, precisa, tem que": re.compile(
        r"obrigatóri[oa]s?|obrigatoriamente|obrigad[oa]s? a|(?<![a-zà-ÿ])precis(?:a|am|ará|arão)(?![a-zà-ÿ])|(?<![a-zà-ÿ])t[eê]m (?:que|de)(?![a-zà-ÿ])|é necessário|é preciso|necessariamente",
        re.IGNORECASE,
    ),
    "proibição (proibido, vedado, não pode)": re.compile(
        r"proibid[oa]s?|vedad[oa]s?|defeso|não (?:pode|podem|poderá|poderão|é permitid[oa]|será permitid[oa])",
        re.IGNORECASE,
    ),
    "permissão (pode, poderá, facultado, opcional)": re.compile(
        r"(?<!não )(?<![a-zà-ÿ])pod(?:e|em|erá|erão)(?![a-zà-ÿ])|facultad[oa]s?|opciona(?:l|is)|se quiser|se preferir",
        re.IGNORECASE,
    ),
}


def conferir_preservacao(original: str, novo: str) -> dict:
    itens_original = extrair_itens_criticos(original)
    itens_novo = extrair_itens_criticos(novo)
    extenso_original = numeros_por_extenso(original)
    extenso_novo = numeros_por_extenso(novo)

    ausentes = []
    novos = []
    for tipo, encontrados in itens_original.items():
        presentes = itens_novo[tipo]
        for normalizado, como_aparece in encontrados.items():
            if normalizado in presentes:
                continue
            if tipo == "data" and normalizado.startswith("--"):
                if any(d.endswith(normalizado[1:]) for d in presentes):
                    continue   # "15/01" no original, data completa na versão nova
            if tipo == "número" and normalizado in extenso_novo:
                continue       # "30" virou "trinta"
            ausentes.append(
                {
                    "tipo": tipo,
                    "no_original": como_aparece,
                    "trecho": _contexto(original, como_aparece),
                }
            )
    for tipo, encontrados in itens_novo.items():
        anteriores = itens_original[tipo]
        for normalizado, como_aparece in encontrados.items():
            if normalizado in anteriores:
                continue
            if tipo == "data" and any(
                a.startswith("--") and normalizado.endswith(a[1:]) for a in anteriores
            ):
                continue
            if tipo == "número" and normalizado in extenso_original:
                continue       # "trinta" virou "30"
            novos.append(
                {
                    "tipo": tipo,
                    "na_versao_nova": como_aparece,
                    "trecho": _contexto(novo, como_aparece),
                }
            )

    sinais = {}
    for nome, padrao in RE_OBRIGACAO.items():
        sinais[nome] = {
            "original": len(padrao.findall(original)),
            "versao_nova": len(padrao.findall(novo)),
        }

    return {
        "tudo_preservado": not ausentes,
        "itens_do_original_ausentes_na_versao_nova": ausentes,
        "itens_que_so_existem_na_versao_nova": novos,
        "sinais_de_obrigacao_e_permissao": sinais,
        "como_ler": (
            "Ausentes: confira um a um. Só aceite a ausência se o item for mesmo "
            "dispensável para o leitor (por exemplo, número de protocolo interno) "
            "e diga isso no relatório. Novos: cada um precisa ter origem no texto "
            "original; se não tiver, é informação inventada e deve sair. Sinais de "
            "obrigação e permissão: a contagem pode mudar, mas nenhuma obrigação "
            "pode virar opção nem o contrário."
        ),
    }


def comparar(original: str, novo: str) -> dict:
    glossario = carregar_glossario()
    antes = analisar(original, glossario)
    depois = analisar(novo, glossario)

    def linha(nome, a, d, menor_e_melhor=True):
        if a == d:
            sentido = "igual"
        elif (d < a) == menor_e_melhor:
            sentido = "melhorou"
        else:
            sentido = "piorou"
        return {"medida": nome, "original": a, "versao_nova": d, "resultado": sentido}

    evolucao = [
        linha("Palavras", antes["contagens"]["palavras"], depois["contagens"]["palavras"]),
        linha("Média de palavras por frase", antes["frases"]["media_de_palavras"], depois["frases"]["media_de_palavras"]),
        linha("Maior frase (palavras)", antes["frases"]["maior_frase"], depois["frases"]["maior_frase"]),
        linha(f"Frases com mais de {LIMITE_FRASE} palavras", antes["frases"]["total_de_frases_longas"], depois["frases"]["total_de_frases_longas"]),
        linha("Índice de leitura (Flesch)", antes["legibilidade"]["indice_flesch"], depois["legibilidade"]["indice_flesch"], menor_e_melhor=False),
        linha("Termos difíceis", antes["termos_dificeis"]["total"], depois["termos_dificeis"]["total"]),
        linha("Palavras formais", antes["palavras_formais"]["total"], depois["palavras_formais"]["total"]),
        linha("Voz passiva (ocorrências)", antes["voz_passiva"]["total"], depois["voz_passiva"]["total"]),
        linha("Substantivo no lugar de verbo", antes["substantivo_no_lugar_de_verbo"]["total"], depois["substantivo_no_lugar_de_verbo"]["total"]),
        linha(
            "Siglas sem nome completo",
            sum(1 for s in antes["siglas"] if s["situacao"] != "ok" and not s["muito_conhecida"]),
            sum(1 for s in depois["siglas"] if s["situacao"] != "ok" and not s["muito_conhecida"]),
        ),
    ]
    return {
        "evolucao": evolucao,
        "faixa_de_leitura": {
            "original": antes["legibilidade"]["faixa"],
            "versao_nova": depois["legibilidade"]["faixa"],
        },
        "metas_atingidas": {
            "original": antes["metas_atingidas"],
            "versao_nova": depois["metas_atingidas"],
        },
        "metas_ainda_nao_atingidas_na_versao_nova": [
            m for m in depois["metas"] if not m["atingida"]
        ],
        "preservacao": conferir_preservacao(original, novo),
        "pendencias_na_versao_nova": {
            "frases_longas": depois["frases"]["frases_longas"],
            "termos_dificeis": depois["termos_dificeis"]["termos"],
            "siglas": [s for s in depois["siglas"] if s["situacao"] != "ok"],
            "voz_passiva": depois["voz_passiva"]["exemplos"],
        },
    }


# ------------------------------------------------------------ saída em texto


def _sim_nao(valor: bool) -> str:
    return "sim" if valor else "NÃO"


def relatorio_analise(r: dict) -> str:
    linhas = ["DIAGNÓSTICO DO TEXTO", ""]
    c = r["contagens"]
    linhas.append(
        f"{c['palavras']} palavras, {c['frases']} frases, {c['paragrafos']} parágrafos, "
        f"{c['itens_de_lista']} itens de lista."
    )
    linhas.append(
        f"Índice de leitura: {r['legibilidade']['indice_flesch']} ({r['legibilidade']['faixa']})."
    )
    linhas += ["", f"Metas atingidas: {r['metas_atingidas']}"]
    for meta in r["metas"]:
        linhas.append(f"  [{_sim_nao(meta['atingida'])}] {meta['meta']}: {meta['valor']}")
    if r["frases"]["frases_longas"]:
        linhas += ["", "Frases longas:"]
        linhas += [f"  ({f['palavras']} palavras) {f['texto']}" for f in r["frases"]["frases_longas"]]
    for titulo, chave in (("Termos difíceis", "termos_dificeis"), ("Palavras formais", "palavras_formais")):
        if r[chave]["termos"]:
            linhas += ["", f"{titulo}:"]
            linhas += [
                f"  {', '.join(t['como_aparece'])} ({t['ocorrencias']}x) -> {t['sugestao']}"
                for t in r[chave]["termos"]
            ]
    pendentes = [s for s in r["siglas"] if s["situacao"] != "ok"]
    if pendentes:
        linhas += ["", "Siglas:"]
        linhas += [
            f"  {s['sigla']}: {s['situacao']}" + (" (muito conhecida)" if s["muito_conhecida"] else "")
            for s in pendentes
        ]
    for titulo, chave in (
        ("Voz passiva", "voz_passiva"),
        ("Substantivo no lugar de verbo", "substantivo_no_lugar_de_verbo"),
    ):
        if r[chave]["exemplos"]:
            linhas += ["", f"{titulo} ({r[chave]['total']}): " + "; ".join(r[chave]["exemplos"])]
    return "\n".join(linhas)


def relatorio_comparacao(r: dict) -> str:
    linhas = ["ANTES E DEPOIS", ""]
    largura = max(len(l["medida"]) for l in r["evolucao"])
    linhas.append(f"{'Medida'.ljust(largura)}  Original  Nova  Resultado")
    for l in r["evolucao"]:
        linhas.append(
            f"{l['medida'].ljust(largura)}  {str(l['original']).rjust(8)}  "
            f"{str(l['versao_nova']).rjust(4)}  {l['resultado']}"
        )
    f = r["faixa_de_leitura"]
    linhas += ["", f"Faixa de leitura: {f['original']} -> {f['versao_nova']}"]
    m = r["metas_atingidas"]
    linhas.append(f"Metas atingidas: {m['original']} -> {m['versao_nova']}")
    for meta in r["metas_ainda_nao_atingidas_na_versao_nova"]:
        linhas.append(f"  Falta: {meta['meta']} (valor: {meta['valor']})")

    p = r["preservacao"]
    linhas += ["", "CONFERÊNCIA DO CONTEÚDO", ""]
    if p["tudo_preservado"]:
        linhas.append("Todos os valores, datas, horários, números, e-mails e links do original estão na versão nova.")
    else:
        linhas.append("ATENÇÃO: itens do original que não aparecem na versão nova:")
        linhas += [
            f"  [{i['tipo']}] {i['no_original']}  |  {i['trecho']}"
            for i in p["itens_do_original_ausentes_na_versao_nova"]
        ]
    if p["itens_que_so_existem_na_versao_nova"]:
        linhas += ["", "Itens que só existem na versão nova (confira a origem de cada um):"]
        linhas += [
            f"  [{i['tipo']}] {i['na_versao_nova']}  |  {i['trecho']}"
            for i in p["itens_que_so_existem_na_versao_nova"]
        ]
    linhas += ["", "Sinais de obrigação e permissão (original -> versão nova):"]
    for nome, contagem in p["sinais_de_obrigacao_e_permissao"].items():
        linhas.append(f"  {nome}: {contagem['original']} -> {contagem['versao_nova']}")
    linhas += ["", p["como_ler"]]
    return "\n".join(linhas)


# ---------------------------------------------------------------------- CLI


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Mede a clareza de um texto em português e confere uma reescrita."
    )
    parser.add_argument(
        "--formato", choices=("texto", "json"), default="texto",
        help="texto (padrão, para ler) ou json (para processar)",
    )
    comandos = parser.add_subparsers(dest="comando", required=True)
    p_analisar = comandos.add_parser("analisar", help="mede um texto")
    p_analisar.add_argument("texto", help="arquivo .txt, .md ou .docx, ou - para a entrada padrão")
    p_comparar = comandos.add_parser("comparar", help="compara o original com a versão nova")
    p_comparar.add_argument("original")
    p_comparar.add_argument("novo")
    for sub in (p_analisar, p_comparar):
        sub.add_argument("--formato", choices=("texto", "json"), default=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    try:
        if args.comando == "analisar":
            resultado = analisar(ler_texto(args.texto))
            texto = relatorio_analise(resultado)
        else:
            if args.original == "-" and args.novo == "-":
                parser.error("só um dos dois textos pode vir da entrada padrão")
            resultado = comparar(ler_texto(args.original), ler_texto(args.novo))
            texto = relatorio_comparacao(resultado)
    except (zipfile.BadZipFile, KeyError, ElementTree.ParseError) as erro:
        print(f"Não consegui ler o arquivo: {erro}", file=sys.stderr)
        return 2

    if args.formato == "json":
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    else:
        print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
