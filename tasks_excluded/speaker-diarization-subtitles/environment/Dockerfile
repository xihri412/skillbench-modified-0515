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
    software-properties-common curl git build-essential ffmpeg sox libsndfile1 \
    && add-apt-repository ppa:deadsnakes/ppa -y \
    && apt-get update && apt-get install -y \
    python3.11 python3.11-venv python3.11-dev \
    && rm -rf /var/lib/apt/lists/*


ENV VENV=/opt/venv
RUN python3.11 -m venv $VENV

ENV PATH="$VENV/bin:$PATH"


# pip < 81 setuptools so isolated build envs for sdists (notably
# openai-whisper) can still import pkg_resources, which setuptools 81
# removed (per CONTRIBUTING.md note about pin setuptools<81).
RUN pip install --no-cache-dir -U pip "setuptools<81" wheel


# Install torch from the PyTorch CPU index first so the pinned +cpu wheels
# are available, then resolve everything else against PyPI in a single
# pip invocation. Keeping the audio/ML stack in one install lets pip see
# the full dependency graph at once — splitting it into multiple RUNs
# pinned numpy/scipy at versions that conflicted with later layers.
# scipy bumped 1.11.4 → 1.13.1 per CONTRIBUTING.md (1.11 has no Py3.12
# wheels and resolves more cleanly with current speechbrain/whisper).
RUN pip install --no-cache-dir \
    --index-url https://download.pytorch.org/whl/cpu \
    --extra-index-url https://pypi.org/simple \
    torch==2.6.0+cpu \
    torchaudio==2.6.0+cpu

# Resolved with `pip install --dry-run` against python:3.11-slim — these
# pins build cleanly together. speechbrain bumped 1.1.1 → 1.1.0 (1.1.1
# was never released to PyPI; latest 1.x is 1.1.0). openai-whisper bumped
# 20240930 → 20250625 because 20240930's setup.py imports pkg_resources
# inside pip's isolated build env (which has setuptools 81+) and aborts.
RUN pip install --no-cache-dir \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    numpy==1.26.4 \
    scipy==1.13.1 \
    pandas==2.2.2 \
    soundfile==0.12.1 \
    typing_extensions==4.12.2 \
    pyannote.core==5.0.0 \
    pyannote.metrics==3.2.1 \
    speechbrain==1.1.0 \
    openai-whisper==20250625 \
    opencv-python-headless==4.10.0.84 \
    silero-vad==6.2.0 \
    huggingface_hub==0.27.1

# Pre-fetch Whisper small weights directly from the public CDN. The large-v3
# model repeatedly exceeded Daytona memory during oracle ASR; small is accurate
# enough for this short fixture and stays inside the task memory budget.
RUN mkdir -p /root/.cache/whisper && \
    curl -fsSL --retry 3 --retry-delay 5 \
      -o /root/.cache/whisper/small.pt \
      https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt

# SpeechBrain models are small (~80 MB each) and load_model uses very
# little RAM, so these are safe to preload during build.
RUN python -c "from speechbrain.inference.VAD import VAD; VAD.from_hparams(source='speechbrain/vad-crdnn-libriparty', savedir='/tmp/speechbrain_vad')" && \
    python -c "from speechbrain.inference.speaker import EncoderClassifier; EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb', savedir='/tmp/speechbrain_encoder')"

WORKDIR /app/workspace
COPY input.mp4 /root/input.mp4
