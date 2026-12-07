"""API oficial do TikTok (Login Kit + Display API) para o Painel Amanda.

Variáveis de ambiente (salvas pela Amanda no ambiente "f1amanda"):
  TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, TIKTOK_REDIRECT_URI (opcional, padrão https://claude.ai/)
  TIKTOK_REFRESH_TOKEN (depois da conexão)

Uso (da raiz do repo):
  python3 data/tiktok_api.py link                      -> imprime o link de autorização
  python3 data/tiktok_api.py conectar "<url de volta>" <arquivo>
        -> troca o código pelo token e grava o refresh token SÓ no <arquivo> (nunca imprime)
  python3 data/tiktok_api.py atualizar [<arquivo_token_novo>]
        -> renova o acesso, baixa os vídeos de 2026 e atualiza data/tt_posts.json e data/tt_conta.json
Nada aqui imprime chaves ou tokens.
"""
import json, os, re, secrets, subprocess, sys, urllib.parse
from datetime import datetime, timedelta, timezone

API = "https://open.tiktokapis.com/v2"
SCOPES = "user.info.basic,user.info.stats,video.list"
DIAS = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
BRT = timezone(timedelta(hours=-3))


def env(nome, obrigatorio=True):
    v = os.environ.get(nome, "").strip().strip("<>\"' ").strip()
    if obrigatorio and not v:
        raise SystemExit(f"Falta a variável de ambiente {nome} no ambiente f1amanda.")
    return v


def redirect():
    return env("TIKTOK_REDIRECT_URI", False) or "https://claude.ai/"


def post_form(url, campos):
    corpo = urllib.parse.urlencode(campos)
    out = subprocess.run(["curl", "-s", "-m", "40", "-X", "POST", url,
                          "-H", "Content-Type: application/x-www-form-urlencoded",
                          "-H", "Cache-Control: no-cache", "--data-binary", "@-"],
                         input=corpo, capture_output=True, text=True).stdout
    return json.loads(out or "{}")


def api(metodo, caminho, token, corpo=None):
    cmd = ["curl", "-sg", "-m", "40", "-X", metodo, API + caminho,
           "-H", "Content-Type: application/json", "-K", "-"]
    cfg = f'header = "Authorization: Bearer {token}"\n'
    if corpo is not None:
        cmd += ["--data-binary", json.dumps(corpo)]
    out = subprocess.run(cmd, input=cfg, capture_output=True, text=True).stdout
    return json.loads(out or "{}")


def erro(resp):
    e = resp.get("error")
    if isinstance(e, dict) and e.get("code") not in (None, "ok"):
        return f'{e.get("code")}: {e.get("message")}'
    if "access_token" not in resp and isinstance(resp.get("error"), str) and resp.get("error"):
        return f'{resp.get("error")}: {resp.get("error_description")}'
    return None


def link():
    q = {"client_key": env("TIKTOK_CLIENT_KEY"), "scope": SCOPES, "response_type": "code",
         "redirect_uri": redirect(), "state": secrets.token_hex(8)}
    print("https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode(q))


def conectar(url_volta, arquivo):
    params = urllib.parse.parse_qs(urllib.parse.urlparse(url_volta).query)
    if "code" not in params:
        raise SystemExit("O link colado não tem ?code=. Autorize de novo e copie a barra de endereço inteira.")
    resp = post_form(API + "/oauth/token/", {"client_key": env("TIKTOK_CLIENT_KEY"), "client_secret": env("TIKTOK_CLIENT_SECRET"),
                                             "code": params["code"][0], "grant_type": "authorization_code", "redirect_uri": redirect()})
    if erro(resp):
        raise SystemExit("O TikTok recusou: " + erro(resp))
    with open(arquivo, "w") as f:
        f.write(resp["refresh_token"])
    os.chmod(arquivo, 0o600)
    print(f'Conectado. Escopos: {resp.get("scope")}. Acesso por {resp.get("expires_in")}s; renovação válida por {int(resp.get("refresh_expires_in", 0)) // 86400} dias.')
    teste = api("POST", "/video/list/?fields=id,view_count", resp["access_token"], {"max_count": 5})
    print("Teste de vídeos:", erro(teste) or f'{len(teste.get("data", {}).get("videos", []))} vídeos lidos')


def classificar(texto):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from update_ig import RULES
    return next((n for n, rx in RULES if re.search(rx, texto.lower())), "Sem pilar")


def atualizar(arquivo_novo=None):
    tok = post_form(API + "/oauth/token/", {"client_key": env("TIKTOK_CLIENT_KEY"), "client_secret": env("TIKTOK_CLIENT_SECRET"),
                                            "grant_type": "refresh_token", "refresh_token": env("TIKTOK_REFRESH_TOKEN")})
    if erro(tok):
        raise SystemExit("Não renovou o acesso ao TikTok: " + erro(tok) + " — talvez seja preciso conectar de novo.")
    if tok.get("refresh_token") and tok["refresh_token"] != env("TIKTOK_REFRESH_TOKEN"):
        if arquivo_novo:
            with open(arquivo_novo, "w") as f:
                f.write(tok["refresh_token"])
            os.chmod(arquivo_novo, 0o600)
        print("AVISO: o TikTok trocou a chave de renovação. Atualize TIKTOK_REFRESH_TOKEN no ambiente com o arquivo gravado.")
    at = tok["access_token"]
    campos = "id,title,video_description,create_time,share_url,duration,view_count,like_count,comment_count,share_count"
    videos, cursor = [], None
    for _ in range(20):
        corpo = {"max_count": 20} | ({"cursor": cursor} if cursor else {})
        r = api("POST", f"/video/list/?fields={campos}", at, corpo)
        if erro(r):
            raise SystemExit("Erro ao listar vídeos: " + erro(r))
        d = r.get("data", {})
        lote = d.get("videos", [])
        videos += lote
        if not d.get("has_more") or not lote or min(v["create_time"] for v in lote) < datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp():
            break
        cursor = d.get("cursor")
    antigos = {r["id"]: r for r in json.load(open("data/tt_posts.json"))}
    linhas, novos = [], []
    for v in videos:
        dt = datetime.fromtimestamp(v["create_time"], BRT)
        if dt.year < 2026:
            continue
        a = antigos.get(v["id"], {})
        texto = (v.get("video_description") or v.get("title") or "").strip()
        gancho = a.get("gancho") or (re.split(r"\n|(?<=[.!?])\s", texto)[0][:110] if texto else "(sem legenda)")
        pilar = a.get("pilar") or classificar(texto)
        if not a:
            novos.append(v["id"])
        linhas.append({"id": v["id"], "link": v.get("share_url") or a.get("link"), "data": dt.strftime("%Y-%m-%d"), "hora": dt.hour,
                       "dia_semana": DIAS[dt.weekday()], "formato": "TikTok", "gancho": gancho,
                       "views": v.get("view_count"), "curtidas": v.get("like_count"), "comentarios": v.get("comment_count"),
                       "compartilhamentos": v.get("share_count"), "salvamentos": a.get("salvamentos"), "pilar": pilar})
    # radar: guarda a curva de views dos vídeos com até 14 dias
    agora = datetime.now(timezone.utc)
    snap_path = "data/tt_snapshots.json"
    snaps = json.load(open(snap_path)) if os.path.exists(snap_path) else []
    for v in videos:
        horas = (agora.timestamp() - v["create_time"]) / 3600
        if horas <= 14 * 24 and v.get("view_count") is not None:
            snaps.append({"id": v["id"], "coletado_em": agora.strftime("%Y-%m-%dT%H:%M"), "horas": round(horas, 1), "views": v["view_count"]})
    json.dump(snaps[-5000:], open(snap_path, "w"))
    ids = {l["id"] for l in linhas}
    linhas += [a for i, a in antigos.items() if i not in ids]  # mantém o que a API não devolveu
    linhas.sort(key=lambda l: l["data"], reverse=True)
    json.dump(linhas, open("data/tt_posts.json", "w"), ensure_ascii=False)
    u = api("GET", "/user/info/?fields=follower_count,likes_count,video_count", at).get("data", {}).get("user", {})
    caminho = "data/tt_conta.json"
    hist = json.load(open(caminho)) if os.path.exists(caminho) else []
    hoje = datetime.now(BRT).strftime("%Y-%m-%d")
    hist = [h for h in hist if h["data"] != hoje] + [{"data": hoje, "seguidores": u.get("follower_count"), "curtidas_total": u.get("likes_count"), "videos_total": u.get("video_count")}]
    hist.sort(key=lambda h: h["data"], reverse=True)
    json.dump(hist, open(caminho, "w"))
    print(f"{len(linhas)} vídeos de 2026; {len(novos)} novos: {novos}")
    print("Sem pilar:", [(l["id"], l["gancho"]) for l in linhas if l["pilar"] == "Sem pilar"])
    print("Seguidores TikTok:", u.get("follower_count"))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "link":
        link()
    elif cmd == "conectar" and len(sys.argv) == 4:
        conectar(sys.argv[2], sys.argv[3])
    elif cmd == "atualizar":
        atualizar(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        raise SystemExit(__doc__)
