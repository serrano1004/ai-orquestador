FROM node:22-bookworm-slim
# Los agentes no tienen internet: lo que necesiten, va aquí.
RUN apt-get update \
 && apt-get install -y --no-install-recommends git ripgrep python3 python3-pytest ca-certificates \
 && rm -rf /var/lib/apt/lists/*
RUN npm install -g @kilocode/cli@7.8.32 && npm cache clean --force
RUN mkdir -p /work /home/node && chown -R node:node /work /home/node
USER node
WORKDIR /work
