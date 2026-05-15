#!/usr/bin/env python3
"""Inject network-friendly package/cache defaults into task Dockerfiles."""

from __future__ import annotations

from pathlib import Path


ROOTS = (
    Path("tasks"),
    Path("tasks_excluded"),
    Path("experiments/sanity-tasks"),
)

MARKER = "# SkillsBench network-friendly defaults"

BLOCK = f"""{MARKER}
ARG SKILLSBENCH_APT_MIRROR=https://mirrors.tuna.tsinghua.edu.cn
ARG SKILLSBENCH_APT_PROXY=
ENV PIP_FIND_LINKS=/opt/wheelhouse \\
    PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \\
    UV_FIND_LINKS=/opt/wheelhouse \\
    UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple \\
    UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \\
    NPM_CONFIG_REGISTRY=https://registry.npmmirror.com \\
    HF_HOME=/opt/hf-cache \\
    TRANSFORMERS_CACHE=/opt/hf-cache/transformers \\
    HF_DATASETS_CACHE=/opt/hf-cache/datasets \\
    NO_PROXY=localhost,127.0.0.1,api,server,client,postgres,node1,node2,node3
RUN mkdir -p /opt/wheelhouse /opt/hf-cache/transformers /opt/hf-cache/datasets /opt/skillsbench-artifacts \\
    && chmod -R 777 /opt/wheelhouse /opt/hf-cache /opt/skillsbench-artifacts
RUN if [ -n "$SKILLSBENCH_APT_PROXY" ]; then \\
      mkdir -p /etc/apt/apt.conf.d; \\
      echo "Acquire::http::Proxy \\"$SKILLSBENCH_APT_PROXY\\";" > /etc/apt/apt.conf.d/01skillsbench-proxy; \\
    fi
RUN if [ -n "$SKILLSBENCH_APT_MIRROR" ]; then \\
      command -v sed >/dev/null 2>&1 || exit 0; \\
      for f in /etc/apt/sources.list /etc/apt/sources.list.d/debian.sources /etc/apt/sources.list.d/ubuntu.sources; do \\
        [ -f "$f" ] || continue; \\
        sed -i \\
          -e "s|http://deb.debian.org/debian-security|$SKILLSBENCH_APT_MIRROR/debian-security|g" \\
          -e "s|https://deb.debian.org/debian-security|$SKILLSBENCH_APT_MIRROR/debian-security|g" \\
          -e "s|http://deb.debian.org/debian|$SKILLSBENCH_APT_MIRROR/debian|g" \\
          -e "s|https://deb.debian.org/debian|$SKILLSBENCH_APT_MIRROR/debian|g" \\
          -e "s|http://security.debian.org/debian-security|$SKILLSBENCH_APT_MIRROR/debian-security|g" \\
          -e "s|https://security.debian.org/debian-security|$SKILLSBENCH_APT_MIRROR/debian-security|g" \\
          -e "s|http://archive.ubuntu.com/ubuntu|$SKILLSBENCH_APT_MIRROR/ubuntu|g" \\
          -e "s|https://archive.ubuntu.com/ubuntu|$SKILLSBENCH_APT_MIRROR/ubuntu|g" \\
          -e "s|http://security.ubuntu.com/ubuntu|$SKILLSBENCH_APT_MIRROR/ubuntu|g" \\
          -e "s|https://security.ubuntu.com/ubuntu|$SKILLSBENCH_APT_MIRROR/ubuntu|g" \\
          "$f"; \\
      done; \\
    fi
RUN if command -v git >/dev/null 2>&1; then \\
      git config --system url."https://hf-mirror.com/".insteadOf "https://huggingface.co/"; \\
    fi
"""


def dockerfiles() -> list[Path]:
    paths: list[Path] = []
    for root in ROOTS:
        if root.exists():
            paths.extend(root.rglob("Dockerfile"))
    return sorted(paths)


def inject(path: Path) -> bool:
    text = path.read_text()
    if MARKER in text:
        return False

    lines = text.splitlines(keepends=True)
    out: list[str] = []
    changed = False
    for line in lines:
        out.append(line)
        if line.lstrip().startswith("FROM "):
            newline = "\n" if line.endswith("\n") else ""
            if not line.endswith("\n"):
                out[-1] = line + "\n"
            out.append(BLOCK + newline)
            changed = True

    if changed:
        path.write_text("".join(out))
    return changed


def main() -> int:
    changed = [path for path in dockerfiles() if inject(path)]
    for path in changed:
        print(path)
    print(f"updated {len(changed)} Dockerfile(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
