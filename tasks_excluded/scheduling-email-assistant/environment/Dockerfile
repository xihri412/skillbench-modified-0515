FROM ubuntu:24.04
# SkillsBench network-friendly defaults
ARG SKILLSBENCH_APT_MIRROR=https://mirrors.tuna.tsinghua.edu.cn
ARG SKILLSBENCH_APT_PROXY=
ENV PIP_FIND_LINKS=/opt/wheelhouse \
    PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
    UV_FIND_LINKS=/opt/wheelhouse \
    UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple \
    UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
    NPM_CONFIG_REGISTRY=https://registry.npmmirror.com \
    HF_HOME=/opt/hf-cache \
    TRANSFORMERS_CACHE=/opt/hf-cache/transformers \
    HF_DATASETS_CACHE=/opt/hf-cache/datasets \
    NO_PROXY=localhost,127.0.0.1,api,server,client,postgres,node1,node2,node3
RUN mkdir -p /opt/wheelhouse /opt/hf-cache/transformers /opt/hf-cache/datasets /opt/skillsbench-artifacts \
    && chmod -R 777 /opt/wheelhouse /opt/hf-cache /opt/skillsbench-artifacts
RUN if [ -n "$SKILLSBENCH_APT_PROXY" ]; then \
      mkdir -p /etc/apt/apt.conf.d; \
      echo "Acquire::http::Proxy \"$SKILLSBENCH_APT_PROXY\";" > /etc/apt/apt.conf.d/01skillsbench-proxy; \
    fi
RUN if [ -n "$SKILLSBENCH_APT_MIRROR" ]; then \
      command -v sed >/dev/null 2>&1 || exit 0; \
      for f in /etc/apt/sources.list /etc/apt/sources.list.d/debian.sources /etc/apt/sources.list.d/ubuntu.sources; do \
        [ -f "$f" ] || continue; \
        sed -i \
          -e "s|http://deb.debian.org/debian-security|$SKILLSBENCH_APT_MIRROR/debian-security|g" \
          -e "s|https://deb.debian.org/debian-security|$SKILLSBENCH_APT_MIRROR/debian-security|g" \
          -e "s|http://deb.debian.org/debian|$SKILLSBENCH_APT_MIRROR/debian|g" \
          -e "s|https://deb.debian.org/debian|$SKILLSBENCH_APT_MIRROR/debian|g" \
          -e "s|http://security.debian.org/debian-security|$SKILLSBENCH_APT_MIRROR/debian-security|g" \
          -e "s|https://security.debian.org/debian-security|$SKILLSBENCH_APT_MIRROR/debian-security|g" \
          -e "s|http://archive.ubuntu.com/ubuntu|$SKILLSBENCH_APT_MIRROR/ubuntu|g" \
          -e "s|https://archive.ubuntu.com/ubuntu|$SKILLSBENCH_APT_MIRROR/ubuntu|g" \
          -e "s|http://security.ubuntu.com/ubuntu|$SKILLSBENCH_APT_MIRROR/ubuntu|g" \
          -e "s|https://security.ubuntu.com/ubuntu|$SKILLSBENCH_APT_MIRROR/ubuntu|g" \
          "$f"; \
      done; \
    fi
RUN if command -v git >/dev/null 2>&1; then \
      git config --system url."https://hf-mirror.com/".insteadOf "https://huggingface.co/"; \
    fi


# Install or copy over any environment dependencies here.
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    nodejs \
    npm \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /root
# Copy the input file to /root/
COPY test_input.json /root/test_input.json


# Install Python dependencies from meeting-schedule conda environment
RUN pip3 install --break-system-packages \
    huggingface-hub==1.3.1 \
    python-dotenv==1.2.1 \
    anyio==4.12.1 \
    certifi==2026.1.4 \
    httpx==0.28.1 \
    pyyaml==6.0.3 \
    tqdm==4.67.1 \
    typing-extensions==4.15.0


# These symlinks point to where docker-compose will mount GOOGLE_AUTH_PATH at runtime.
# Mount target is /opt/google-auth (not /root/google-auth) — bind-mounting /dev/null
# under /root breaks `docker compose cp` inside DinD with overlay remount-ro errors.


RUN mkdir -p /root/auth/gmail /root/auth/calendar && \
    ln -sf /opt/google-auth/gmail/tokens.json /root/auth/gmail/tokens.json && \
    ln -sf /opt/google-auth/gmail/credentials.json /root/auth/gmail/credentials.json && \
    ln -sf /opt/google-auth/calendar/tokens.json /root/auth/calendar/tokens.json && \
    ln -sf /opt/google-auth/calendar/credentials.json /root/auth/calendar/credentials.json


# Symlink auth for verifier-skills (tests/ is mounted at /tests/ by harbor)
RUN mkdir -p /tests/verifier-skills/gmail-skill/scripts/auth && \
    ln -sf /opt/google-auth/gmail/tokens.json /tests/verifier-skills/gmail-skill/scripts/auth/tokens.json && \
    ln -sf /opt/google-auth/gmail/credentials.json /tests/verifier-skills/gmail-skill/scripts/auth/credentials.json

# # set the huggingface_api_token and anthropic_api_key
# ENV HUGGINGFACE_API_TOKEN=<your_hf_token>
# ENV ANTHROPIC_API_KEY=<your_anthropic_key>
