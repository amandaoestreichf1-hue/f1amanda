"""Atualiza data/ig_insights.json pela API do Instagram (insights de cada post).

Pede cada métrica separadamente, porque a API recusa a chamada inteira quando uma métrica
não existe para aquele tipo de post (ex.: "follows" costuma não vir para Reels).
Métrica recusada ou ausente fica null, e um valor que já existia no arquivo (ex.: vindo da
sincronização pelo Chrome) é mantido.

Uso (da raiz do repositório): python3 data/ig_insights_api.py [dias]   (padrão: 30)
Atualiza os posts dos últimos N dias e os posts de 2026 que ainda não têm linha no arquivo.
"""
import json, subprocess, sys
from datetime import datetime, timedelta, timezone

B = "https://graph.facebook.com/v21.0"
METRICAS = {  # métrica da API -> campo do arquivo
    "views": "views",
    "reach": "alcance",
    "saved": "salvamentos",
    "shares": "compartilhamentos",
    "follows": "seguidores_ganhos",
}


def get(url):
    out = subprocess.run(["curl", "-sg", "-m", "40", url], capture_output=True, text=True).stdout
    try:
        return json.loads(out or "{}")
    except json.JSONDecodeError:
        return {}


def valor(d):
    try:
        item = d["data"][0]
    except (KeyError, IndexError, TypeError):
        return None
    if "total_value" in item:
        return item["total_value"].get("value")
    vals = item.get("values") or []
    return vals[0].get("value") if vals else None


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    hoje = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-3)))
    corte = (hoje - timedelta(days=dias)).strftime("%Y-%m-%d")
    posts = json.load(open("data/ig_posts.json"))
    linhas = {r["link"]: r for r in json.load(open("data/ig_insights.json"))}
    alvo = [p for p in posts if p["data"] >= corte or p["link"] not in linhas]
    recusadas = {}
    for p in alvo:
        linha = linhas.get(p["link"], {"link": p["link"]})
        for metrica, campo in METRICAS.items():
            d = get(f"{B}/{p['id']}/insights?metric={metrica}")
            if "error" in d:
                recusadas[metrica] = recusadas.get(metrica, 0) + 1
                linha.setdefault(campo, None)
                continue
            v = valor(d)
            if v is not None or campo not in linha:
                linha[campo] = v
        linha["coletado_em"] = hoje.strftime("%Y-%m-%d")
        linha["fonte"] = "API"
        linhas[p["link"]] = linha
    json.dump(list(linhas.values()), open("data/ig_insights.json", "w"), ensure_ascii=False)
    print(f"{len(alvo)} posts atualizados (desde {corte} + sem linha).")
    if recusadas:
        print("Métricas recusadas pela API (ficaram null ou mantiveram o valor anterior):", recusadas)


if __name__ == "__main__":
    main()
