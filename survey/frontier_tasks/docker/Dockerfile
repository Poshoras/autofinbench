# Clean image for answering frontier tasks: Codex CLI + Python, nothing else (no repo, no answers).
# Build: docker build -t afb-codex --build-arg CODEX_VERSION=<the version `codex --version` shows in your container> .
FROM node:22-bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 curl ca-certificates \
    && ln -sf /usr/bin/python3 /usr/local/bin/python && rm -rf /var/lib/apt/lists/*
ARG CODEX_VERSION=latest
RUN npm install -g @openai/codex@${CODEX_VERSION}
WORKDIR /work
