FROM ghcr.io/astral-sh/uv@sha256:e5b65587bce7de595f299855d7385fe7fca39b8a74baa261ba1b7147afa78e58
RUN apt-get update && apt-get install --no-install-recommends --yes git strace && rm -rf /var/lib/apt/lists/*
