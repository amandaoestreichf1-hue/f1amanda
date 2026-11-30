import json,re,sys
from datetime import datetime,timedelta
P=json.load(open("instagram_posts_2026.json"))
DIAS=["seg","ter","qua","qui","sex","sáb","dom"]
FMT={"VIDEO":"Reels","CAROUSEL_ALBUM":"Carrossel","IMAGE":"Foto"}
RULES=[
 ("Publi",r"#publi|#publicidade|publicidade|parceria paga|@mcdonalds|#ad\b"),
 ("É muito real",r"trend|pov|meme|quermesse|dor é igual|imagens ilustrativas|gymrat|vision board|aos 20|alguém mais|só eu|asmr|áudio"),
 ("Hora da Fofoca",r"fofoca|quem serviu|dormiu|ranking|polêmic|é oficial|oficial!|fora d|na haas|racing bulls|anuncia|confirmad|livinho|briga|campeão|campeonato|pode ser campe|pode ganhar"),
 ("Isso já aconteceu",r"história|historia|em 19\d\d|há \d+ anos|lenda|recorde|tbt|1994|senna|relembr"),
 ("Do paddock",r"dump|paddock|pit lane|interlagos|bastidor|credencial|cobertura|meu primeiro|minha primeira|na conta|dia de|prova de vida|cartões postais|arequipa|lima|te extraño|torcendo|um dia inteiro|a eu de"),
 ("Explica pra mim",r"tudo o que você precisa|quase\) tudo|precisa saber|guia|entender|explic|como funciona|o que é|por que|sabia que|race week|chegou o|onde assistir|regra|fanguide|sobreviv"),
]
rows=[]
for p in P:
    d=datetime.fromisoformat(p["timestamp"].replace("+0000","+00:00"))-timedelta(hours=3)
    cap=(p.get("caption") or "").strip()
    c=cap.lower()
    pil="Sem pilar"
    for name,rx in RULES:
        if re.search(rx,c): pil=name;break
    first=re.split(r"\n|(?<=[.!?])\s",cap)[0][:110] if cap else "(sem legenda)"
    rows.append({"id":p["id"],"data":d.strftime("%Y-%m-%d"),"hora":d.hour,"dia_semana":DIAS[d.weekday()],
      "formato":FMT.get(p["media_type"],p["media_type"]),"pilar":pil,"curtidas":p.get("like_count",0),
      "comentarios":p.get("comments_count",0),"interacoes":p.get("like_count",0)+p.get("comments_count",0),
      "gancho":first,"link":p.get("permalink","")})
json.dump(rows,open(sys.argv[1],"w"),ensure_ascii=False)
from collections import Counter
print(len(rows),Counter(r["pilar"] for r in rows))
for r in rows:
    if r["pilar"]=="Sem pilar": print("  ?",r["data"],r["gancho"][:70])
