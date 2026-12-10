FROM python:3.13-slim

# A compiler: a server's locked environment can hold an sdist with no wheel for this Python
# (`reasoning_gym`'s `pycosat`).
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends git ca-certificates build-essential \
 && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir uv==0.13.4

# NeMo Gym at the pinned commit, its own environment and the server's synced from their `uv.lock`s,
# so a verification needs no network.
RUN git clone https://github.com/NVIDIA-NeMo/Gym.git /opt/gym && git -C /opt/gym checkout --detach {gym_rev}
WORKDIR /opt/gym
RUN uv sync --locked
COPY server.yaml /tests/server.yaml
RUN .venv/bin/gym env prefetch --config /tests/server.yaml

# Last, so every task of one server shares the layers above: only its row differs.
COPY . /tests
