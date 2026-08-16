# Cintra IT — Cobalt + POT no mesmo container Railway v1.0.3

Pacote de implantação para testar YouTube com Cobalt 11.7.1 e POT 1.3.1 no mesmo serviço.

## O que muda
- Cobalt e POT passam a compartilhar o mesmo container e saída de rede.
- POT roda em `127.0.0.1:4416`.
- O Cobalt é patchado para usar `poToken + visitor_data` em todas as qualidades quando `YOUTUBE_SESSION_SERVER` estiver definido.
- O supervisor aguarda `/ping` do POT antes de iniciar o Cobalt.
- O startup registra o IP público do container.

## Implantação
1. Crie um repositório GitHub novo e envie todos os arquivos deste pacote.
2. No Railway, crie um NOVO serviço a partir desse repositório.
3. Gere um domínio para a porta 8080.
4. Copie as variáveis do Cobalt atual e ajuste `API_URL` para o novo domínio.
5. Defina:
   - `YOUTUBE_SESSION_SERVER=http://127.0.0.1:4416`
   - `YOUTUBE_SESSION_INNERTUBE_CLIENT=WEB_EMBEDDED`
6. NÃO defina `CUSTOM_INNERTUBE_CLIENT=ANDROID`.
7. Faça deploy e confira os logs.
8. Só depois de validar YouTube, altere a URL do Cobalt no plugin WordPress.

## Logs esperados
- POT iniciado na porta 4416.
- `[cintra] POT pronto ...`
- `[cintra] IP público compartilhado do container: ...`
- Cobalt carregando `poToken & visitor_data`.

## Testes
Teste 360p, 480p, 720p, 1080p e 2160p (em vídeo realmente 4K), além de TikTok, Instagram e Facebook.

## Segurança
Não grave `TURNSTILE_SECRET`, `JWT_SECRET` ou `API_KEY_URL` real no GitHub.
Segredos mostrados em screenshots devem ser rotacionados.

## Limite
Mesmo com Cobalt e POT no mesmo container, o YouTube ainda pode bloquear o IP/ASN de datacenter. Se `error.api.youtube.login` continuar, o próximo ponto é a rede de saída, não o WordPress.

## Correção v1.0.1

Removidos os dois `RUN --mount=type=cache` do Dockerfile porque o Metal Builder
do Railway exige um `cacheKey` específico no `id` e recusava o Dockerfile antes
de iniciar o build. Os caches afetavam apenas velocidade de compilação; não
alteram o funcionamento do Cobalt ou do POT.

## Correção v1.0.2

O supervisor agora inicia cada processo no diretório correto:

- POT: `cwd=/app/pot`
- Cobalt: `cwd=/app/cobalt`

Isso corrige o erro `no package root found` do `@imput/version-info`, causado por
iniciar `/app/cobalt/src/cobalt` enquanto o processo ainda tinha `/app` como
diretório de trabalho.


## Diagnóstico v1.0.3

Esta versão mantém o POT forçado para todas as qualidades e adiciona logs
seguros para identificar a resposta real do YouTube.

Procure no Railway por:

`[cintra][youtube][getBasicInfo-error]`

ou:

`[cintra][youtube][playability]`

O diagnóstico registra somente ID do vídeo, cliente Innertube, uso da sessão,
status, reason, errorReason e subreason. Não registra poToken, cookies ou URLs
de mídia neste novo bloco de diagnóstico.

Configuração recomendada:

`YOUTUBE_SESSION_SERVER=http://127.0.0.1:4416`

`YOUTUBE_SESSION_INNERTUBE_CLIENT=WEB_EMBEDDED`
