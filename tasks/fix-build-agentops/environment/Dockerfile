# repo: https://github.com/AgentOps-AI/agentops
FROM bugswarm/cached-images:AgentOps-AI-agentops-24579293289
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


USER root
# remove passed version to avoid chatting
RUN rm -rf /home/github/build/passed /usr/local/bin/run_passed.sh

# BenchFlow chowns /home/github/build for the sandbox user at runtime, but this
# BugSwarm image leaves the parent directory non-traversable for non-root users.
# ACP agents resolve the session cwd during initialization and can fail with
# EACCES on /home/github/build unless /home/github itself has execute access.
RUN chmod 755 /home/github

# Copy nvm from /etc/skel to /root if it exists (some base images install nvm to /etc/skel)
# This ensures agents that expect nvm at ~/.nvm can find it
RUN if [ -d /etc/skel/.nvm ] && [ ! -d /root/.nvm ]; then \
        cp -r /etc/skel/.nvm /root/.nvm; \
    fi

# install uv
ENV PATH="/root/.local/bin:$PATH"
RUN curl -LsSf https://astral.sh/uv/0.9.22/install.sh | sh
# RUN uv python install 3.10


WORKDIR /home/github/build
