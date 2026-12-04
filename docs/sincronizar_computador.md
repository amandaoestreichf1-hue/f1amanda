# Sincronizar pelo computador (Chrome da Amanda)

Roda numa sessão do Claude Code no notebook dela, com o Claude in Chrome. Não há agenda: ela roda quando o painel mostra o aviso amarelo.
Painel: https://claude.ai/artifact/PDAQp7W4TTFAvwJiskahi8 — use as ferramentas Artifact e ArtifactData. Não crie outro painel; não mexa em files/index.html.
Navegue devagar, como uma pessoa. Só os perfis dela, mais os perfis públicos da lista de creators (passo 4). Nunca imprima senhas ou tokens.

## 1. Baixar o estado atual (fonte da verdade = painel)
- `ArtifactData get` em `datasets/ig_insights` e `datasets/tt_posts`; baixe os assets de `source.url` com `Artifact read` (path = id do `/_blob/<id>`).
- Também `datasets/ig_posts` (lista de posts do Instagram, com `link`) para saber quais posts conferir.

## 2. Instagram (insights de cada post)
- Para cada post do Instagram dos últimos 30 dias, e para qualquer post de 2026 que ainda não tenha linha em ig_insights, abra os insights no Chrome
  e anote: views, salvamentos, compartilhamentos, alcance e seguidores ganhos (se aparecerem; senão `null`).
- JUNTE no arquivo existente pelo `link` (substitua a linha do mesmo post, mantenha as outras). `coletado_em` = hoje (AAAA-MM-DD).
- Formato de cada linha: `{link, alcance, views, salvamentos, compartilhamentos, seguidores_ganhos, coletado_em}`.

## 3. TikTok (TikTok Studio)
- Para os vídeos dos últimos 30 dias: anote salvamentos (a API oficial não traz). Se a API do TikTok ainda não estiver conectada,
  anote também views, curtidas, comentários e compartilhamentos, e inclua vídeos novos com
  `{id, link, data, hora (Brasília), dia_semana, formato:"TikTok", gancho, views, curtidas, comentarios, compartilhamentos, salvamentos, pilar}`.
- JUNTE pelo `id` no tt_posts.json existente, sem apagar linhas.
- Pilares: Explica pra mim · Hora da Fofoca · Isso já aconteceu · Do paddock · É muito real · Publi.

## 4. Creators (se a última coleta tiver mais de 7 dias)
- Baixe `datasets/trends_creators`. Para cada perfil público da lista: post mais forte da última semana (título, link, views/curtidas visíveis)
  e uma estimativa de engajamento. Acrescente esses campos à linha: `{top_semana, top_link, top_views, engajamento, coletado_em}`.
- Se achar um creator de automobilismo/tênis crescendo que não está na lista (nada de pilotos ou perfis oficiais), acrescente com `origem: "descoberto na sincronização"`.

## 5. Subir
- Suba cada arquivo alterado como asset do painel (`Artifact publish`, `asset: true`) e atualize o dataset com `ArtifactData update`:
  `source.url` novo e `updated: {at: <agora>, by: "Claude, sincronização pelo Chrome"}`, com `if_version`.
- Termine dizendo quantos posts de cada rede foram atualizados e o que não deu para ler.
