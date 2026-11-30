"""Atualiza data/ig_posts.json e data/ig_conta.json pela API do Instagram.

Mantém o pilar já atribuído a cada post (por id). Posts novos recebem pilar por regra;
os que ficarem "Sem pilar" devem ser classificados à mão por quem roda o script.
Uso: python3 data/update_ig.py   (rodar da raiz do repositório)
"""
import json, re, subprocess
from datetime import datetime, timedelta, timezone

B = "https://graph.facebook.com/v21.0"
IG = "17841401478880778"
DIAS = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
FMT = {"VIDEO": "Reels", "CAROUSEL_ALBUM": "Carrossel", "IMAGE": "Foto"}
RULES = [
    ("Publi", r"#publi|#publicidade|publicidade|parceria paga|@mcdonalds|#ad\b"),
    ("É muito real", r"trend|pov|meme|quermesse|dor é igual|imagens ilustrativas|gymrat|vision board|aos 20|alguém mais|só eu|asmr|áudio"),
    ("Hora da Fofoca", r"fofoca|quem serviu|dormiu|ranking|polêmic|é oficial|oficial!|fora d|na haas|racing bulls|anuncia|confirmad|briga|campeão|campeonato|pode ser campe|pode ganhar"),
    ("Isso já aconteceu", r"história|historia|em 19\d\d|há \d+ anos|lenda|recorde|tbt|senna|relembr"),
    ("Do paddock", r"dump|paddock|pit lane|interlagos|bastidor|credencial|cobertura|meu primeiro|minha primeira|na conta|dia de|prova de vida|torcendo|um dia inteiro"),
    ("Explica pra mim", r"tudo o que você precisa|quase\) tudo|precisa saber|guia|entender|explic|como funciona|o que é|por que|sabia que|race week|chegou o|onde assistir|regra|fanguide|sobreviv|resum"),
]


def get(url):
    out = subprocess.run(["curl", "-sg", "-m", "40", url], capture_output=True, text=True).stdout
    return json.loads(out or "{}")


def main():
    antigos = {r["id"]: r for r in json.load(open("data/ig_posts.json"))}
    url = f"{B}/{IG}/media?fields=id,caption,media_type,timestamp,like_count,comments_count,permalink&limit=50"
    posts = []
    while url:
        d = get(url)
        if "error" in d:
            raise SystemExit("Erro da API do Instagram: " + json.dumps(d["error"]))
        parar = False
        for p in d.get("data", []):
            if p["timestamp"] < "2026-01-01":
                parar = True
                break
            posts.append(p)
        url = None if parar else d.get("paging", {}).get("next")
    rows, novos = [], []
    for p in posts:
        dt = datetime.fromisoformat(p["timestamp"].replace("+0000", "+00:00")) - timedelta(hours=3)
        cap = (p.get("caption") or "").strip()
        pil = antigos.get(p["id"], {}).get("pilar")
        if not pil:
            pil = next((n for n, rx in RULES if re.search(rx, cap.lower())), "Sem pilar")
            novos.append(p["id"])
        first = re.split(r"\n|(?<=[.!?])\s", cap)[0][:110] if cap else "(sem legenda)"
        rows.append({"id": p["id"], "data": dt.strftime("%Y-%m-%d"), "hora": dt.hour, "dia_semana": DIAS[dt.weekday()],
                     "formato": FMT.get(p["media_type"], p["media_type"]), "pilar": pil,
                     "curtidas": p.get("like_count", 0), "comentarios": p.get("comments_count", 0),
                     "interacoes": p.get("like_count", 0) + p.get("comments_count", 0),
                     "gancho": first, "link": p.get("permalink", "")})
    json.dump(rows, open("data/ig_posts.json", "w"), ensure_ascii=False)
    conta = get(f"{B}/{IG}?fields=followers_count,media_count")
    hist = json.load(open("data/ig_conta.json"))
    hoje = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-3))).strftime("%Y-%m-%d")
    hist = [h for h in hist if h["data"] != hoje]
    hist.append({"data": hoje, "seguidores": conta.get("followers_count"), "posts_total": conta.get("media_count")})
    hist.sort(key=lambda h: h["data"], reverse=True)
    json.dump(hist, open("data/ig_conta.json", "w"))
    print(f"{len(rows)} posts de 2026; {len(novos)} novos: {novos}")
    print("Sem pilar:", [(r["id"], r["gancho"]) for r in rows if r["pilar"] == "Sem pilar"])
    print("Seguidores:", conta.get("followers_count"))


if __name__ == "__main__":
    main()
