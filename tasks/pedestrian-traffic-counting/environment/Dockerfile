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


ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    libreoffice \
    poppler-utils \
    wget \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*


RUN mkdir -p /app/video
COPY video /app/video
WORKDIR /app/video


RUN pip3 install --break-system-packages \
    openai==2.15.0 \
    moviepy==2.1.2 \
    openpyxl==3.1.5 \
    google-genai==1.59.0 \
    pandas==2.3.3 \
    opencv-python-headless==4.12.0.88 \
    ultralytics==8.4.45

RUN mkdir -p /opt/models && \
    wget -q -O /opt/models/yolov8n.pt \
      https://github.com/ultralytics/assets/releases/download/v8.4.0/yolov8n.pt
