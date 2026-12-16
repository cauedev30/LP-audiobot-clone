"""Confere a página antes de publicar. Uso: python verificar.py [--publicar]"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).parent
ORIGENS = ["topo", "inicio", "plano-8h", "plano-12h", "plano-24h", "final"]
LEGAIS = ["privacidade", "termos", "suboperadores", "confidencialidade"]
META_NA_CSP = {
    "script-src": ["https://connect.facebook.net"],
    "img-src": ["https://www.facebook.com"],
    "connect-src": ["https://connect.facebook.net", "https://www.facebook.com"],
}


def verificar(html, nginx, publicar):
    erros = []

    for rota in ("/signup", "/login", "/dashboard"):
        if rota in html:
            erros.append(f"ainda cita {rota}")

    if not re.search(r'<meta name="robots" content="[^"]*noindex', html):
        erros.append("falta a meta noindex")
    for resto in ('rel="canonical"', 'property="og:url"', "application/ld+json"):
        if resto in html:
            erros.append(f"ainda tem {resto}, que é do site oficial")

    for pagina in LEGAIS:
        links = re.findall(rf'<a [^>]*href="[^"]*/{pagina}"[^>]*>', html)
        if len(links) != 2:
            erros.append(f"esperava 2 links para /{pagina}, achei {len(links)}")
        for link in links:
            if f'href="https://audiobot.geniai.app/{pagina}"' not in link or 'target="_blank"' not in link:
                erros.append(f"link legal fora do padrão: {link}")

    for arquivo in sorted(set(re.findall(r"/lp/[\w./-]+\.\w+", html))):
        if not (RAIZ / arquivo.lstrip("/")).is_file():
            erros.append(f"arquivo citado não existe: {arquivo}")

    origens = re.findall(r'<a [^>]*data-whatsapp="([^"]*)"', html)
    if sorted(origens) != sorted(ORIGENS):
        erros.append(f"botões do WhatsApp: esperava {ORIGENS}, achei {origens}")

    csp = re.search(r'Content-Security-Policy "([^"]+)"', nginx)
    if not csp:
        erros.append("nginx.conf sem CSP")
    else:
        regras = {p[0]: p[1:] for p in (d.split() for d in csp[1].split(";")) if p}
        for regra, dominios in META_NA_CSP.items():
            for dominio in dominios:
                if dominio not in regras.get(regra, []):
                    erros.append(f"CSP: {regra} não libera {dominio}")
        if "*" in csp[1]:
            erros.append("CSP com *")

    if publicar:
        if not re.search(r'whatsapp: "55\d{10,11}"', html):
            erros.append("CONFIG.whatsapp vazio ou fora do formato 55 + DDD + número")
        if not re.search(r'pixelId: "\d{10,20}"', html):
            erros.append("CONFIG.pixelId vazio ou inválido")

    return erros


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    erros = verificar(
        (RAIZ / "index.html").read_text(encoding="utf-8"),
        (RAIZ / "nginx.conf").read_text(encoding="utf-8"),
        "--publicar" in sys.argv[1:],
    )
    for erro in erros:
        print("ERRO:", erro)
    print("Reprovado." if erros else "Tudo certo.")
    sys.exit(1 if erros else 0)
