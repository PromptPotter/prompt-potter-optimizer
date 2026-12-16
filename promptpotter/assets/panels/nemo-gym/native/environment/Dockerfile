FROM ubuntu:24.04

# Harbor's agent tooling only: no package of the task's, so no scorer the agent could run.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends tmux asciinema \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
