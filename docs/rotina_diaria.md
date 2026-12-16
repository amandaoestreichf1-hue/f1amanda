# Rotina diária do Painel Amanda (tarefa na nuvem)

Roda toda manhã. Atualiza o painel https://claude.ai/artifact/PDAQp7W4TTFAvwJiskahi8 ("Painel Amanda", tipo Dashboard).
Tudo em português. Não crie um painel novo. Não mexa em `files/index.html` a não ser que algo esteja quebrado.

## 0. Preparar
- Repositório `amandaoestreichf1-hue/f1amanda`, branch `claude/gallant-faraday-os737f`:
  `git fetch origin claude/gallant-faraday-os737f && git checkout claude/gallant-faraday-os737f && git pull`
- A chave da API do Instagram já está no ambiente (segredo para graph.facebook.com). Nunca imprima a chave.
- Leia antes de escrever: `ArtifactData list` em `datasets` do painel (para ter as versões) e o arquivo de memória do projeto, se existir.

## 1. Instagram (posts e seguidores)
- ANTES de rodar, baixe do painel as versões atuais (o painel é a fonte da verdade; o repo pode estar atrasado):
  leia `datasets/ig_posts` e `datasets/ig_conta` com `ArtifactData get`, pegue o id do asset em `source.url` (`/_blob/<id>`),
  baixe com `Artifact read` (`url` do painel, `path` = id) e copie o arquivo baixado por cima de `data/ig_posts.json` e `data/ig_conta.json`.
  Isso preserva os pilares já classificados e o histórico de seguidores.
- `python3 data/update_ig.py` (da raiz do repo).
- Se ele listar posts "Sem pilar", classifique cada um lendo o gancho, num destes pilares:
  Explica pra mim · Hora da Fofoca · Isso já aconteceu · Do paddock · É muito real · Publi.
  Edite `data/ig_posts.json` com o pilar escolhido.
- Suba `data/ig_posts.json` e `data/ig_conta.json` como assets do painel (`Artifact publish`, `url` do painel, `asset: true`, um por chamada)
  e atualize `datasets/ig_posts` e `datasets/ig_conta` com `ArtifactData update`: `source.url` = novo `/_blob/...`,
  `updated: {at: <agora ISO>, by: "Claude, rotina diária (API do Instagram)"}`, com `if_version` da leitura.

## 1a. Instagram (insights de cada post)
- Baixe antes o `ig_insights.json` atual do painel (dataset `ig_insights`, mesmo jeito do passo 1) por cima de `data/ig_insights.json`.
- `python3 data/ig_insights_api.py` (da raiz do repo): views, alcance, salvamentos, compartilhamentos e seguidores ganhos dos posts dos últimos 30 dias
  e dos posts de 2026 que ainda não têm linha. Métrica que a API recusar fica null (ou mantém o valor que veio da sincronização pelo Chrome).
- Se o script disser que "follows" foi recusada para todos os posts, avise no resumo, numa linha, que os seguidores ganhos por post
  só vão aparecer pela sincronização no computador (docs/sincronizar_computador.md).
- Suba `data/ig_insights.json` como asset e atualize `datasets/ig_insights` (`updated.by`: "Claude, rotina diária (insights do Instagram)").

## 1b. TikTok (API oficial)
- Se as variáveis TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET e TIKTOK_REFRESH_TOKEN existirem no ambiente:
  baixe antes do painel o `tt_posts.json` atual (dataset `tt_posts`, mesmo jeito do passo 1) por cima de `data/tt_posts.json`,
  e o `tt_conta.json` se existir o dataset `tt_conta`. Depois rode
  `python3 data/tiktok_api.py atualizar <scratchpad>/tiktok_refresh_token_novo.txt`.
- Classifique os "Sem pilar" como no passo 1. Suba `data/tt_posts.json` e `data/tt_conta.json` como assets e atualize
  `datasets/tt_posts` e `datasets/tt_conta` (crie `tt_conta` se não existir: título "Seguidores do TikTok").
- Se aparecer "AVISO: o TikTok trocou a chave de renovação", diga no resumo, em destaque, que ela precisa copiar o arquivo novo para
  TIKTOK_REFRESH_TOKEN. Se a renovação falhar, avise que é preciso reconectar (docs/conectar_tiktok.md). Nunca imprima tokens.
- Sem as variáveis, pule este passo e diga no resumo que o TikTok ainda não está conectado.
- Aprendizado por rede: sempre que um post existir nas duas redes (mesmo tema no mesmo dia ou dia seguinte), compare a performance
  de cada um contra o típico daquela rede e cite no resumo os contrastes fortes (ex.: "Daytona: bom no Instagram, fraco no TikTok").

## 2. Hashtags e top posts do nicho
- `python3 data/trends/hashtags.py data/trends` (usa curl; se uma hashtag falhar, siga com as outras).
- Suba `data/trends/hashtags.json` e `data/trends/top_posts_raw.json` como assets e atualize `datasets/trends_hashtags` e `datasets/trends_posts` do mesmo jeito.

## 3. Tópicos em alta (pesquisa na web)
- Baixe antes o `topicos.json` atual do painel (mesmo jeito do passo 1, dataset `trends_topicos`).
- Use a ferramenta WebSearch (várias buscas no mesmo turno); não dependa de abrir sites, a rede desta sessão bloqueia muitos.
- Todo dia: tire tópicos cujo evento já passou há mais de 3 dias e que não estão mais em alta, atualize status e números, e acrescente o que surgiu nas últimas 24h. Só mantenha um tópico igual se ele ainda for o assunto do momento.
- Pesquise o que está em alta AGORA em F1, F2, F3, F4 Brasil, F1 Academy, IndyCar e tênis (foco Brasil, mas vale internacional).
- Leia o calendário do Notion pela visualização (NÃO use SQL, o plano grátis tem limite por hora):
  `notion-query-data-sources` com `{data:{mode:"view", view_url:"https://www.notion.so/1eb4d60d0e3f807c94bcde01c8b7c6ba?v=1fa4d60d0e3f8008a870000c7bc54c2f", page_size:100}}` e pagine com `start_cursor`.
- Reescreva `data/trends/topicos.json` com 6 a 10 tópicos do nicho que realmente importem AGORA (não force um número) + 1 a 3 tendências gerais do dia.
- Ciclo de vida (obrigatório):
  - Tópico que não está mais em alta SAI da lista. Não mantenha nada só porque estava ontem.
  - Os que ficam guardam o `em_alta_desde` original (data em que entraram pela 1ª vez) e recebem `fase`: Começando · Subindo · No pico · Rolando faz um tempo (3+ dias ainda forte) · Passando do ponto (vai esfriar em até 1 dia; no dia seguinte sai).
  - `prazo` (AAAA-MM-DD): último dia em que ainda vale postar sobre o tema.
  - `relevancia` (0–100): quão importante é postar sobre isso AGORA para ela — pese tamanho da conversa, encaixe com o público dela (mulheres 20+, F1 para iniciantes, Brasil), urgência e se ela tem pauta pronta no Notion. NÃO é tempo no ar. A lista é ordenada por relevância.
- Tendências gerais (`tipo: "geral"`, `categoria: "Tendência geral"`): TODA manhã, varra o que está bombando no Brasil e no mundo fora do esporte
  (lançamentos, memes, trends de áudio, cultura pop, música, séries, datas como Black Friday/Natal, notícias virais) e traga as 3 a 5 maiores do dia.
  Para cada uma, pense num jeito de levar para F1/automobilismo/tênis no tom dela e preencha `ponte` (1–2 frases) e os 4 ângulos. Se a ponte ficar forçada, ainda liste com relevância baixa e diga isso na `ponte`. Os tópicos do nicho usam `tipo: "nicho"`.
  Cada item: `id, tipo (nicho|geral), relevancia, fase, em_alta_desde, prazo, ponte (só geral), titulo, categoria (F1|F2|F3|F4|F1 Academy|IndyCar|Tênis), status (Em alta|Subindo|Morno), data_evento (AAAA-MM-DD), hashtag (de preferência uma das monitoradas), palavras (regex simples para achar posts dela sobre o tema), o_que (2 frases com fatos e números), reativo_tiktok, reativo_instagram, profundo_tiktok, profundo_instagram, pilar, notion (lista de títulos de pautas parecidas do Notion), fonte (URL https da notícia), atualizado (hoje)`.
  - `reativo_*`: o que ela pode postar JÁ, 1–2h depois do assunto estourar (reação, trend, fofoca rápida, story). Reativo vem antes de profundo.
  - `profundo_*`: o que programar para 24–48h, ainda surfando o assunto, com mais explicação.
  - TikTok e Instagram são redes com público e objetivo diferentes: escreva ângulos diferentes para cada uma (TikTok: vídeo curto, reação, explicação rápida; Instagram: Reels, story, carrossel). Nunca junte as duas numa recomendação só.
  Só fatos que a fonte confirma. Sem pilotos ou perfis oficiais como "creators".
- Suba e atualize `datasets/trends_topicos`.

## 3b. Agenda de eventos (cobertura é prioridade)
- Baixe o `eventos.json` atual do painel (dataset `eventos`, como no passo 1) para `data/eventos/eventos.json`.
- Mantenha uma agenda dos próximos ~4 meses: F1 (GPs, testes, lançamentos de carros, gala da FIA), F2/F3, F4 Brasil, Stock Car, F1 Academy, IndyCar,
  endurance (Daytona, Le Mans), tênis (Grand Slams, ATP/WTA no Brasil, exibições, jogos do João Fonseca) e eventos que ela vai presencialmente
  (veja no Notion a visualização "Corridas e eventos" e pautas com "vou/fui/presencial"). Confirme datas com WebSearch e coloque a `fonte`.
- Cada evento: `{id, nome, categoria, inicio, fim, local, tipo, presencial (true|false|null se não sabe), peso (3 = Grand Slam, abertura/final de temporada, evento em que ela vai; 2 = etapa importante; 1 = menor), aquecimento_dias (30/14/7 conforme o peso), palavras (regex), pilar, fonte, atualizado}`
  e ângulos por fase e rede: `aquecimento_tiktok/_instagram` (o mês antes, para ir aquecendo), `semana_tiktok/_instagram` (a semana do evento),
  `cobertura_tiktok/_instagram` (durante; se presencial, bastidores/POV/stories ao vivo), `repercussao_tiktok/_instagram` (até 3 dias depois).
- Para eventos recorrentes, preencha `edicao_anterior: {nome, inicio, fim}` (datas confirmadas na web) e `palavras_hist`: regex com as palavras que ELA
  usaria nas legendas dessa cobertura (nome do evento, apelidos, @ do evento, nomes dos protagonistas). O painel usa isso para mostrar "Da última vez":
  o que ela postou na edição anterior e o que rendeu, por rede. Prefira palavras específicas: nada de termos genéricos que puxem outros assuntos.
- Tire eventos que acabaram há mais de 3 dias. Corrija datas que mudaram. Acrescente os que entram na janela.
- Suba como asset e atualize `datasets/eventos`.
- No resumo, liste os eventos da semana e diga, para cada um em "Semana do evento" ou "Aquecendo", se já há pauta no Notion; se não houver, sugira o ângulo da fase para cada rede.

## 4. Ideias salvas no painel → Notion
- Leia `ArtifactData list` em `data/users/me/salvos/itens`. Para cada item com `tipo: "Ideia"` sem `no_notion: true`, crie uma página no banco
  "Calendário completo" (data source `collection://1eb4d60d-0e3f-80c3-aa3a-000be06c1ce2`):
  - `Name` = título curto e claro da pauta (pode enxugar o `titulo` salvo);
  - `Status` = "Idealizando"; `How urgent?` = "Urgente" se o `detalhe` diz "postar já", senão "Datada";
  - `Tags` = só a rede do campo `plataforma` (["TikTok"] ou ["Instagram"]); sem plataforma, as duas;
  - `Date` (obrigatório, senão a pauta some da visualização de calendário): "postar já" = hoje; "aprofundado" = daqui a 1 dia; sem indicação = o próximo dia com menos pautas na semana;
  - `Tipo de conteúdo` só se encaixar numa série existente (ex.: Hora da Fofoca);
  - conteúdo: "## Briefing" com o ângulo, o fato principal e "Salvo no Painel Amanda em <data>", e "## Fonte" com o `link`.
  Depois marque o item com `ArtifactData update` `{no_notion: true}` (com `if_version`). Nunca crie duas páginas para o mesmo item.

## 4b. Feed × Notion (conciliação)
- Pegue os posts do Instagram dos últimos 14 dias (de `data/ig_posts.json`) e as pautas do Notion (leitura por "view") que NÃO estão como Postado.
- Para cada post, procure a pauta que ele cumpre (mesmo assunto/ângulo, data perto). Se achar uma pauta ainda não marcada como Postado, registre em
  `data/conciliacao.json`: `{id, plataforma, post_data, post_link, post_gancho, notion_url, notion_titulo, notion_status, confianca (alta|média), motivo}`.
  Só "alta" quando título e legenda falam claramente da mesma coisa; na dúvida, "média". Não mude o status no Notion: só sinalize.
- Remova do arquivo o que ela já resolveu (pauta virou Postado). Suba como asset e atualize `datasets/conciliacao`.
- TikTok: quando houver dados novos do TikTok no painel (`datasets/tt_posts`), faça o mesmo para eles.

## 5. "Como performou?" no Notion
- Para posts do Instagram com 3+ dias que casarem com certeza com uma pauta "Postado" do Notion (mesma data e assunto), preencha "Como performou?" se estiver vazio:
  curtidas+comentários ÷ mediana do mesmo formato em 2026 → Viral! ≥5×, Bem ≥1,3×, Médio 0,7–1,3×, Flop <0,7×. Na dúvida, deixe em branco.

## 5b. Análises (segunda-feira e dia 1º)
- Baixe antes o `analises.json` atual do painel (dataset `analises`) para `data/analises/analises.json` e ACRESCENTE; nunca apague as anteriores.
- Toda SEGUNDA: um resumo semanal (`tipo: "semanal"`) da semana anterior (seg a dom). Curto: manchete, 4 números, até 3 leituras, o que funcionou e o que não, por rede, e 3 decisões.
- Todo DIA 1º: uma análise mensal (`tipo: "mensal"`) do mês anterior, aprofundada: recalcule os típicos por rede, compare com os 3 meses anteriores
  (views, frequência, pilares, formatos, horários, eventos, ganho de seguidores), explique as causas prováveis (dizendo o que é hipótese), diga onde investir e onde cortar,
  e escreva `hipoteses` (o que testar e como saber se deu certo) e `perguntas` para ela. Na análise seguinte, diga se a hipótese anterior se confirmou.
- Formato de cada item: `{id, tipo, periodo, gerado_em, titulo, manchete, numeros:[{rede, rotulo, valor, contexto}], leituras:[{rede, titulo, texto}],
  funcionou:{tiktok:[], instagram:[]}, nao_funcionou:{tiktok:[], instagram:[]}, decisoes:[], hipoteses:[], perguntas:[]}`.
- Sempre separado por rede (TikTok × Instagram). Números de verdade, com o período. Linguagem simples, como uma social media explicando para a cliente.
- **Orgânico × publi (obrigatório):** todo típico, mediana e comparação de desempenho usa só posts orgânicos (pilar diferente de "Publi").
  Publis entram numa linha própria, porque costumam ser impulsionadas pela marca: os milhões de views delas não dizem nada sobre o alcance orgânico
  e quase nunca viram seguidor. Nunca cite views de publi como prova de que um formato ou pilar funciona.
- **Instagram além de curtidas (obrigatório):** junte `ig_posts` com `ig_insights` pelo `link` e use, além de curtidas+comentários,
  compartilhamentos, salvamentos, views e seguidores ganhos (quando houver). Compartilhamento é o sinal principal de alcance fora da base:
  diga quais posts orgânicos foram mais compartilhados e o que eles têm em comum. Cite a data de coleta (`coletado_em`) quando o dado tiver mais de 7 dias.
- **Retenção × aquisição:** separe o que agrada quem já segue (curtidas altas, pouco compartilhamento; costuma ser carrossel e bastidor para a base)
  do que traz gente nova (compartilhamentos, views acima da base de seguidores, seguidores ganhos; costuma ser Reels). Nunca chame uma rede de
  "estável" ou "saudável" só porque as curtidas por post se mantiveram, se os seguidores não cresceram.
- **Crescimento de seguidores (obrigatório, toda semana e todo mês):**
  - Em `numeros`, sempre um item "Seguidores" por rede com o ganho líquido do período (pelo histórico diário de `ig_conta` e `tt_conta`)
    e o contexto (ganho do período anterior; ritmo por dia).
  - Em `leituras`, sempre uma leitura "Crescimento" por rede: os dias em que os seguidores mais subiram ou caíram e quais posts saíram
    nesses dias (pelos `seguidores_ganhos` por post quando houver; senão, pela variação diária), e o que ajudou ou atrapalhou. Diga quando for hipótese.
  - Se o ganho líquido do Instagram ficar abaixo de 0,1% da base no período, abra a análise por isso (manchete), com 1 a 3 decisões só para crescimento.
  - Se `seguidores_ganhos` estiver vazio para a maioria dos posts do período, diga isso em `perguntas` e peça a sincronização pelo computador.
- `data/tt_snapshots.json` guarda a curva de views dos TikToks recentes (o script de passo 1b alimenta). Com 3+ semanas de dados, compare os vídeos novos com a curva típica na mesma idade e cite no resumo os que estão muito abaixo ou acima. Suba esse arquivo como asset do dataset `tt_snapshots` (crie se não existir).
- Suba `analises.json` e atualize `datasets/analises`.

## 6. Fechar
- Confira `data/users/me/check` e `runs` do painel; se algo falhou por causa dos seus dados, corrija.
- Tente `git add data && git commit -m "Rotina diária <data>" && git push origin claude/gallant-faraday-os737f`. Se o push for recusado, NÃO é falha da rotina: o painel é a fonte da verdade. Só mencione numa linha no resumo.
- Termine com um resumo curto em português: posts novos, seguidores, tópicos da semana, ideias levadas ao Notion e qualquer falha.
