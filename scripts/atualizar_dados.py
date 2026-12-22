"""Atualiza dados.json com commits por mês e linguagens dos projetos em destaque.

Precisa de METRICS_TOKEN com leitura dos repositórios privados. Se qualquer
consulta falhar, o script para e o arquivo atual continua como está.
"""

import json
import os
import time
from calendar import monthrange
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

USUARIO = "VitorFantinel7"
REPOSITORIOS = ["Fideliza", "Saas-Agency", "Desafio-PicPay"]
ARQUIVO = Path(__file__).resolve().parent.parent / "dados.json"
PAUSA = 7  # segundos entre buscas, para respeitar o limite da API


def consultar(caminho, **parametros):
    url = f"https://api.github.com/{caminho}?{urlencode(parametros)}"
    cabecalhos = {
        "Authorization": f"Bearer {os.environ['METRICS_TOKEN']}",
        "Accept": "application/vnd.github+json",
    }
    with urlopen(Request(url, headers=cabecalhos), timeout=30) as resposta:
        return json.load(resposta)


def ultimos_meses(hoje, quantidade=12):
    indice = hoje.year * 12 + hoje.month - 1
    return [divmod(i, 12) for i in range(indice - quantidade + 1, indice + 1)]


def contar_commits(ano, mes):
    periodo = f"{ano}-{mes:02d}-01..{ano}-{mes:02d}-{monthrange(ano, mes)[1]}"
    busca = consultar("search/commits", q=f"author:{USUARIO} author-date:{periodo}", per_page=1)
    if busca["incomplete_results"]:
        raise RuntimeError(f"Busca incompleta em {periodo}")
    return busca["total_count"]


def somar_linguagens():
    total = Counter()
    for repositorio in REPOSITORIOS:
        for nome, tamanho in consultar(f"repos/{USUARIO}/{repositorio}/languages").items():
            total["SQL" if nome == "PLpgSQL" else nome] += tamanho
    return dict(total.most_common())


def main():
    linguagens = somar_linguagens()
    commits = []
    for ano, mes in ultimos_meses(date.today()):
        mes += 1
        commits.append({"mes": f"{ano}-{mes:02d}", "total": contar_commits(ano, mes)})
        time.sleep(PAUSA)
    dados = {
        "atualizado_em": date.today().isoformat(),
        "commits_por_mes": commits,
        "linguagens": linguagens,
    }
    ARQUIVO.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
