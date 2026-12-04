# Conectar a API do TikTok (feito uma vez)

Pré-requisitos (a Amanda já fez): app no TikTok for Developers em modo Sandbox, com Login Kit e os escopos
user.info.basic, user.info.stats e video.list; redirect URI `https://claude.ai/`; a conta @amanda.oestreich como usuária de teste do Sandbox;
e as variáveis TIKTOK_CLIENT_KEY e TIKTOK_CLIENT_SECRET salvas no ambiente "f1amanda". Esta sessão precisa ter começado DEPOIS disso.

1. Repo `amandaoestreichf1-hue/f1amanda`, branch `claude/gallant-faraday-os737f` (git pull).
2. `python3 data/tiktok_api.py link`: mande o link para ela. Ela abre, entra com @amanda.oestreich, autoriza e cai no claude.ai.
3. Ela cola aqui a barra de endereço inteira (tem `?code=...`; é um código de uso único que vence em minutos, não é senha).
   Rode na hora: `python3 data/tiktok_api.py conectar "<url colada>" <scratchpad>/tiktok_refresh_token.txt`.
   Nunca imprima nem leia em voz alta o conteúdo desse arquivo.
4. Diga para ela abrir o arquivo `<scratchpad>/tiktok_refresh_token.txt` (caminho absoluto completo), copiar o conteúdo e salvar como
   variável TIKTOK_REFRESH_TOKEN no ambiente "f1amanda" (configurações do ambiente → Editar → Variáveis de ambiente). Depois apague o arquivo.
5. Se der erro, mostre a mensagem do TikTok e o passo onde parou. Erros comuns: redirect URI diferente do cadastrado; conta não adicionada como usuária de teste; escopo video.list não marcado.
