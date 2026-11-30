import json,urllib.request,statistics as st,sys
from datetime import datetime,timedelta,timezone
B="https://graph.facebook.com/v21.0";IG="17841401478880778"
TAGS=["formula1","f1","f1brasil","formula1brasil","abudhabigp","antonelli","bortoleto","f1academy","indycar","f2","joaofonseca","tenis","f4brasil"]
now=datetime.now(timezone.utc);wk=now-timedelta(days=7)
import subprocess
def g(u):
    try: return json.loads(subprocess.run(["curl","-sg","-m","30",u],capture_output=True,text=True).stdout or "{}")
    except Exception as e: return {"err":str(e)}
tags=[];posts=[]
F="id,caption,media_type,like_count,comments_count,permalink,timestamp"
for t in TAGS:
    print("tag",t,flush=True)
    h=g(f"{B}/ig_hashtag_search?user_id={IG}&q={t}")
    if "data" not in h or not h["data"]: print("skip",t,h);continue
    hid=h["data"][0]["id"]
    top=g(f"{B}/{hid}/top_media?user_id={IG}&fields={F}&limit=15").get("data",[])
    if not top: top=g(f"{B}/{hid}/top_media?user_id={IG}&fields={F}&limit=8").get("data",[])
    rec=g(f"{B}/{hid}/recent_media?user_id={IG}&fields=timestamp&limit=30").get("data",[])
    ts=[datetime.fromisoformat(r["timestamp"].replace("+0000","+00:00")) for r in rec]
    ritmo=None
    if len(ts)>=2:
        span=(max(ts)-min(ts)).total_seconds()/3600
        ritmo=round(len(ts)/span,1) if span>0 else None
    sem=[p for p in top if datetime.fromisoformat(p["timestamp"].replace("+0000","+00:00"))>=wk]
    likes=[p.get("like_count") for p in top if p.get("like_count") is not None]
    tags.append({"hashtag":"#"+t,"top_semana":len(sem),"mediana_curtidas_top":int(st.median(likes)) if likes else None,
       "max_curtidas_top":max(likes) if likes else None,"posts_por_hora":ritmo,"plataforma":"Instagram"})
    for p in sem:
        posts.append({"id":p["id"],"hashtag":"#"+t,"legenda":(p.get("caption") or "")[:220],"formato":{"VIDEO":"Reels","CAROUSEL_ALBUM":"Carrossel","IMAGE":"Foto"}.get(p["media_type"],p["media_type"]),
          "curtidas":p.get("like_count"),"comentarios":p.get("comments_count"),"link":p.get("permalink"),"data":p["timestamp"][:10],"plataforma":"Instagram"})
# dedupe posts, keep first tag
seen={};
for p in posts:
    if p["id"] not in seen: seen[p["id"]]=p
json.dump(tags,open(sys.argv[1]+"/hashtags.json","w"),ensure_ascii=False,indent=0)
json.dump(list(seen.values()),open(sys.argv[1]+"/top_posts_raw.json","w"),ensure_ascii=False,indent=0)
for t in tags: print(t)
print("posts",len(seen))
