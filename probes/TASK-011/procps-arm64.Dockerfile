# Local-only tag verified to sha256:a8b9d5f730fc1c51ab1bf9722369459d81ade70b11c23cb5925a203743bcbbcd before build.
FROM git-harness-task011-provisioned:local
RUN apt-get update && apt-get install --no-install-recommends --yes procps && rm -rf /var/lib/apt/lists/*
