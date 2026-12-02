#!/usr/bin/env python3
"""
Ilmoitus Lehti — verificador de periódicos (versão 0.1)

Visita cada periódico de uma lista (arquivo CSV) e registra o que encontrar:
- se o site usa o OJS (Open Journal Systems) e em qual versão;
- se o protocolo OAI-PMH está ativo;
- nome oficial e ISSN;
- data de publicação do artigo mais recente e quantos artigos saíram nos últimos 12 meses;
- notícias recentes da página /announcement, marcando as que falam de chamadas.

O script NÃO decide se a revista está ativa nem qual é o modelo de submissão.
Ele traz as evidências; a decisão é humana.

Uso (no Prompt de Comando do Windows, dentro da pasta do script):
    python verificar_periodicos.py entrada.csv saida.csv

Opções:
    --meses 24        quantos meses para trás procurar artigos (padrão: 24)
    --pausa 1.5       segundos de espera entre acessos (padrão: 1.5)
    --contato EMAIL   e-mail de contato enviado na identificação do robô
    --limite N        verifica só as N primeiras revistas (útil para testar)

O arquivo de entrada precisa ter uma coluna chamada "Link de acesso".
Se tiver também a coluna "Periódico", o nome é copiado para a saída.
"""

import argparse
import csv
import re
import sys
import time
import warnings
from datetime import date, datetime, timedelta
from urllib.parse import urlsplit, urlunsplit
import xml.etree.ElementTree as ET

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    sys.exit(
        "Faltam bibliotecas. Rode no Prompt de Comando:\n"
        "    pip install requests beautifulsoup4"
    )

VERSAO = "0.1"

# Termos que indicam que uma notícia fala de chamada, prazo ou estado de submissão.
TERMOS_CHAMADA = [
    "chamada", "chamamento", "dossiê", "dossie", "call for papers", "call for submissions",
    "convocatoria", "convocatória", "número temático", "numero tematico", "edição especial",
    "edicao especial", "submissões abertas", "submissoes abertas", "submissões encerradas",
    "submissoes encerradas", "submissões suspensas", "submissoes suspensas",
    "fluxo contínuo", "fluxo continuo", "prazo", "prorrogação", "prorrogacao",
]

# Trechos de endereço que não fazem parte do endereço-base da revista.
SUFIXOS_OJS = [
    "/index", "/about", "/about/submissions", "/issue/archive", "/issue/current",
    "/announcement", "/user/register", "/login", "/search",
]

NS = {
    "oai": "http://www.openarchives.org/OAI/2.0/",
    "dc": "http://purl.org/dc/elements/1.1/",
    "oai_dc": "http://www.openarchives.org/OAI/2.0/oai_dc/",
}

RE_ISSN = re.compile(r"\b(\d{4}-\d{3}[\dXx])\b")
RE_DATA = re.compile(r"^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?")

COLUNAS_SAIDA = [
    "Periódico (entrada)",
    "Link de acesso",
    "Endereço-base usado",
    "Usa OJS?",
    "Versão do OJS",
    "OAI ativo?",
    "Nome no OAI",
    "ISSN encontrados",
    "Data do último artigo",
    "Artigos nos últimos 12 meses",
    "Notícias recentes",
    "Notícias com termo de chamada",
    "Certificado do site",
    "Data da verificação",
    "Erros",
]


class Cliente:
    """Faz os acessos com pausa, tempo-limite e identificação do robô."""

    def __init__(self, pausa, contato):
        self.pausa = pausa
        self.sessao = requests.Session()
        ident = f"IlmoitusLehti-pesquisa/{VERSAO}"
        if contato:
            ident += f" (contato: {contato})"
        self.sessao.headers["User-Agent"] = ident
        self.certificado_invalido = False

    def get(self, url, params=None):
        time.sleep(self.pausa)
        try:
            return self.sessao.get(url, params=params, timeout=25)
        except requests.exceptions.SSLError:
            # Muitos sites universitários têm certificado vencido ou incompleto.
            # Como só lemos páginas públicas, tentamos de novo sem verificar,
            # e registramos isso na saída.
            self.certificado_invalido = True
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                return self.sessao.get(url, params=params, timeout=25, verify=False)


def endereco_base(link):
    """Limpa o link informado e devolve o endereço-base da revista."""
    link = (link or "").strip()
    if not link:
        return ""
    if not re.match(r"https?://", link):
        link = "https://" + link
    partes = urlsplit(link)
    caminho = partes.path.rstrip("/")
    mudou = True
    while mudou:
        mudou = False
        for suf in SUFIXOS_OJS:
            if caminho.lower().endswith(suf):
                caminho = caminho[: -len(suf)]
                mudou = True
    return urlunsplit((partes.scheme, partes.netloc, caminho, "", ""))


def detectar_ojs(cliente, base, resultado):
    """Abre a página inicial e procura sinais do OJS."""
    try:
        r = cliente.get(base)
    except requests.RequestException as e:
        resultado["Erros"].append(f"página inicial: {type(e).__name__}")
        return None
    if r.status_code >= 400:
        resultado["Erros"].append(f"página inicial: HTTP {r.status_code}")
        return None
    sopa = BeautifulSoup(r.content, "html.parser")
    gerador = sopa.find("meta", attrs={"name": "generator"})
    conteudo = (gerador.get("content") or "") if gerador else ""
    if "open journal systems" in conteudo.lower():
        resultado["Usa OJS?"] = "Sim"
        versao = re.search(r"(\d+(?:\.\d+)+)", conteudo)
        resultado["Versão do OJS"] = versao.group(1) if versao else "não informada"
    elif "pkp" in str(sopa).lower() and "/index.php/" in str(sopa):
        resultado["Usa OJS?"] = "Provável (sem meta generator)"
    else:
        resultado["Usa OJS?"] = "Não detectado"
    # ISSN visível na página inicial (complementa o que vier do OAI).
    for issn in RE_ISSN.findall(sopa.get_text(" ")):
        resultado["_issn"].add(issn.upper())
    return sopa


def oai_identify(cliente, base, resultado):
    try:
        r = cliente.get(base + "/oai", params={"verb": "Identify"})
        if r.status_code >= 400:
            resultado["OAI ativo?"] = "Não"
            resultado["Erros"].append(f"OAI Identify: HTTP {r.status_code}")
            return False
        raiz = ET.fromstring(r.content)
    except (requests.RequestException, ET.ParseError) as e:
        resultado["OAI ativo?"] = "Não"
        resultado["Erros"].append(f"OAI Identify: {type(e).__name__}")
        return False
    nome = raiz.find(".//oai:Identify/oai:repositoryName", NS)
    if nome is None:
        resultado["OAI ativo?"] = "Não"
        erro = raiz.find(".//oai:error", NS)
        if erro is not None:
            resultado["Erros"].append(f"OAI: {erro.get('code')}")
        return False
    resultado["OAI ativo?"] = "Sim"
    resultado["Nome no OAI"] = (nome.text or "").strip()
    if resultado["Usa OJS?"] in ("", "Não detectado"):
        resultado["Usa OJS?"] = "Provável (OAI ativo)"
    return True


def ler_data(texto):
    """Converte '2025', '2025-03' ou '2025-03-14' em date (usa dia/mês 1 se faltar)."""
    m = RE_DATA.match((texto or "").strip())
    if not m:
        return None
    ano, mes, dia = int(m.group(1)), int(m.group(2) or 1), int(m.group(3) or 1)
    try:
        return date(ano, mes, dia)
    except ValueError:
        return None


def oai_artigos(cliente, base, meses, resultado, max_paginas=15):
    """
    Lista registros modificados a partir de uma data e usa a DATA DE PUBLICAÇÃO
    (dc:date) de cada um. O datestamp do OAI muda quando alguém edita metadados
    antigos; por isso não serve como data de publicação.
    """
    hoje = date.today()
    desde = hoje - timedelta(days=int(meses * 30.5))
    corte_12m = hoje - timedelta(days=365)
    params = {"verb": "ListRecords", "metadataPrefix": "oai_dc", "from": desde.isoformat()}
    mais_recente = None
    recentes = 0
    paginas = 0
    while params and paginas < max_paginas:
        paginas += 1
        try:
            r = cliente.get(base + "/oai", params=params)
            raiz = ET.fromstring(r.content)
        except (requests.RequestException, ET.ParseError) as e:
            resultado["Erros"].append(f"OAI ListRecords: {type(e).__name__}")
            break
        erro = raiz.find(".//oai:error", NS)
        if erro is not None:
            if erro.get("code") == "noRecordsMatch":
                resultado["Data do último artigo"] = f"nenhum desde {desde.strftime('%d/%m/%Y')}"
            else:
                resultado["Erros"].append(f"OAI ListRecords: {erro.get('code')}")
            break
        for reg in raiz.findall(".//oai:record", NS):
            cab = reg.find("oai:header", NS)
            if cab is not None and cab.get("status") == "deleted":
                continue
            datas = [ler_data(d.text) for d in reg.findall(".//dc:date", NS)]
            datas = [d for d in datas if d and d <= hoje]
            if datas:
                d = max(datas)
                if mais_recente is None or d > mais_recente:
                    mais_recente = d
                if d >= corte_12m:
                    recentes += 1
            for fonte in reg.findall(".//dc:source", NS):
                for issn in RE_ISSN.findall(fonte.text or ""):
                    resultado["_issn"].add(issn.upper())
        token = raiz.find(".//oai:resumptionToken", NS)
        if token is not None and (token.text or "").strip():
            params = {"verb": "ListRecords", "resumptionToken": token.text.strip()}
        else:
            params = None
    if paginas >= max_paginas and params:
        resultado["Erros"].append(f"OAI: parou após {max_paginas} páginas (contagem parcial)")
    if mais_recente:
        resultado["Data do último artigo"] = mais_recente.strftime("%d/%m/%Y")
    resultado["Artigos nos últimos 12 meses"] = str(recentes)


def noticias(cliente, base, resultado, maximo=8):
    """Lê a página /announcement do OJS e extrai título e data das notícias."""
    try:
        r = cliente.get(base + "/announcement")
    except requests.RequestException as e:
        resultado["Erros"].append(f"notícias: {type(e).__name__}")
        return
    if r.status_code >= 400:
        resultado["Erros"].append(f"notícias: HTTP {r.status_code}")
        return
    sopa = BeautifulSoup(r.content, "html.parser")
    # OJS 3 usa blocos com a classe "obj_announcement_summary"; o OJS 2 usa tabelas.
    blocos = sopa.select(".obj_announcement_summary") or sopa.select("[class*=announcement]")
    itens, com_termo = [], []
    for bloco in blocos[:maximo]:
        titulo_el = bloco.find(["h2", "h3", "h4", "a"])
        titulo = " ".join((titulo_el.get_text(" ") if titulo_el else "").split())
        data_el = bloco.select_one(".date") or bloco.find("time")
        data_txt = " ".join((data_el.get_text(" ") if data_el else "").split())
        if not titulo:
            continue
        item = f"{data_txt} — {titulo}" if data_txt else titulo
        itens.append(item)
        texto = bloco.get_text(" ").lower()
        if any(t in texto for t in TERMOS_CHAMADA):
            com_termo.append(item)
    resultado["Notícias recentes"] = " | ".join(itens) if itens else "nenhuma encontrada"
    resultado["Notícias com termo de chamada"] = " | ".join(com_termo)


def verificar(cliente, nome, link, meses):
    resultado = {c: "" for c in COLUNAS_SAIDA}
    resultado["Erros"] = []
    resultado["_issn"] = set()
    resultado["Periódico (entrada)"] = nome
    resultado["Link de acesso"] = link
    resultado["Data da verificação"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    base = endereco_base(link)
    resultado["Endereço-base usado"] = base
    if not base:
        resultado["Erros"].append("link vazio")
    else:
        cliente.certificado_invalido = False
        detectar_ojs(cliente, base, resultado)
        if oai_identify(cliente, base, resultado):
            oai_artigos(cliente, base, meses, resultado)
        noticias(cliente, base, resultado)
        resultado["Certificado do site"] = "inválido" if cliente.certificado_invalido else "ok"
    resultado["ISSN encontrados"] = ", ".join(sorted(resultado.pop("_issn")))
    resultado["Erros"] = "; ".join(resultado["Erros"])
    return resultado


def ler_entrada(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        amostra = f.read(4096)
        f.seek(0)
        try:
            dialeto = csv.Sniffer().sniff(amostra, delimiters=",;\t")
        except csv.Error:
            dialeto = csv.excel
        leitor = csv.DictReader(f, dialect=dialeto)
        if "Link de acesso" not in (leitor.fieldnames or []):
            sys.exit(
                'O arquivo de entrada precisa ter uma coluna chamada "Link de acesso".\n'
                f"Colunas encontradas: {leitor.fieldnames}"
            )
        linhas = []
        for linha in leitor:
            link = (linha.get("Link de acesso") or "").strip()
            if link:
                linhas.append(((linha.get("Periódico") or "").strip(), link))
        return linhas


def main():
    p = argparse.ArgumentParser(description="Ilmoitus Lehti — verificador de periódicos")
    p.add_argument("entrada", help="CSV com a coluna 'Link de acesso'")
    p.add_argument("saida", help="CSV a ser criado com os resultados")
    p.add_argument("--meses", type=int, default=24)
    p.add_argument("--pausa", type=float, default=1.5)
    p.add_argument("--contato", default="")
    p.add_argument("--limite", type=int, default=0)
    args = p.parse_args()

    revistas = ler_entrada(args.entrada)
    if args.limite:
        revistas = revistas[: args.limite]
    if not revistas:
        sys.exit("Nenhuma linha com link encontrada na entrada.")

    cliente = Cliente(args.pausa, args.contato)
    print(f"Verificando {len(revistas)} periódico(s). Isso leva alguns segundos por revista.\n")

    with open(args.saida, "w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUNAS_SAIDA, delimiter=";")
        escritor.writeheader()
        for i, (nome, link) in enumerate(revistas, 1):
            print(f"[{i}/{len(revistas)}] {nome or link}")
            try:
                res = verificar(cliente, nome, link, args.meses)
            except Exception as e:  # uma revista com problema não interrompe as outras
                res = {c: "" for c in COLUNAS_SAIDA}
                res.update({"Periódico (entrada)": nome, "Link de acesso": link,
                            "Erros": f"erro inesperado: {type(e).__name__}: {e}"})
            escritor.writerow(res)
            f.flush()
            resumo = f"    OJS: {res['Usa OJS?'] or '-'} | OAI: {res['OAI ativo?'] or '-'}"
            resumo += f" | último artigo: {res['Data do último artigo'] or '-'}"
            if res["Erros"]:
                resumo += f" | erros: {res['Erros']}"
            print(resumo)

    print(f"\nPronto. Resultados em: {args.saida}")


if __name__ == "__main__":
    main()
