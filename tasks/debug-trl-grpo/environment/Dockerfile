FROM python:3.11-slim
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


WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# PyTorch CPU (pinned)
RUN pip install --no-cache-dir torch==2.4.1 --index-url https://download.pytorch.org/whl/cpu

# TRL dependencies (pinned), without TRL itself
RUN pip install --no-cache-dir \
    transformers==4.46.3 \
    accelerate==1.2.1 \
    datasets==3.2.0 \
    rich==15.0.0

# Install TRL from bundled source
COPY data/trl.tar.gz /tmp/trl.tar.gz
RUN tar --no-same-owner --no-same-permissions --mode='a+rwX' -xzf /tmp/trl.tar.gz -C /app/ && rm /tmp/trl.tar.gz
# We skip installing dependencies of TRL to speed things up (many optional dep are not needed for the task)
RUN pip install --no-cache-dir -e /app/trl --no-deps

# Pre-download tokenizer and ask transformers to use cached tokenizer
RUN python -c "from transformers import AutoTokenizer; AutoTokenizer.from_pretrained('deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B')"
ENV HF_HUB_OFFLINE=1

# Copy reference files (training script + reward function, for agent context)
COPY data/train_grpo.py /app/train_grpo.py
COPY data/reward_fn.py /app/reward_fn.py

WORKDIR /app
