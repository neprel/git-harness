# Local-only tag verified to sha256:3e1fb03db5c1d86acbd024a3a6f42a7521932605da3620a4fb175621d870cf9e.
FROM git-harness-task011-procps:local
WORKDIR /workspace/works
RUN env -i HOME=/tmp/python-provision-home PATH=/usr/local/bin:/usr/bin:/bin uv sync --locked --dev
