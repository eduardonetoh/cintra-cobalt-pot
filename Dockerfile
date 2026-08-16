FROM node:24-bookworm-slim AS cobalt-build
ENV PNPM_HOME="/pnpm"
ENV PATH="$PNPM_HOME:$PATH"
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates git python3 build-essential && rm -rf /var/lib/apt/lists/*
WORKDIR /src
RUN git clone https://github.com/imputnet/cobalt.git cobalt && cd cobalt && git checkout a636575b09de1fc55d9b8cd98cac88f5f2f16b42
COPY patch-cobalt.py /tmp/patch-cobalt.py
WORKDIR /src/cobalt
RUN python3 /tmp/patch-cobalt.py
RUN corepack enable
RUN --mount=type=cache,id=pnpm,target=/pnpm/store pnpm install --prod --frozen-lockfile
RUN pnpm deploy --filter=@imput/cobalt-api --prod /out/cobalt && cp -a /src/cobalt/.git /out/cobalt/.git

FROM node:24-bookworm-slim AS pot-build
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates git python3 build-essential && rm -rf /var/lib/apt/lists/*
WORKDIR /src
RUN git clone --branch 1.3.1 --depth 1 https://github.com/Brainicism/bgutil-ytdlp-pot-provider.git pot
WORKDIR /src/pot/server
RUN --mount=type=cache,id=npm,target=/root/.npm npm ci --no-audit --no-fund && npx tsc && npm prune --omit=dev --no-audit --no-fund

FROM node:24-bookworm-slim AS runtime
ENV NODE_ENV=production
ENV POT_PORT=4416
ENV YOUTUBE_SESSION_SERVER=http://127.0.0.1:4416
ENV YOUTUBE_SESSION_INNERTUBE_CLIENT=WEB_EMBEDDED
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates tini && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=cobalt-build --chown=node:node /out/cobalt /app/cobalt
COPY --from=pot-build --chown=node:node /src/pot/server /app/pot
COPY --chown=node:node supervisor.mjs /app/supervisor.mjs
USER node
EXPOSE 8080
EXPOSE 4416
ENTRYPOINT ["/usr/bin/tini","--"]
CMD ["node","/app/supervisor.mjs"]
