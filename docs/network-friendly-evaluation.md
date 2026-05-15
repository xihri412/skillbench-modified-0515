# Network-Friendly Evaluation Defaults

SkillsBench task images include a small network-friendly preamble inspired by
the Terminal-Bench `csv-to-parquet` net-friendly task configuration.

The preamble keeps task semantics unchanged and only changes package/cache
defaults:

- Python packages use Tsinghua PyPI by default:
  `PIP_INDEX_URL` and `UV_DEFAULT_INDEX`.
- `pip` and `uv` also look in `/opt/wheelhouse`, so a runner can mount a local
  wheel cache there when the backend supports volumes.
- npm uses `https://registry.npmmirror.com`.
- Hugging Face caches live under `/opt/hf-cache`, with a git rewrite from
  `https://huggingface.co/` to `https://hf-mirror.com/`.
- Debian/Ubuntu apt sources are rewritten to
  `https://mirrors.tuna.tsinghua.edu.cn` by default.

## Build Args

Every task Dockerfile accepts these build args:

```bash
SKILLSBENCH_APT_MIRROR=https://mirrors.tuna.tsinghua.edu.cn
SKILLSBENCH_APT_PROXY=
```

Set `SKILLSBENCH_APT_MIRROR=` to leave Debian/Ubuntu apt sources unchanged.
Set `SKILLSBENCH_APT_PROXY=http://host.docker.internal:3142` to use an apt proxy.

The injected block is idempotent. To apply it after pulling upstream task
updates, run:

```bash
python3 scripts/apply_net_friendly_defaults.py
```
