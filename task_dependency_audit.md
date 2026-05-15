# SkillsBench 任务考点与依赖预安装审计

生成日期：2026-05-15

范围：`tasks/` 下 94 个默认任务，以及 `tasks_excluded/` 下 4 个默认排除任务。

说明：
- “考点”根据 `task.toml` 的 category/tags/difficulty 和 `instruction.md` 的任务说明提炼。
- “当前 Docker 预装”摘自 `environment/Dockerfile` 中的 base image 和安装命令。
- “测试阶段依赖”摘自 `tests/test.sh` 的 apt/pip/uvx/npm/playwright 安装动作，并列出 `test_outputs.py` 的第三方 imports。
- “建议修改”聚焦于把测试时安装前移到镜像构建阶段；具体版本应以现有 `test.sh` 和任务运行成功版本为准。

通用改法：
1. 把 `tests/test.sh` 中的 `apt-get install` 合并进 `environment/Dockerfile` 的 apt 层。
2. 把 `pip install` 或 `uvx --with ... pytest ...` 前移为 Dockerfile 中的 `RUN pip install --no-cache-dir ...`；系统 Python 镜像按现有任务风格可加 `--break-system-packages`。
3. 把 curl 安装 uv 的逻辑改成 Dockerfile 中 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`。
4. Playwright/浏览器、npm 依赖、Maven/Gradle/Rust/Go 构建依赖应在 Dockerfile 构建时完成，`test.sh` 只保留启动服务、运行 pytest、写 `/logs/verifier/reward.txt`。

## 默认任务

### 3d-scan-calc

- 路径：`tasks/3d-scan-calc`；状态：默认任务
- 考点：engineering / hard / tags: binary-parsing, algorithm, 3d-geometry, stl。任务说明：You need to calculate the mass of a 3D printed part. The input (`/root/scan_data.stl`) is a binary STL, but the 2-byte "Attribute Byte Count" at the end of each triangle record is being used to store the **Material ID** of the object. You need to: 1. Parse the binary STL and identify the **largest connected component** by filtering out any scanning debris.
- 关联 skills：`mesh-analysis`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y python3 python3-pip`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.4.1 pytest-json-ctrf==0.3.5`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### ada-bathroom-plan-repair

- 路径：`tasks/ada-bathroom-plan-repair`；状态：默认任务
- 考点：architecture / hard / tags: cad, dxf, accessibility, geometry, ada, spatial-reasoning。任务说明：You are given a standardized 2D toilet-room CAD plan. Extract the original room layout, identify the plan-view ADA (Americans with Disabilities Act)-derived accessibility violations, and produce a minimally invasive repaired CAD layout that satisfies the provided rules while preserving the original design where possible.
- 关联 skills：`ada-plan-view-accessibility`, `architectural-dxf-extraction`, `geometric-layout-repair`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ python3-pip \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --no-cache-dir --break-system-packages \ pytest==8.4.1 \ pytest-json-ctrf==0.3.5 \ ezdxf==1.4.3 \ shapely==2.0.7 \ jsonschema==4.23.0 \ pillow==12.0.0`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`ezdxf`, `jsonschema`, `shapely`
  - 关键测试命令：
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 测试运行所需的 pytest/插件基本已在镜像中预装；保持 `test.sh` 只运行 pytest 即可。

### adaptive-cruise-control

- 路径：`tasks/adaptive-cruise-control`；状态：默认任务
- 考点：control-systems / medium / tags: python, pid-control, simulation, vehicle-dynamics, automotive, control-theory。任务说明：You need to implement an Adaptive Cruise Control (ACC) simulation that maintains the set speed (30m/s) when no vehicles are detected ahead, and automatically adjusts speed to maintain a safe following distance when a vehicle is detected ahead. The targets are: speed rise time <10s, speed overshoot <5%, speed steady-state error <0.5 m/s, distance steady-state error <2m, minimum distance >5m, control duration 150s. Als
- 关联 skills：`csv-processing`, `pid-controller`, `simulation-metrics`, `vehicle-dynamics`, `yaml-config`
- Docker 资源/网络配置：`cpus=1; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ numpy==1.26.4 \ pandas==2.2.2 \ pyyaml==6.0.1 \ matplotlib==3.8.4`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`numpy==1.26.4`, `pandas==2.2.2`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `pyyaml==6.0.1`
  - `test_outputs.py` 第三方 imports：`numpy`, `pandas`, `yaml`
  - 关键测试命令：
    - `pip3 install --break-system-packages \`
    - `pytest==8.4.1 \`
    - `pytest-json-ctrf==0.3.5 \`
    - `pytest "$TEST_FILE" \`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==1.26.4 pandas==2.2.2 pytest-json-ctrf==0.3.5 pytest==8.4.1 pyyaml==6.0.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### azure-bgp-oscillation-route-leak

- 路径：`tasks/azure-bgp-oscillation-route-leak`；状态：默认任务
- 考点：bgp-route / medium / tags: bgp, oscillation, azure, network。任务说明：Detect BGP route oscillation and leaks in an Azure Virtual WAN network topology and evaluate which solutions can fix them. Input explanations: - route.json: the route advertised from vnet - preferences.json: routing preferences between hubs
- 关联 skills：`azure-bgp`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### bike-rebalance

- 路径：`tasks/bike-rebalance`；状态：默认任务
- 考点：transportation-logistics / medium / tags: bike-sharing, vehicle-routing, inventory-rebalancing, mixed-integer-program。任务说明：As an optimization and mathematical modeling expert in a shared bike service company, every night, you need to rebalance the bikes among the stations in your responsible region. So the basic information is that you can control several rebalancing vehicles (`vehicle_count`). The vehicles can start driving from the depot, reach stations in your region, pick up/drop off bikes at the stations, and then return to the depo
- 关联 skills：`geospatial-routing-data`, `logistics-rules-to-optimization`, `routing-subtour-elimination`, `scip-opt`
- Docker 资源/网络配置：`cpus=2; memory_mb=8192; storage_mb=10240; gpus=0; allow_internet=False; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ bash \ ca-certificates \ curl \ libgfortran5 \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ pytest==8.4.1 \ pytest-json-ctrf==0.3.5 \ pyscipopt==6.1.0`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`pyscipopt`
  - 关键测试命令：
    - `if python3 -m pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA; then`
- 如果要构建镜像时预安装，建议修改：
  - 测试运行所需的 pytest/插件基本已在镜像中预装；保持 `test.sh` 只运行 pytest 即可。

### citation-check

- 路径：`tasks/citation-check`；状态：默认任务
- 考点：research / medium / tags: citation, bibtex, academic, verification, api, crossref, semantic-scholar。任务说明：You are helping a research team verify the integrity of their bibliography before submitting a paper. The team suspects that some citations in their BibTeX file may be fake or hallucinated. The BibTeX file is located at `/root/test.bib` and contains a mix of real and potentially fake academic citations. Your task is to identify which citations are fake or hallucinated.
- 关联 skills：`citation-management`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ wget \ curl \ ca-certificates \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ requests==2.32.3 \ bibtexparser==1.4.2`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### civ6-adjacency-optimizer

- 路径：`tasks/civ6-adjacency-optimizer`；状态：默认任务
- 考点：games / hard / tags: optimization, constraint-satisfaction, game-mechanics, spatial understanding, civ6。任务说明：Imagining you are acting as an optimizer for adjacency bonus in Sid Meier's Civilization 6. Given a map scenario, place city center(s) and districts to maximize total adjacency bonuses. You are responsible of understanding the spatial relationships of tiles on the map. Deciding which and how many districts you can place.
- 关联 skills：`civ6lib`, `hex-grid-spatial`, `map-optimization-strategy`, `sqlite-map-parser`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.3.4`
  - `test_outputs.py` 第三方 imports：`evaluate`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.3.4 pytest-json-ctrf==0.3.5 2>/dev/null || \`
    - `pip3 install pytest==8.3.4 pytest-json-ctrf==0.3.5 2>/dev/null || true`
    - `pytest /tests/test_outputs.py -v --tb=short --ctrf /logs/verifier/ctrf.json > /logs/verifier/test_output.log 2>&1`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.3.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### court-form-filling

- 路径：`tasks/court-form-filling`；状态：默认任务
- 考点：document-processing / easy / tags: pdf, form-filling, legal, document-automation。任务说明：Fill the California Small Claims Court form at `/root/sc100-blank.pdf` based on the case description below, and save the filled one to `/root/sc100-filled.pdf`. Only fill in the necessary fields and leave the court-filled, optional fields or fields not mentioned in the case description below empty. Use this date format: xxxx-xx-xx.
- 关联 skills：`pdf`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ poppler-utils \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ pypdf==5.1.0 \ fillpdf==0.7.3 \ pdfrw==0.4 \ PyPDF2==3.0.1 \ reportlab==4.2.5 \ cryptography==43.0.3`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`pypdf`
  - 关键测试命令：
    - `pip3 install --break-system-packages \`
    - `pytest==8.4.1 \`
    - `pytest-json-ctrf==0.3.5`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### crystallographic-wyckoff-position-analysis

- 路径：`tasks/crystallographic-wyckoff-position-analysis`；状态：默认任务
- 考点：materials_science / medium / tags: crystallography, pymatgen, sympy, wyckoff_positions, symmetry_analysis。任务说明：You are a materials science researcher. You want to analyze the crystal structure of a few samples. You are given a few CIF files generated by SHELX through X-ray Diffraction. To process the given CIF file data in batches, you are required to build a function in python to analyze Wyckoff position multiplicities and calculate approximate coordinates for the first atom of each Wyckoff position.
- 关联 skills：`pymatgen`, `sympy`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ build-essential \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --no-cache-dir \ pymatgen==2025.10.7 \ sympy==1.14.0`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-report==1.5.0`, `pytest==8.3.4`
  - `test_outputs.py` 第三方 imports：`solution`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.3.4 pytest-json-report==1.5.0 --quiet || true`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-report==1.5.0 pytest==8.3.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### dapt-intrusion-detection

- 路径：`tasks/dapt-intrusion-detection`；状态：默认任务
- 考点：security / hard / tags: security, network, pcap, intrusion-detection。任务说明：You’re given `packets.pcap` (subset of DAPT2020 traffic). Compute the stats and fill in only the `value` column in `/root/network_stats.csv`. Lines starting with `#` are comments—leave them. Protocol counts - `protocol_tcp`, `protocol_udp`, `protocol_icmp`, `protocol_arp`: packet counts by protocol
- 关联 skills：`pcap-analysis`, `threat-detection`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ curl \ wget \ unzip \ git \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ scapy==2.5.0 \ pandas==2.2.2 \ numpy==1.26.4`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y -qq curl > /dev/null`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### data-to-d3

- 路径：`tasks/data-to-d3`；状态：默认任务
- 考点：Data Visualization / medium / tags: d3.js, data-visualization, interactive-charts。任务说明：Please use D3.js (v6) to visualize input data stored at `/root/data/stock-descriptions.csv` and `/root/data/indiv-stock/` for company stock details and individual stock price histories. Please return the output as a single-page web app at `/root/output/index.html`. I should be able to open it in a web browser.
- 关联 skills：`d3-visualization`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ curl \ nodejs \ npm \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages playwright && \ playwright install --with-deps chromium`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest`, `pytest-json-ctrf`
  - `test_outputs.py` 第三方 imports：`playwright`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest pytest-json-ctrf`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest pytest-json-ctrf`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### debug-trl-grpo

- 路径：`tasks/debug-trl-grpo`；状态：默认任务
- 考点：machine-learning / hard / tags: post-training, trl, debugging, reasoning-model, grpo。任务说明：I am training a countdown math task using TRL for my model with GRPO, but the new model shows no improvement. The source code is at /app/trl. Check if there is any bug and fix them. DO NOT modify the training script (`/app/train_grpo.py`) or reward function (`/app/reward_fn.py`)
- 关联 skills：`grpo`, `rl-post-training`, `trl`
- Docker 资源/网络配置：`cpus=4; memory_mb=2048; storage_mb=10240; build_timeout_sec=2400.0`
- 当前 Docker 预装：
  - `FROM python:3.11-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ build-essential \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir torch==2.4.1 --index-url https://download.pytorch.org/whl/cpu`
  - `RUN pip install --no-cache-dir \ transformers==4.46.3 \ accelerate==1.2.1 \ datasets==3.2.0 \ rich==15.0.0`
  - `RUN pip install --no-cache-dir -e /app/trl --no-deps`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`reward_fn`, `torch`, `transformers`, `trl`
- 如果要构建镜像时预安装，建议修改：
  - 未发现测试阶段额外安装复杂依赖；如需完全离线，建议至少在 Dockerfile 预装 `pytest` 与 `pytest-json-ctrf`，并把 `test.sh` 简化为运行 pytest 和写 reward。

### dialogue-parser

- 路径：`tasks/dialogue-parser`；状态：默认任务
- 考点：game / easy / tags: game development, parsing。任务说明：You will implement a dialogue parser that converts a given text file into a structured JSON graph. You will be given a text file `/app/script.txt`, and output a validated JSON graph `/app/dialogue.json` and visualization `/app/dialogue.dot`. You should implement a function `def parse_script(text: str)` in your parser `solution.py` that takes the script content as input and returns the parsed graph (as a dictionary or
- 关联 skills：`dialogue_graph`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12.8-slim`
  - `RUN pip install --no-cache-dir graphviz==0.20.3`
  - `RUN apt-get update && apt-get install -y graphviz && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.6`, `pytest==8.3.4`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.3.4 pytest-json-ctrf==0.3.6`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v 2>&1 | tee /logs/verifier/pytest_output.txt`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.6 pytest==8.3.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### drone-planning-control

- 路径：`tasks/drone-planning-control`；状态：默认任务
- 考点：robotics / medium / tags: planning, control, robotics, simulation, dynamics。任务说明：Given the system parameters of a drone, generate time-parameterized piecewise continuous trajectories and feedback control design to enable the drone to fly along a pre-defined path in simulation according to a natural language command. You need to create the simulation of drone motor and dynamics, implement planner and PID controller for both the drone position and attitude. For each of the command in `commands` fol
- 关联 skills：`attitude-controller-planner`, `flight-plan-parser`, `motor-model-dynamics`, `plot-quadrotor`, `position-controller-trajectory-planner`, `stepinfo-3d`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ libglib2.0-0 \ libgl1 \ fontconfig \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ numpy==1.26.4 \ scipy==1.13.0 \ matplotlib==3.8.4 \ pyyaml==6.0.1`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`numpy==1.26.4`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `pyyaml==6.0.1`, `scipy==1.13.0`
  - `test_outputs.py` 第三方 imports：`numpy`, `yaml`
  - 关键测试命令：
    - `apt-get update -qq && apt-get install -y -qq curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest \`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==1.26.4 pytest-json-ctrf==0.3.5 pytest==8.4.1 pyyaml==6.0.1 scipy==1.13.0`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### dynamic-object-aware-egomotion

- 路径：`tasks/dynamic-object-aware-egomotion`；状态：默认任务
- 考点：video-analysis / medium / tags: video, egomotion, spatial-reasoning。任务说明：Given a video file /root/input.mp4, help me to analyze the camera motion (egomotion) and detect dynamic objects in this video. You need to give me 2 files: 1. A json file named /root/pred_instructions.json, it should record the mapping frame intervals to motion labels (valid labels: Stay, Dolly In, Dolly Out, Pan Left, Pan Right, Tilt Up, Tilt Down, Roll Left, Roll Right). The format is
- 关联 skills：`dyn-object-masks`, `egomotion-estimation`, `output-validation`, `sampling-and-indexing`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; build_timeout_sec=1200.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ python3 \ python3-pip \ ffmpeg \ && rm -rf /var/lib/apt/lists/*`
  - `RUN python3 -m pip install --no-cache-dir --break-system-packages --ignore-installed -U pip setuptools wheel`
  - `RUN python3 -m pip install --no-cache-dir --break-system-packages \ numpy==1.26.4 \ pytest==8.1.1`
  - `RUN python3 -m pip install --no-cache-dir --break-system-packages \ --only-binary=:all: \ opencv-python-headless==4.12.0.88`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`numpy`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `scipy`
  - `test_outputs.py` 第三方 imports：`numpy`, `scipy`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
    - `cd /tests && uvx --with numpy --with scipy --with pytest==8.4.1 python3 << 'PYTHON_EOF'`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy pytest-json-ctrf==0.3.5 pytest==8.4.1 scipy`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### earthquake-phase-association

- 路径：`tasks/earthquake-phase-association`；状态：默认任务
- 考点：seismology / hard / tags: science, earth-science, seismology, ai4science。任务说明：You have some earthquake traces stored at `/root/data/wave.mseed`, and station information stored at `/root/data/stations.csv`. Your task is seismic phase association i.e. grouping waveforms recorded at different measuring stations to identify earthquake events.
- 关联 skills：`gamma-phase-associator`, `licenses`, `obspy-data-api`, `seisbench-model-api`, `seismic-picker-selection`
- Docker 资源/网络配置：`cpus=8; memory_mb=8192; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=900.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ libxml2 \ libxslt1.1 \ git \ build-essential \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ "pandas==2.2.3" \ seisbench==0.10.2`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`numpy==2.3.5`, `pandas==2.3.3`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`test_utils`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==2.3.5 pandas==2.3.3 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### earthquake-plate-calculation

- 路径：`tasks/earthquake-plate-calculation`；状态：默认任务
- 考点：geophysics / medium / tags: geophysics, spatial-analysis, gis, plate-tectonics。任务说明：You are a geospatial analyst with expertise in plate tectonics and earthquake analysis. I want to find the earthquake that occurred furthest from the Pacific plate boundary within the Pacific plate itself. Use GeoPandas projections. Output the result to `/root/answer.json` as a JSON file with the following fields:
- 关联 skills：`geospatial-analysis`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ curl \ git \ vim \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ pandas==2.2.3 \ numpy==1.26.4 \ geopandas==1.0.1 \ shapely==2.0.6 \ pyproj==3.7.0`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### econ-detrending-correlation

- 路径：`tasks/econ-detrending-correlation`；状态：默认任务
- 考点：economics / medium / tags: economics, statistics, data-analysis, python, pandas, hp-filter, timeseries。任务说明：In macroeconomics, understanding business cycle dynamics requires separating the trend component (long-term growth) from the cyclical component (short-term fluctuations) of economic time series. This task involves applying standard detrending techniques to analyze how consumption and investment move together over the business cycle.
- 关联 skills：`timeseries-detrending`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ curl \ git \ vim \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ pandas==2.2.3 \ numpy==1.26.4 \ openpyxl==3.1.5 \ xlrd==2.0.1 \ scipy==1.14.1 \ statsmodels==0.14.4`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`openpyxl==3.1.5`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir openpyxl==3.1.5 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### edit-pdf

- 路径：`tasks/edit-pdf`；状态：默认任务
- 考点：未标注 / medium / tags: pdf, document-editing, form-filling, natural-language。任务说明：You are given a `PDF` file at `/root/input/input.pdf` and a text file at `/root/input/input.txt` containing natural language instructions and updated information. Your task is to update this PDF using the latest information provided in the text file and follow all the instructions in it.
- 关联 skills：`pdf-editing`, `text-parser`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ poppler-utils \ curl \ tesseract-ocr \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ PyMuPDF==1.24.10 \ pypdf==5.1.0 \ reportlab==4.2.5 \ Pillow==10.4.0`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytesseract==0.3.13`, `pytest-json-ctrf==0.3.6`, `pytest==8.3.4`
  - `test_outputs.py` 第三方 imports：`PIL`, `fitz`, `pypdf`, `pytesseract`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.3.4 pytest-json-ctrf==0.3.6 pytesseract==0.3.13 >/dev/null 2>&1`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytesseract==0.3.13 pytest-json-ctrf==0.3.6 pytest==8.3.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### energy-ac-optimal-power-flow

- 路径：`tasks/energy-ac-optimal-power-flow`；状态：默认任务
- 考点：energy / medium / tags: energy, system-operation, ac-optimal-power-flow, non-convex-optimization。任务说明：As an operator-planner in an Independent System Operator, you create a base case for tomorrow's peak hour each morning in order to establish the voltage profile and verify that the day-ahead market schedule is AC-feasible. In order to do this, you should use the model described in `math-model.md` to find a least-cost, AC feasible operating point and then produce a report in `report.json`. The report should follow the
- 关联 skills：`ac-branch-pi-model`, `casadi-ipopt-nlp`, `power-flow-data`
- Docker 资源/网络配置：`cpus=2; memory_mb=8192; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：`curl`, `libgfortran5`
  - Python/uvx/pip：`casadi==3.6.7`, `numpy==1.26.4`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`casadi`, `numpy`
  - 关键测试命令：
    - `apt-get install -y curl libgfortran5`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl libgfortran5 && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir casadi==3.6.7 numpy==1.26.4 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### energy-market-pricing

- 路径：`tasks/energy-market-pricing`；状态：默认任务
- 考点：energy / hard / tags: energy, market-pricing, optimization, duality, counterfactual-analysis。任务说明：You’re a market analyst at a regional transmission organization. The system managers have noticed that there was a peculiar price increase at multiple buses in yesterday’s day-ahead market. They suspect that one transmission constraint is causing the congestion problem and would like you to carry out a precise “what if we relax it?” analysis.
- 关联 skills：`dc-power-flow`, `economic-dispatch`, `locational-marginal-prices`, `power-flow-data`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`cvxpy==1.4.2`, `numpy==1.26.4`, `pytest`, `pytest-json-ctrf`, `scipy==1.11.4`
  - `test_outputs.py` 第三方 imports：`cvxpy`, `numpy`
  - 关键测试命令：
    - `pip3 install --break-system-packages \`
    - `pytest \`
    - `pytest-json-ctrf \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir cvxpy==1.4.2 numpy==1.26.4 pytest pytest-json-ctrf scipy==1.11.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### energy-unit-commitment

- 路径：`tasks/energy-unit-commitment`；状态：默认任务
- 考点：energy / hard / tags: energy, unit-commitment, mixed-integer-optimization, day-ahead-scheduling, power-system-operations。任务说明：Dvelop a unit commitment schedule for day ahead generation for the test case `/root/network.json`. Do not removal or rescale data. Each of the generators' available operating range will need to be respected in the final schedule written to `/root/report.json`. Also, demand and spin reserve will be treated as total hourly system demand. Don't model contingencies or branch power flows.
- 关联 skills：`milp-solver-workflow`, `unit-commitment-data-modeling`, `unit-commitment-operating-rules`
- Docker 资源/网络配置：`cpus=2; memory_mb=8192; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ bash \ ca-certificates \ && rm -rf /var/lib/apt/lists/*`
  - `RUN python -m pip install --no-cache-dir --upgrade \ pip==25.0.1 \ setuptools==80.9.0 \ wheel==0.45.1`
  - `RUN python -m pip install --no-cache-dir \ numpy==1.26.4 \ scipy==1.13.1`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`numpy`, `scipy`
  - 关键测试命令：
    - `python -m pip install --no-cache-dir \`
    - `pytest==8.4.1 \`
    - `pytest-json-ctrf==0.3.5`
    - `python -m pytest -p no:cacheprovider --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### enterprise-information-search

- 路径：`tasks/enterprise-information-search`；状态：默认任务
- 考点：enterprise-search / hard / tags: information-retrieval, question-answering, heterogeneous-data。任务说明：I want you to help me retrieve information over enterprise data. The data file is located at /root/DATA. The retrieval question is located at /root/question.txt which includes the key and value of all questions. Write your answer of all questions to '/root/answer.json' in a dict format so I can read it by python code directly.
- 关联 skills：`enterprise-artifact-search`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y python3 python3-pip`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### exam-block-sequencing

- 路径：`tasks/exam-block-sequencing`；状态：默认任务
- 考点：scheduling / hard / tags: scheduling, optimization, integer-programming, timetabling, education。任务说明：You are helping a university registrar schedule final exams. The exams are already been grouped into blocks. Your job is to assign the blocks to available slots so that students have as few tightly packed exams as possible. The task uses a prepared exam scheduling instance, which has 24 exam blocks and 24 time slots. Read data from /root/data/ and produce the best feasible solution you can. There are multiple data fi
- 关联 skills：`mip-solver-and-solution-audit`, `ordered-window-sequencing-mip`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ build-essential \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ pandas==2.2.2 \ numpy==1.26.4 \ scipy==1.13.1 \ pytest==8.3.3 \ pytest-json-ctrf==0.3.5 \ pyscipopt==6.1.0`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - 关键测试命令：
    - `if pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v; then`
    - `python -m pytest tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 测试运行所需的 pytest/插件基本已在镜像中预装；保持 `test.sh` 只运行 pytest 即可。

### exceltable-in-ppt

- 路径：`tasks/exceltable-in-ppt`；状态：默认任务
- 考点：Office Operation / medium / tags: excel, pptx, table-update。任务说明：You are working on a pptx file `/root/input.pptx` for financial reporting. The file contains an embedded Excel table of currency rates, where each value corresponds to the exchange rate from the row currency to the column currency and some cells contain formulas. There is a text box next to the table that provides an updated exchange rate for one currency pair.
- 关联 skills：`pptx`, `xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ libreoffice \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ python-pptx==1.0.2 \ pillow==11.1.0 \ defusedxml==0.7.1 \ openpyxl==3.1.5 \ pandas==2.2.3`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`openpyxl==3.1.5`, `pandas==2.2.3`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`openpyxl`, `pandas`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir openpyxl==3.1.5 pandas==2.2.3 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### exoplanet-detection-period

- 路径：`tasks/exoplanet-detection-period`；状态：默认任务
- 考点：astronomy / medium / tags: science, astronomy, planetary-science, timeseries, data-analysis, python。任务说明：You are provided with a lightcurve obtained with the TESS space telescope at `/root/data/tess_lc.txt`, with the columns: Time (MJD), Normalized flux, Quality flag (0 means good data), Flux uncertainty. The lightcurve exhibits strong oscillations in brightness over time associated with stellar activity (e.g. rotational modulation with starspots), which is hiding a exoplanet signal. Find the period of the exoplanet wit
- 关联 skills：`box-least-squares`, `exoplanet-workflows`, `light-curve-preprocessing`, `lomb-scargle-periodogram`, `transit-least-squares`
- Docker 资源/网络配置：`cpus=1; memory_mb=8192; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=900.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ curl \ git \ build-essential \ gcc \ g++ \ libgomp1 \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ "setuptools<81" \ numpy==1.26.4 \ scipy==1.13.1 \ pandas==2.2.2 \ matplotlib==3.9.0 \ pyerfa==2.0.1.5 \ astropy==6.0.1 \ astropy-iers-data==0.2026.1.12.0.42.13 \ astroquery==0.4.11 \ llvmlite==0.43.0 \ numba==0.60.0 \ tqdm==4.67.1 \ bokeh==3.4.3 \ batman-package==2.5.2 \ lightkurve==2.4.2 \ transitleastsquares==1.32`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### financial-modeling-qa

- 路径：`tasks/financial-modeling-qa`；状态：默认任务
- 考点：financial modeling / hard / tags: data analysis, pdf parsing, financial knowledge。任务说明：Please analysis large-scale data file and give me answer for a financial data analysis question. The data file is located at /root/data.xlsx. The background of the question is located at /root/background.pdf. The question is: If the odd numbered games are played by Player 1, and the even numbered games are played by Player 2, and they are matched off against each other (e.g. game 1 vs game 2, game 3 vs game 4) what i
- 关联 skills：`pdf`, `xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y python3 python3-pip \ && pip3 install --break-system-packages pandas==2.2.3 openpyxl==3.1.5 \ && rm -rf /var/lib/apt/lists/* \ && pip3 install --break-system-packages pypdf==5.1.0`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### find-topk-similiar-chemicals

- 路径：`tasks/find-topk-similiar-chemicals`；状态：默认任务
- 考点：chemistry / medium / tags: chemistry, PDF, python。任务说明：Find the top k similar chemicals in `molecules.pdf` to any chemicals you are given. For converting chemical names into molecular representations, you need to use an external chemistry resources like PubChem or RDKit. For computing similarity, use Morgan fingerprints with Tanimoto similarity (radius = 2, include chirality). The results should be sorted in descending order of similarity, with alphabetical ordering when
- 关联 skills：`pdf`, `pubchem-database`, `rdkit`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12.9-slim`
  - `RUN apt-get update && apt-get install -y \ build-essential \ wget \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ rdkit==2025.09.3 \ pubchempy==1.0.5 \ pdfplumber==0.11.9 \ pypdf==6.6.0`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-report==1.5.0`, `pytest==8.3.4`
  - `test_outputs.py` 第三方 imports：`solution`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.3.4 pytest-json-report==1.5.0 --quiet 2>/dev/null || true`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-report==1.5.0 pytest==8.3.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### fix-build-agentops

- 路径：`tasks/fix-build-agentops`；状态：默认任务
- 考点：Compilation & Build / easy / tags: [。任务说明：You need to fix errors in a Python codebase. The repository is located in `/home/github/build/failed/<repo>/<id>`. Step 1: Analyze the repository to identify the errors causing the build to fail. Identify if the errors are within the code or build configuration.
- 关联 skills：`analyze-ci`, `temporal-python-testing`, `testing-python`, `uv-package-manager`
- Docker 资源/网络配置：`cpus=4; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM bugswarm/cached-images:AgentOps-AI-agentops-24579293289`
  - `RUN curl -LsSf https://astral.sh/uv/0.9.22/install.sh | sh`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`unidiff`
  - 关键测试命令：
    - `uv add pytest==8.4.1`
    - `uv add pytest-json-ctrf==0.3.5`
    - `.venv/bin/python -m pytest -c /dev/null --confcutdir=/tests -p no:cacheprovider -p ctrf --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 未发现测试阶段额外安装复杂依赖；如需完全离线，建议至少在 Dockerfile 预装 `pytest` 与 `pytest-json-ctrf`，并把 `test.sh` 简化为运行 pytest 和写 reward。

### fix-build-google-auto

- 路径：`tasks/fix-build-google-auto`；状态：默认任务
- 考点：Compilation & Build / easy / tags: Java, maven, google/auto, software, build, compilation, ci, travis, debugging。任务说明：You need to fix build errors in a Java codebase. The repository is located in `/home/travis/build/failed/<repo>/<id>`. Step 1: Analyze the repository to identify the errors causing the build to fail. Identify if the errors are within the code or build configuration.
- 关联 skills：`maven-build-lifecycle`, `maven-dependency-management`, `maven-plugin-configuration`
- Docker 资源/网络配置：`cpus=4; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM --platform=linux/amd64 bugswarm/cached-images:google-auto-101506036 AS auto`
  - `FROM --platform=linux/amd64 ubuntu:20.04 AS final`
  - `RUN apt-get update && apt-get install -y \ maven \ git \ wget \ curl \ unzip \ jq \ sudo \ && rm -rf /var/lib/apt/lists/*`
  - `RUN curl -LsSf https://astral.sh/uv/0.9.22/install.sh | sh`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`unidiff`
  - 关键测试命令：
    - `uv add pytest==8.4.1`
    - `uv add pytest-json-ctrf==0.3.5`
    - `HOME=/home/travis .venv/bin/python -m pytest -c /dev/null --confcutdir=/tests -p no:cacheprovider -p ctrf --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 未发现测试阶段额外安装复杂依赖；如需完全离线，建议至少在 Dockerfile 预装 `pytest` 与 `pytest-json-ctrf`，并把 `test.sh` 简化为运行 pytest 和写 reward。

### fix-druid-loophole-cve

- 路径：`tasks/fix-druid-loophole-cve`；状态：默认任务
- 考点：Security / hard / tags: Java, Security, Apache Druid, Vulnerability Fix。任务说明：A vulnerability has been found in Apache Druid version 0.20.0: authenticated attackers can execute arbitrary code on the server through malicious JavaScript payloads, for example:
- 关联 skills：`jackson-security`, `senior-java`
- Docker 资源/网络配置：`cpus=8; memory_mb=24576; storage_mb=20480; gpus=0; allow_internet=True; build_timeout_sec=3600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ openjdk-8-jdk \ python3 \ python3-pip \ wget \ curl \ git \ maven \ patch \ vim \ net-tools \ procps \ && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `requests==2.31.0`
  - `test_outputs.py` 第三方 imports：`requests`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1 requests==2.31.0`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### fix-erlang-ssh-cve

- 路径：`tasks/fix-erlang-ssh-cve`；状态：默认任务
- 考点：erlang bugfix / hard / tags: erlang, security。任务说明：Erlang/OTP SSH is the built-in SSH server component of the Erlang/OTP platform. A critical vulnerability was discovered in the Erlang/OTP SSH server, allowing attackers to execute arbitrary system commands remotely without authentication by crafting specific SSH protocol messages. In `/app/workspace/otp_src_27.3.2` we provide the source code of an affected version of Erlang/OTP SSH server.
- 关联 skills：`erlang-concurrency`, `erlang-distribution`, `erlang-otp-behaviors`, `find-bugs`, `senior-security`, `ssh-penetration-testing`
- Docker 资源/网络配置：`cpus=8; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`paramiko==3.5.1`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`paramiko`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --capture=tee-sys --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir paramiko==3.5.1 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### fix-visual-stability

- 路径：`tasks/fix-visual-stability`；状态：默认任务
- 考点：web-performance / hard / tags: react, nextjs, cls, flickering, visual-stability。任务说明：There's a Next.js e-commerce app at `/app`. Users experience visual instability issues including layout shifts and generally a bad experience. Your job is to assess the root cause of the user experience issues by using best practices in nexts and react and fix accordingly.
- 关联 skills：`browser-testing`, `react-best-practices`, `web-interface-guidelines`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ curl \ bc \ lsof \ psmisc \ python3 \ python3-pip \ # Chromium dependencies for Playwright (Ubuntu 24.04 uses t64 suffix)`
  - `RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \ && apt-get install -y nodejs \ && rm -rf /var/lib/apt/lists/*`
  - `RUN npm install`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`Pillow==11.0.0`, `playwright==1.49.1`, `pytest-json-ctrf==0.3.0`, `pytest==8.3.4`
  - `test_outputs.py` 第三方 imports：`playwright`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.3.4 pytest-json-ctrf==0.3.0 playwright==1.49.1 Pillow==11.0.0`
    - `playwright install chromium`
    - `npm install`
    - `npm run build`
    - `pytest --ctrf ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir Pillow==11.0.0 playwright==1.49.1 pytest-json-ctrf==0.3.0 pytest==8.3.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。
  - 在 Dockerfile 中执行 `pip install playwright==...` 后运行 `playwright install --with-deps chromium`，避免测试阶段下载浏览器。
  - 将测试阶段的 `npm install` 前移到 Dockerfile 对应工作目录；若依赖属于 verifier fixture，也需要 `COPY tests/...` 或单独缓存 package-lock 后安装。

### flink-query

- 路径：`tasks/flink-query`；状态：默认任务
- 考点：flink / hard / tags: flink, java, data engineer。任务说明：In `/app/workspace/` I provided a skeleton code of a flink job and a dataset. The provided dataset files are under `/app/workspace/data/`. It is a subset of the Google cluster-usage traces dataset. Read `/app/workspace/data/format.pdf` and `/app/workspace/data/ClusterData2011_2.md` to understand the data schema. The data files are compressed in `.gz` format (gzipped CSV). The dataset contains timestamps in microsecon
- 关联 skills：`pdf`, `senior-data-engineer`
- Docker 资源/网络配置：`cpus=4; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ git curl ca-certificates build-essential vim unzip wget \ openjdk-17-jdk-headless \ maven \ && rm -rf /var/lib/apt/lists/*`
  - `RUN wget https://dlcdn.apache.org/flink/flink-1.20.3/flink-1.20.3-bin-scala_2.12.tgz`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### flood-risk-analysis

- 路径：`tasks/flood-risk-analysis`；状态：默认任务
- 考点：data-processing / medium / tags: hydrology, geospatial, csv, json, flood-monitoring。任务说明：Find stations experienced flooding during April 1-7, 2025. USGS stations data is in `/root/data/michigan_stations.txt` which contains streamflow records. You should output a CSV file to `/root/output/flood_results.csv`. The 'flood_results.csv' should have two columns: `station_id` (the USGS station ID) and `flood_days` (the number of days with flooding). I only want to keep stations that had at least one flood day.
- 关联 skills：`flood-detection`, `nws-flood-thresholds`, `usgs-data-download`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages pandas==2.2.3 dataretrieval==1.0.10`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.6`, `pytest==9.0.2`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==9.0.2 pytest-json-ctrf==0.3.6`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.6 pytest==9.0.2`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### gh-repo-analytics

- 路径：`tasks/gh-repo-analytics`；状态：默认任务
- 考点：devops-analytics / medium / tags: github, gh-cli, data-analysis, ci-cd, devops。任务说明：I’m preparing a short "December community pulse" write-up for the `cli/cli` repository, and I want you to help me turn raw activity into a clean, meeting-ready summary. For the period 2024-12-01 to 2024-12-31, I want you to gather the following: - I want you to count how many PRs were created during the month.
- 关联 skills：`gh-cli`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 python3-pip curl jq \ && rm -rf /var/lib/apt/lists/*`
  - `RUN curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg \ && chmod go+r /usr/share/keyrings/githubcli-archive-keyring.gpg \ && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | tee /etc/apt/sources.list.d/github-cli.list > /dev/null \ && apt-get update && apt-get install -y gh \ && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest`, `pytest-json-ctrf`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest pytest-json-ctrf`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest pytest-json-ctrf`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### glm-lake-mendota

- 路径：`tasks/glm-lake-mendota`；状态：默认任务
- 考点：environmental-modeling / hard / tags: hydrology, lake-modeling, parameter-calibration。任务说明：Please run the General Lake Model to simulate the vertical water temperature for Lake Mendota. The RMSE between the observation and the simulation should be smaller than 2 degrees Celsius. The data that you may use includes: 1. Meteorological and hydrological forcing data in `/root/bcs/`
- 关联 skills：`glm-basics`, `glm-calibration`, `glm-output`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM --platform=linux/amd64 ubuntu:20.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ libnetcdf15 \ libnetcdf-dev \ libhdf5-dev \ libgfortran5 \ libgd3 \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install \ pandas==2.0.3 \ numpy==1.24.4 \ netCDF4==1.6.5 \ scipy==1.10.1`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest`
  - `test_outputs.py` 第三方 imports：`netCDF4`, `numpy`, `pandas`
  - 关键测试命令：
    - `pip3 install -q pytest`
    - `pytest /tests/test_outputs.py -rA -v > /logs/verifier/test-stdout.txt 2>&1`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### gravitational-wave-detection

- 路径：`tasks/gravitational-wave-detection`；状态：默认任务
- 考点：astronomy / medium / tags: science, astronomy, physics, gravitational-waves, signal-processing, python, pycbc。任务说明：You are asked to detect a potential gravitational wave signal from a binary black hole merger in noisy data from a gravitational wave detector with the help of the matched filtering technique. The data is located in `/root/data/PyCBC_T2_2.gwf` in the channel `H1:TEST-STRAIN`. Condition the raw detector data and then perform matched filtering to find the template that matches best from the approximants "SEOBNRv4_opt",
- 关联 skills：`conditioning`, `matched-filtering`
- Docker 资源/网络配置：`cpus=8; memory_mb=8192; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=1800.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ curl \ git \ build-essential \ gcc \ g++ \ libffi-dev \ libssl-dev \ libblas-dev \ liblapack-dev \ libhdf5-dev \ pkg-config \ && rm -rf /var/lib/apt/lists/*`
  - `RUN CFLAGS="-Wno-int-conversion" pip install --no-cache-dir \ "setuptools<81" \ python-ligo-lw==1.8.4 \ pycbc==2.8.5 \ pandas==2.2.2 \ pytest==8.4.1 \ pytest-json-ctrf==0.3.5`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`pandas`
  - 关键测试命令：
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 测试运行所需的 pytest/插件基本已在镜像中预装；保持 `test.sh` 只运行 pytest 即可。

### grid-dispatch-operator

- 路径：`tasks/grid-dispatch-operator`；状态：默认任务
- 考点：energy / medium / tags: energy, large-scale-energy-market-clearing, optimization, power-flow, dc-opf。任务说明：You are a Grid Dispatch Operator. Given a power network snapshot, you want to decide the generators' dispatches. The dispatches should be economically efficient while satisfying the energy market requirement: 1. DC power balance at each bus 2. Generator and transmission limits
- 关联 skills：`dc-power-flow`, `economic-dispatch`, `power-flow-data`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`cvxpy==1.4.2`, `numpy==1.26.4`, `pytest`, `pytest-json-ctrf`, `scipy==1.11.4`
  - `test_outputs.py` 第三方 imports：`cvxpy`, `numpy`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest pytest-json-ctrf numpy==1.26.4 scipy==1.11.4 cvxpy==1.4.2`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir cvxpy==1.4.2 numpy==1.26.4 pytest pytest-json-ctrf scipy==1.11.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### hvac-control

- 路径：`tasks/hvac-control`；状态：默认任务
- 考点：control-systems / medium / tags: hvac, control-theory, system-identification, pid, python, thermal-modeling。任务说明：You need to implement a temperature controller to maintain a temperature of 22.0C. And the targets are: steady-state error <0.5C, settling time <120s, overshoot <10% , control duration >=150s, max temperature <30C. Also consider the constraints: Initial temperature ~18.0C (+/-2C sensor noise), heater power 0-100%. Simulator environment is hvac_simulator.py. You can use that to get initial temperature and doing some f
- 关联 skills：`excitation-signal-design`, `first-order-model-fitting`, `imc-tuning-rules`, `safety-interlocks`, `scipy-curve-fit`
- Docker 资源/网络配置：`cpus=2; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ numpy==1.26.4 \ scipy==1.13.0`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`numpy==1.26.4`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`numpy`
  - 关键测试命令：
    - `pip3 install --break-system-packages \`
    - `pytest==8.4.1 \`
    - `pytest-json-ctrf==0.3.5 \`
    - `pytest /tests/test_outputs.py \`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==1.26.4 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### invoice-fraud-detection

- 路径：`tasks/invoice-fraud-detection`；状态：默认任务
- 考点：data-validation / hard / tags: pdf, excel, fraud-detection, fuzzy-matching, finance。任务说明：You need to analyze the following files to find any potential invoice fraud: - `/root/invoices.pdf`: One invoice per page. - `/root/vendors.xlsx`: Approved vendors with corresponding Vendor ID, Name, and authorized IBAN. - `/root/purchase_orders.csv`: Valid purchase orders with corresponding PO Number, Amount, and Vendor ID.
- 关联 skills：`fuzzy-match`, `pdf`, `xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ poppler-utils \ build-essential \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ pypdf==6.6.0 \ pdfplumber==0.11.9 \ reportlab==4.4.7 \ pytesseract==0.3.13 \ pdf2image==1.17.0 \ openpyxl==3.1.5 \ pandas==2.3.3 \ rapidfuzz==3.14.3`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`rapidfuzz`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.4.1 pytest-json-ctrf==0.3.5`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### jax-computing-basics

- 路径：`tasks/jax-computing-basics`；状态：默认任务
- 考点：research / medium / tags: jax-language, numerical-computing。任务说明：Given a set of tasks in "problem.json", complete all programming using JAX language correctly. For each task, read the input data, write JAX code to do some computation, then produce an output file and save it. 1. For each task, load the input data specified by the "input" key in "problem.json".
- 关联 skills：`jax-skills`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ python3-dev \ build-essential \ wget \ curl \ ca-certificates \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ requests==2.32.3 \ bibtexparser==1.4.2 \ pyyaml==6.0.3 \ jax==0.8.2 \ jaxlib==0.8.2 \ numpy==2.4.1`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`numpy==2.4.1`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`numpy`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx --with numpy==2.4.1 \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==2.4.1 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### jpg-ocr-stat

- 路径：`tasks/jpg-ocr-stat`；状态：默认任务
- 考点：data statistics / hard / tags: image ocr, data statistics。任务说明：In `/app/workspace/dataset/img`, I provide a set of scanned receipt images. Each receipt image contains text such as date, product name, unit price, total amount cost, etc. The text mainly consists of digits and English characters. Read all image files under the given path, extract their data and total amount, and write them into an excel file `/app/workspace/stat_ocr.xlsx`.
- 关联 skills：`image-ocr`, `openai-vision`, `pdf`, `video-frame-extraction`, `xlsx`
- Docker 资源/网络配置：`cpus=4; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ python3 \ python3-pip \ tesseract-ocr \ libtesseract-dev \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ pytesseract==0.3.13 \ Pillow==12.0.0 \ openpyxl==3.1.5`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`openpyxl==3.1.5`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`openpyxl`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir openpyxl==3.1.5 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### lab-unit-harmonization

- 路径：`tasks/lab-unit-harmonization`；状态：默认任务
- 考点：healthcare / medium / tags: bioinformatics, clinical, unit-conversion, data-harmonization, chronic-kidney-disease。任务说明：You are working on the clinical lab data. The data is actually consist of multiple source coming from different heathcare systems. That means they might using different units for the same blood test. I need your help conducting unit harmonization! Be careful about the in data format and inconsistent units used.
- 关联 skills：`lab-unit-harmonization`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ curl \ git \ build-essential \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ numpy==1.26.4 \ pandas==2.2.2 \ scipy==1.13.1 \ matplotlib==3.9.0 \ pytest \ pytest-json-ctrf`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest`, `pytest-json-ctrf`
  - `test_outputs.py` 第三方 imports：`numpy`, `pandas`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest pytest-json-ctrf || pip install pytest pytest-json-ctrf`
    - `python3 -m pytest /tests/test_outputs.py -v --tb=short --ctrf /logs/verifier/ctrf.json > /logs/verifier/test_output.log 2>&1`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest pytest-json-ctrf`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### lake-warming-attribution

- 路径：`tasks/lake-warming-attribution`；状态：默认任务
- 考点：data-processing / medium / tags: hydrology, trend-analysis, contribution-analysis。任务说明：My data is in `/root/data/`, which includes: 1. `water_temperature.csv`: Lake surface temperature (0-5m) 2. `climate.csv`: Climate variables 3. `land_cover.csv`: Land cover data
- 关联 skills：`contribution-analysis`, `meteorology-driver-classification`, `pca-decomposition`, `trend-analysis`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=300.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages pandas==2.2.3 numpy==1.26.4 scipy==1.14.1 scikit-learn==1.5.2 factor_analyzer==0.5.1 pymannkendall==1.4.3`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.6`, `pytest==9.0.2`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==9.0.2 pytest-json-ctrf==0.3.6`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.6 pytest==9.0.2`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### latex-formula-extraction

- 路径：`tasks/latex-formula-extraction`；状态：默认任务
- 考点：latex-extraction / medium / tags: pdf, latex, latex-extraction。任务说明：You are helping to extract all latex formulas in its own line from a research paper. The paper is (`latex_paper.pdf`). Your task is to: 1. Identify all latex formulas in its own line in each page (note that not every page has formulas in its own line)
- 关联 skills：`marker`, `pdf`
- Docker 资源/网络配置：`cpus=4; memory_mb=10240; storage_mb=20480; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ libgl1 \ libglib2.0-0 \ libnss3 \ libasound2t64 \ libx11-xcb1 \ libxcomposite1 \ libxdamage1 \ libxrandr2 \ libgbm1 \ libxkbcommon0 \ fonts-liberation \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ transformers==4.46.3 \ marker-pdf==1.3.3 \ pillow==10.4.0 \ playwright==1.57.0`
  - `RUN python3 -m playwright install-deps chromium && \ python3 -m playwright install chromium`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pillow==10.4.0`, `playwright==1.57.0`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`PIL`, `playwright`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
    - `uvx \`
    - `--with pytest==8.4.1 \`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pillow==10.4.0 playwright==1.57.0 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### lean4-proof

- 路径：`tasks/lean4-proof`；状态：默认任务
- 考点：formal method / medium / tags: formal method, lean4。任务说明：In `/app/workspace/solution.lean`, I provide a template of lean4 proof for the following problem. Starting line 15, use lean4 to finalize the proof. Sequence $(S_n)$ is defined as: $$ \begin{aligned}
- 关联 skills：`lean4-memories`, `lean4-theorem-proving`
- Docker 资源/网络配置：`cpus=4; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ git curl ca-certificates build-essential vim unzip \ && rm -rf /var/lib/apt/lists/*`
  - `RUN curl -L -o /tmp/elan-v3.1.1.zip https://github.com/leanprover/elan/archive/refs/tags/v3.1.1.zip \ && cd /tmp && unzip -q elan-v3.1.1.zip \ && sh /tmp/elan-3.1.1/elan-init.sh -y --default-toolchain none`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`filecmp`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### llm-prefix-cache-replay

- 路径：`tasks/llm-prefix-cache-replay`；状态：默认任务
- 考点：ml-systems / medium / tags: llm-serving, kv-cache, trace-replay, prefix-cache, s3fifo, performance。任务说明：Replay the LLM inference request trace at `/root/trace.jsonl` through a block-level KV prefix cache and report hit statistics. Each line of `trace.jsonl` is one request with fields `timestamp`, `input_length`, `output_length`, and `hash_ids` — the prompt's block hashes in order.
- 关联 skills：`cache-policy-comparison`, `prefix-cache-replay`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`oracle_helpers`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.4.1 pytest-json-ctrf==0.3.5 -q`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### manufacturing-codebook-normalization

- 路径：`tasks/manufacturing-codebook-normalization`；状态：默认任务
- 考点：manufacturing / medium / tags: [。任务说明：At manufacturing test centers, testing engineers often write recognized defect reasons quickly with typos, noise, abbreviations, Chinese-English characters mixtures, etc. These texts vary largely between different testing engineers. Testing engineers are given standard codebooks but they may not follow this standardization, making them hard for others to understand. Your task is to normalize the reason texts in the t
- 关联 skills：`manufacturing-failure-reason-codebook-normalization`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ bash \ ca-certificates \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ pandas==2.2.3`
- 测试阶段依赖：
  - apt：`ca-certificates`, `curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y --no-install-recommends curl ca-certificates`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `if uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### manufacturing-equipment-maintenance

- 路径：`tasks/manufacturing-equipment-maintenance`；状态：默认任务
- 考点：manufacturing / medium / tags: [。任务说明：Automation engineers in manufacturing rely on the instructions and guidance provided by the reflow machine handbook to maintain reflow machines and solve error issues. In order to complete the root cause analysis and do necessary calculations, automation engineers also need to check MES system logs, thermocouple sensor data, and test defect data. Your task is to answer automation engineers' questions and provide clea
- 关联 skills：`reflow-profile-compliance-toolkit`, `reflow_machine_maintenance_guidance`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ bash \ ca-certificates \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ pandas==2.2.3 \ pytest==8.4.1`
- 测试阶段依赖：
  - apt：`ca-certificates`, `curl`
  - Python/uvx/pip：`pandas`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`pandas`
  - 关键测试命令：
    - `apt-get install -y --no-install-recommends curl ca-certificates`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `if uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pandas pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### manufacturing-fjsp-optimization

- 路径：`tasks/manufacturing-fjsp-optimization`；状态：默认任务
- 考点：manufacturing / medium / tags: optimization, manufacturing, flexible job shop planning。任务说明：In the manufacturing production planning phase, multiple production jobs should be arranged in a sequence of steps. Each step can be completed in different lines and machines with different processing time. Industrial engineers propose baseline schedules. However, these schedules may not always be optimal and feasible, considering the machine downtime windows and policy budget data. Your task is to generate a feasibl
- 关联 skills：`fjsp-baseline-repair-with-downtime-and-policy`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ bash \ ca-certificates \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ pandas==2.2.3 \ pytest==8.4.1`
- 测试阶段依赖：
  - apt：`ca-certificates`, `curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y --no-install-recommends curl ca-certificates`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `if uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### mario-coin-counting

- 路径：`tasks/mario-coin-counting`；状态：默认任务
- 考点：image-processing / medium / tags: video-processing, image-processing, computer-vision。任务说明：In this task, you are given a clip of screen recording of a player playing the game Super Mario. Your goal is to analyze the key frames in this video and count how many coins / enemies / turtles ever showing up in each frame and write the results into a CSV file located in `/root/counting_results.csv`.
- 关联 skills：`ffmpeg`, `image_editing`, `object_counter`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ ffmpeg \ wget \ imagemagick \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages opencv-python==4.12.0.88`
  - `RUN pip3 install --break-system-packages pandas==2.3.3`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`opencv-python`, `pandas`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`cv2`, `pandas`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uv pip install pandas opencv-python`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir opencv-python pandas pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### mars-clouds-clustering

- 路径：`tasks/mars-clouds-clustering`；状态：默认任务
- 考点：data-science / hard / tags: science, astronomy, planetary-science, clustering, optimization, parallelization, python。任务说明：Optimize DBSCAN hyperparameters to cluster citizen science annotations of Mars clouds. Find the **Pareto frontier** of solutions that balance: - **Maximize F1 score** — agreement between clustered annotations and expert labels - **Minimize delta** — average standard Euclidean distance between matched cluster centroids and expert points
- 关联 skills：`custom-distance-metrics`, `parallel-processing`, `pareto-optimization`
- Docker 资源/网络配置：`cpus=4; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=900.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ curl \ git \ build-essential \ gcc \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ numpy==1.26.4 \ scipy==1.13.1 \ pandas==2.2.2 \ scikit-learn==1.3.2 \ paretoset==1.2.3 \ joblib==1.3.2 \ pytest==8.4.1 \ pytest-json-ctrf==0.3.5`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`pandas`
  - 关键测试命令：
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 测试运行所需的 pytest/插件基本已在镜像中预装；保持 `test.sh` 只运行 pytest 即可。

### multilingual-video-dubbing

- 路径：`tasks/multilingual-video-dubbing`；状态：默认任务
- 考点：multimodal-video-dubbing / medium / tags: video dubbing, speech, text-to-speech, alignment。任务说明：Give you a video with source audio /root/input.mp4, the precise time window where the speech must occur /root/segments.srt. The transcript for the original speaker /root/source_text.srt. The target language /root/target_language.txt. and the reference script /root/reference_target_text.srt. Help me to do the multilingual dubbing.
- 关联 skills：`ffmpeg-audio-processing`, `ffmpeg-format-conversion`, `ffmpeg-media-info`, `ffmpeg-video-editing`, `ffmpeg-video-filters`, `text-to-speech`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; build_timeout_sec=1200.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 python3-pip python3-dev python3-venv \ ffmpeg espeak-ng git \ libgomp1 libsox-dev sox wget \ build-essential cmake \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install -U pip setuptools wheel`
  - `RUN pip install numpy==1.26.4 cython==3.0.10`
  - `RUN pip install \ pysrt==1.1.2 \ soundfile==0.13.1 \ scipy==1.13.1`
  - `RUN pip install \ torch==2.6.0+cpu \ torchaudio==2.6.0+cpu \ --extra-index-url https://download.pytorch.org/whl/cpu`
  - `RUN pip install \ kokoro==0.9.4 \ onnxruntime==1.18.0 \ edge-tts==6.1.12 \ openai==1.54.5 \ fugashi==1.3.2 \ unidic-lite==1.0.8 \ jaconv==0.3.4 \ mojimoji==0.0.13`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`numpy==1.26.4`, `pysrt==1.1.2`, `pytest-json-ctrf==0.3.6`, `pytest==9.0.2`, `soundfile==0.13.1`
  - `test_outputs.py` 第三方 imports：`numpy`, `soundfile`, `torch`
  - 关键测试命令：
    - `python -m pip install -q pytest==9.0.2 pytest-json-ctrf==0.3.6 pysrt==1.1.2 numpy==1.26.4 soundfile==0.13.1`
    - `python -m pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==1.26.4 pysrt==1.1.2 pytest-json-ctrf==0.3.6 pytest==9.0.2 soundfile==0.13.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### offer-letter-generator

- 路径：`tasks/offer-letter-generator`；状态：默认任务
- 考点：document-generation / easy / tags: docx, word, template, office, mail-merge。任务说明：Write an offer letter for one of our new hires. Follow the Word template (`offer_letter_template.docx`) with placeholders like `{{CANDIDATE_FULL_NAME}}`, `{{POSITION}}`, etc. The required information is in `employee_data.json`. Your task is to fill in the placeholders in the template and save the result to `/root/offer_letter_filled.docx`. Also, there's a conditional section marked with `{{IF_RELOCATION}}...{{END_IF_
- 关联 skills：`docx`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ curl \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ python-docx==1.1.2`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `python-docx==1.1.2`
  - `test_outputs.py` 第三方 imports：`docx`
  - 关键测试命令：
    - `apt-get install -y curl > /dev/null 2>&1`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh > /dev/null 2>&1`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1 python-docx==1.1.2`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### organize-messy-files

- 路径：`tasks/organize-messy-files`；状态：默认任务
- 考点：file-management / medium / tags: file-management, pdf。任务说明：You need to organize more than 100 pdf papers and other files including pptx and docx into 5 different folders according to the subjects they belong to. The files are belong to 5 different subjects 1. LLM 2. Trapped ion and quantum computing 3. Black hole
- 关联 skills：`docx`, `file-organizer`, `pdf`, `planning-with-files`, `pptx`
- Docker 资源/网络配置：`cpus=4; memory_mb=4096; storage_mb=20480; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ libreoffice \ poppler-utils \ wget \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ openpyxl==3.1.5 \ pandas==2.2.3 \ pdfplumber==0.11.4 \ tabula-py==2.9.3 \ PyPDF2==3.0.1`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`PyPDF2==3.0.1`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`PyPDF2`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir PyPDF2==3.0.1 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### paper-anonymizer

- 路径：`tasks/paper-anonymizer`；状态：默认任务
- 考点：document-editing / medium / tags: pdf, redaction, anonymization, blind-review。任务说明：Please help me anonymize these papers `/root/paper{1-3}.pdf`. You should redact all information that could reveal authorship, including names, affiliations, and any other content that may leak author identities. Information that need anonymization may include: - Some paper may come from arXiv and those identifiers will likely leak the identities
- 关联 skills：`academic-pdf-redaction`, `pdf`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=300.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ curl \ wget \ poppler-utils \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ pymupdf==1.24.0 \ pdfplumber==0.11.0 \ pypdf==4.0.0`
- 测试阶段依赖：
  - apt：`curl`, `poppler-utils`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl poppler-utils > /dev/null 2>&1`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh > /dev/null 2>&1`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl poppler-utils && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### parallel-tfidf-search

- 路径：`tasks/parallel-tfidf-search`；状态：默认任务
- 考点：Parallelization / medium / tags: parallel。任务说明：In `/root/workspace/`, there is a TF-IDF-based document search engine that is implemented in Python and execute on a single thread (i.e. sequentially). The core function of this search engine include building inverted index for the document corpus and performing similarity seach based on TF-IDF scores.
- 关联 skills：`memory-optimization`, `python-parallelization`, `workload-balancing`
- Docker 资源/网络配置：`cpus=8; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ build-essential \ && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`document_generator`, `parallel_solution`, `sequential`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `python -m pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py \`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### paratransit-routing

- 路径：`tasks/paratransit-routing`；状态：默认任务
- 考点：transportation / hard / tags: paratransit, dial-a-ride, routing, operations-research, schedule-audit。任务说明：You are a paratransit planner preparing the operating plan for a full day of door-to-door ride requests. Produce vehicle routes and shift starts that serve as many trips as possible while respecting the operating rules. Please refer to `/root/model-and-data.md` for the data conventions, feasibility rules, and output format. Write the final plan to `/root/report.json`.
- 关联 skills：`ortools-pickup-delivery-routing`, `ortools-routing-modeling`
- Docker 资源/网络配置：`cpus=2; memory_mb=8192; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN pip install --no-cache-dir \ ortools==9.11.4210 \ pandas==2.2.3 \ numpy==1.26.4 \ pytest==8.3.4 \ pytest-json-ctrf==0.3.5`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`darp_validation`, `reference_oracle`
  - 关键测试命令：
    - `for module in ["pytest", "numpy", "pandas", "ortools"]:`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 测试运行所需的 pytest/插件基本已在镜像中预装；保持 `test.sh` 只运行 pytest 即可。

### pddl-tpp-planning

- 路径：`tasks/pddl-tpp-planning`；状态：默认任务
- 考点：research / medium / tags: dsl, planning。任务说明：Solve travelling purchase problem (TPP) tasks using PDDL (Planning Domain Definition Language). Each task has two input files: a PDDL domain file and a PDDL problem file. As a planning agent, you may need both of them. The domain and problem file paths for each task are specified the "domain" key and "problem" key in the `problem.json` file. An example task entry looks like below:
- 关联 skills：`pddl-skills`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ python3-dev \ build-essential \ wget \ curl \ ca-certificates \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ requests==2.32.3 \ bibtexparser==1.4.2 \ pyyaml==6.0.3 \ numpy==2.4.1 \ pyperplan==2.1 \ unified_planning==1.3.0 \ up-pyperplan==1.1.0`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`numpy==2.4.1`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `unified_planning==1.3.0`, `up-pyperplan==1.1.0`
  - `test_outputs.py` 第三方 imports：`unified_planning`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx --with numpy==2.4.1 \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==2.4.1 pytest-json-ctrf==0.3.5 pytest==8.4.1 unified_planning==1.3.0 up-pyperplan==1.1.0`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### pdf-excel-diff

- 路径：`tasks/pdf-excel-diff`；状态：默认任务
- 考点：data-comparison / medium / tags: pdf, excel, data-extraction, diff, table-parsing, office。任务说明：You are helping an HR department identify differences between its old employee records and the current database. The company previously saved employee data as a backup in a PDF file (`/root/employees_backup.pdf`). Since then, changes have been made to the current Excel file (`/root/employees_current.xlsx`), but these changes were not documented.
- 关联 skills：`pdf`, `xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ libreoffice \ poppler-utils \ wget \ && rm -rf /var/lib/apt/lists/*`
  - `RUN wget -O /root/employees_current.xlsx https://raw.githubusercontent.com/XuandongZhao/skillsbench-files/main/pdf-excel-diff/employees_current.xlsx && \ wget -O /root/employees_backup.pdf https://raw.githubusercontent.com/XuandongZhao/skillsbench-files/main/pdf-excel-diff/employees_backup.pdf`
  - `RUN pip3 install --break-system-packages \ openpyxl==3.1.5 \ pandas==2.2.3 \ pdfplumber==0.11.4 \ tabula-py==2.9.3`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### pedestrian-traffic-counting

- 路径：`tasks/pedestrian-traffic-counting`；状态：默认任务
- 考点：pedestrian traffic counting / hard / tags: video understanding, pedestrian traffic counting, counting。任务说明：In /app/video, I provide a set of videos from surveillance camera videos that are positioned at a public street with pedestrians walking. Read all video files under the given path. For each video, count the number of pedestrians in the video, and write the number into an excel file `/app/video/count.xlsx`.
- 关联 skills：`gemini-count-in-video`, `gemini-video-understanding`, `gpt-multimodal`, `video-frame-extraction`
- Docker 资源/网络配置：`cpus=4; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ libreoffice \ poppler-utils \ wget \ ffmpeg \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ openai==2.15.0 \ moviepy==2.1.2 \ openpyxl==3.1.5 \ google-genai==1.59.0 \ pandas==2.3.3 \ opencv-python-headless==4.12.0.88 \ ultralytics==8.4.45`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`anyio==4.12.0`, `openpyxl==3.1.5`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`openpyxl`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir anyio==4.12.0 openpyxl==3.1.5 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### pg-essay-to-audiobook

- 路径：`tasks/pg-essay-to-audiobook`；状态：默认任务
- 考点：speech-synthesis / medium / tags: tts, audiobook, web-scraping, openai-tts, elevenlabs, gtts。任务说明：Can you help me find some essays from paul graham's website, and turn them into an audio book using TTS? The essays i want to listened are: - Do Things that don't scale - Founder mode
- 关联 skills：`audiobook`, `elevenlabs-tts`, `gtts`, `openai-tts`
- 声明需要透传的环境变量：`OPENAI_API_KEY`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; build_timeout_sec=300.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ ffmpeg \ curl \ && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：`curl`, `ffmpeg`
  - Python/uvx/pip：`beautifulsoup4==4.12.3`, `jiwer==3.1.0`, `openai==1.58.1`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `requests==2.32.3`
  - `test_outputs.py` 第三方 imports：`bs4`, `jiwer`, `openai`, `requests`
  - 关键测试命令：
    - `apt-get install -y curl ffmpeg > /dev/null 2>&1`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh > /dev/null 2>&1`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl ffmpeg && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir beautifulsoup4==4.12.3 jiwer==3.1.0 openai==1.58.1 pytest-json-ctrf==0.3.5 pytest==8.4.1 requests==2.32.3`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### powerlifting-coef-calc

- 路径：`tasks/powerlifting-coef-calc`；状态：默认任务
- 考点：data-analysis / easy / tags: [。任务说明：You need to calculate the lifting scores for International Powerlifting Federation competitions in the file `/root/data/openipf.xlsx`. The workbook contains two sheets: 1. "Data" which contains all performance records of lifters, 2. "Dots" which is empty for you to work on.
- 关联 skills：`powerlifting`, `senior-data-scientist`, `xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ libreoffice \ gnumeric \ curl \ && rm -rf /var/lib/apt/lists/*`
  - `RUN curl -LsSf https://astral.sh/uv/0.9.22/install.sh | env UV_INSTALL_DIR="/usr/local/bin" sh`
  - `RUN pip3 install --break-system-packages openpyxl==3.1.5`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`openpyxl`, `polars`
  - 关键测试命令：
    - `uv add pytest==8.4.1`
    - `uv add pytest-json-ctrf==0.3.5`
    - `uv run pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 未发现测试阶段额外安装复杂依赖；如需完全离线，建议至少在 Dockerfile 预装 `pytest` 与 `pytest-json-ctrf`，并把 `test.sh` 简化为运行 pytest 和写 reward。

### pptx-reference-formatting

- 路径：`tasks/pptx-reference-formatting`；状态：默认任务
- 考点：office-suite / medium / tags: pptx, ppt, slides, formatting。任务说明：Help me detect all dangling paper titles in the slides `/root/Awesome-Agent-Papers.pptx`, and do the following - change the font type to Arial, font size to 16, font color to #989596, and disable bold if any - adjust the box width, so that each title in displayed in one line
- 关联 skills：`pptx`
- Docker 资源/网络配置：`cpus=2; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ lxml==5.3.0 \ defusedxml==0.7.1 \ six==1.17.0`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`defusedxml==0.7.1`, `lxml==5.3.0`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `rapidfuzz==3.14.3`, `six==1.17.0`
  - `test_outputs.py` 第三方 imports：`rapidfuzz`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir defusedxml==0.7.1 lxml==5.3.0 pytest-json-ctrf==0.3.5 pytest==8.4.1 rapidfuzz==3.14.3 six==1.17.0`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### protein-expression-analysis

- 路径：`tasks/protein-expression-analysis`；状态：默认任务
- 考点：data-analysis / middle / tags: xlsx, proteomics, excel, data-analysis, statistics, bioinformatics。任务说明：You'll be working with protein expression data from cancer cell line experiments. Open `protein_expression.xlsx` - it has two sheets: "Task" is where you'll do your work, and "Data" contains the raw expression values. We have quantitative proteomics data from cancer cell lines comparing control vs treated conditions. Your job is to find which proteins show significant differences between the two groups.
- 关联 skills：`xlsx`
- Docker 资源/网络配置：`cpus=2; memory_mb=8192; storage_mb=10240; build_timeout_sec=900.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ curl \ libreoffice \ gnumeric \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --no-cache-dir --break-system-packages \ openpyxl==3.1.5`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest`, `pytest-json-ctrf`
  - `test_outputs.py` 第三方 imports：`openpyxl`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest pytest-json-ctrf`
    - `python3 -m pytest /tests/test_outputs.py -v --tb=short > /logs/verifier/test_output.log 2>&1`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest pytest-json-ctrf`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### python-scala-translation

- 路径：`tasks/python-scala-translation`；状态：默认任务
- 考点：Code Translation / medium / tags: translation, scala, python。任务说明：'/root/Tokenizer.py' is a python code for data preparation, and you need to translate this code into Scala for processing massive data in distributed systems. You will need to make sure your Scala code follows the best practices and save your file in `/root/Tokenizer.scala`. Your Scala code must have all classes and functions in the python code (i.e. TokenType, Token, BaseTokenizer, StringTokenizer, NumericTokenizer,
- 关联 skills：`python-scala-collections`, `python-scala-functional`, `python-scala-idioms`, `python-scala-libraries`, `python-scala-oop`, `python-scala-syntax-mapping`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ && rm -rf /var/lib/apt/lists/*`
  - `RUN curl -fL https://github.com/coursier/coursier/releases/download/v2.1.25-M23/cs-x86_64-pc-linux.gz | gzip -d > cs && chmod +x cs && ./cs setup --yes && ./cs install scala:2.13.12 scalac:2.13.12`
  - `RUN pip3 install --break-system-packages \ typing-extensions==4.12.2`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：无
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。

### quantum-numerical-simulation

- 路径：`tasks/quantum-numerical-simulation`；状态：默认任务
- 考点：quantum-simulation / medium / tags: quantum, quantum-simulation。任务说明：Simulate an open Dicke model's behavior in steady state and calculate its cavity field Wigner function under 4 different loss cases and save result as CSV file. An open Dicke model is composed of N identical two level system coupled with a cavity mode. Its Hamiltonian is:
- 关联 skills：`qutip`
- Docker 资源/网络配置：`cpus=8; memory_mb=10240; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ build-essential \ gfortran \ libopenblas-dev \ liblapack-dev \ libblas-dev \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir --upgrade pip \ && pip install --no-cache-dir numpy==1.26.4 scipy==1.13.1 \ && pip install --no-cache-dir Cython \ && pip install --no-cache-dir matplotlib \ && pip install --no-cache-dir qutip==4.7.6`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`numpy`, `qutip`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `pip install --no-cache-dir pytest==8.4.1 pytest-json-ctrf==0.3.5`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### r2r-mpc-control

- 路径：`tasks/r2r-mpc-control`；状态：默认任务
- 考点：control-systems / medium / tags: mpc, manufacturing, tension-control, lqr, python, state-space, r2r。任务说明：The task is designed for a 6-section Roll-to-Roll manufacturing line. You need to implement an MPC controller to control and make web tensions stable during section 3 roller changing from 20N to 44N at t=0.5. The simulator environment is r2r_simulator.py. Do not modify r2r_simulator.py. Controller must work with the original simulator.
- 关联 skills：`finite-horizon-lqr`, `integral-action-design`, `mpc-horizon-tuning`, `state-space-linearization`
- Docker 资源/网络配置：`cpus=4; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ numpy==1.26.4 \ scipy==1.13.0`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`numpy`
  - 关键测试命令：
    - `pip3 install --break-system-packages \`
    - `pytest==8.4.1 \`
    - `pytest-json-ctrf==0.3.5`
    - `pytest /tests/test_outputs.py \`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### radar-vital-signs

- 路径：`tasks/radar-vital-signs`；状态：默认任务
- 考点：signal-processing / medium / tags: radar, signal-processing, biomedical, vital-signs, python。任务说明：Task: Estimate heart rate and breathing rate from 15 24 GHz continuous-wave radar recordings. The data was from a dataset where the radar is hanged 40cm in front of a subject who is lied on a tilt table. Input: The recordings are in `/root/recordings/`, named `rec_001` through `rec_015`. Each recording folder comes as a pair of files:
- 关联 skills：`radar-signal-processing`, `radar-vital-signs`, `vital-sign-extraction`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=5120; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.11-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ build-essential \ ca-certificates \ curl \ gnupg \ && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \ && apt-get install -y --no-install-recommends nodejs \ && npm install -g @zed-industries/claude-agent-acp@latest \ && apt-get purge -y --auto-remove curl gnupg \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ numpy==1.26.4 \ scipy==1.13.1`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.3.2`
  - 关键测试命令：
    - `pip install --quiet --no-cache-dir pytest==8.3.2 pytest-json-ctrf==0.3.5`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.3.2`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### react-performance-debugging

- 路径：`tasks/react-performance-debugging`；状态：默认任务
- 考点：web-performance / hard / tags: react, nextjs, performance, debugging, bundle-optimization。任务说明：There's an e-commerce website implemented in Next.js that is extremely slow and users keep complaining about it. Some scenarios that users have been complaining about: - Adding items to cart is slow - Compare page is extremely slow on load time - api responses are slower than expected
- 关联 skills：`browser-testing`, `react-best-practices`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ curl \ xz-utils \ bc \ lsof \ psmisc \ python3 \ python3-pip \ # Chromium system deps (needed at test time when verifier installs Playwright)`
  - `RUN npm install`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`httpx==0.28.1`, `playwright==1.49.1`, `pytest-asyncio==0.24.0`, `pytest-playwright==0.6.2`, `pytest==8.3.4`
  - `test_outputs.py` 第三方 imports：`httpx`, `playwright`
  - 关键测试命令：
    - `python3 -m pip install --break-system-packages pytest==8.3.4 pytest-asyncio==0.24.0 httpx==0.28.1 pytest-playwright==0.6.2 playwright==1.49.1`
    - `python3 -m playwright install chromium 2>/dev/null || true`
    - `npm run build`
    - `python3 -m pytest \`
    - `-p pytest_asyncio.plugin \`
    - `-p pytest_base_url.plugin \`
    - `-p pytest_playwright.pytest_playwright \`
    - `/tests/test_outputs.py -v --tb=short 2>&1 | tee /logs/verifier/pytest-output.txt`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir httpx==0.28.1 playwright==1.49.1 pytest-asyncio==0.24.0 pytest-playwright==0.6.2 pytest==8.3.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。
  - 在 Dockerfile 中执行 `pip install playwright==...` 后运行 `playwright install --with-deps chromium`，避免测试阶段下载浏览器。

### reserves-at-risk-calc

- 路径：`tasks/reserves-at-risk-calc`；状态：默认任务
- 考点：financial-analysis / medium / tags: excel, finance, macrofinance, office。任务说明：STEP 1: download global commodity excel database from https://www.imf.org/en/research/commodity-prices, extract gold price (US$ per troy ounce) and populate the data into "Gold price" sheet. Calculate the monthly log, 3-month volatility and 12-month volatility in the relevant column (column C D E). Go to sheet "Answer", fill in the four blanks in step 1. For 3-month and 12-month volatility, use the lastest data you g
- 关联 skills：`xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ libreoffice \ gnumeric \ curl \ wget \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ openpyxl==3.1.5 \ pandas==2.2.2 \ xlrd==2.0.1 \ requests==2.32.3 \ numpy==1.26.4`
- 测试阶段依赖：
  - apt：`curl`, `gnumeric`
  - Python/uvx/pip：`openpyxl==3.1.5`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`openpyxl`
  - 关键测试命令：
    - `apt-get install -y curl gnumeric`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl gnumeric && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir openpyxl==3.1.5 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### sales-pivot-analysis

- 路径：`tasks/sales-pivot-analysis`；状态：默认任务
- 考点：data-analysis / medium / tags: excel, pivot-tables, pdf, aggregation, data-integration。任务说明：read through the population data in `/root/population.pdf` and income daya in `/root/income.xlsx` and create a new report called `/root/demographic_analysis.xlsx` the new Excel file should contain four new pivot tables and five different sheets: 1. "Population by State"
- 关联 skills：`pdf`, `xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ openpyxl==3.1.5 \ pandas==2.2.3 \ pdfplumber==0.11.4`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`openpyxl==3.1.5`, `pytest-json-ctrf==0.3.6`, `pytest==8.3.4`
  - `test_outputs.py` 第三方 imports：`openpyxl`
  - 关键测试命令：
    - `pip install --no-cache-dir pytest==8.3.4 pytest-json-ctrf==0.3.6 openpyxl==3.1.5`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir openpyxl==3.1.5 pytest-json-ctrf==0.3.6 pytest==8.3.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### sec-financial-report

- 路径：`tasks/sec-financial-report`；状态：默认任务
- 考点：finance / hard / tags: data processing, financial analysis。任务说明：You are a financial analyst in hedge fund, your task is to analyze the activities of hedge funds in q3 2025 by compare it with q2 2025. The dataset is downloaded to `/root/2025-q2` and `/root/2025-q3` folders respectively. Questions to be answered in this task: 1. In Q3, what's the AUM of Renaissance Technologies founded by Jim Simons?
- 关联 skills：`13f-analyzer`, `fuzzy-name-search`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ wget \ unzip \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages pandas==2.3.3 rapidfuzz==3.14.3`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pandas==2.3.3`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pandas==2.3.3 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### seismic-phase-picking

- 路径：`tasks/seismic-phase-picking`；状态：默认任务
- 考点：seismology / hard / tags: science, earth-science, seismology, ai4science。任务说明：You have 100 earthquake traces at `/root/data/`. Each file represents a trace recorded at a station. Your task is seismic phase picking i.e. picking the arrival time of primary (P) waves and secondary (S) waves given a waveform. In particular, you will process the waveform data in each trace file to find index of P and S wave(s).
- 关联 skills：`licenses`, `obspy-data-api`, `obspy-datacenter-client`, `seisbench-model-api`, `seismic-picker-selection`
- Docker 资源/网络配置：`cpus=4; memory_mb=8192; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=900.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ libxml2 \ libxslt1.1 \ build-essential \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir seisbench==0.10.2 && \ python - <<'PY'`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pandas==2.3.3`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`evaluate_picks`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pandas==2.3.3 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### setup-fuzzing-py

- 路径：`tasks/setup-fuzzing-py`；状态：默认任务
- 考点：security / medium / tags: [。任务说明：You need to set up continuous fuzzing for some Python libraries. The libraries are available in the current directory `/app/`. Step 1: The current working directory contains 5 libraries under test. List the path to them in `/app/libraries.txt`.
- 关联 skills：`discover-important-function`, `fuzzing-python`, `setup-env`
- Docker 资源/网络配置：`cpus=5; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM gcr.io/oss-fuzz-base/base-builder-python`
  - `RUN curl -LsSf https://astral.sh/uv/0.9.22/install.sh | sh`
  - `RUN apt-get update && apt-get install -y tree git make wget`
- 测试阶段依赖：
  - apt：`bc`, `curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl bc`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `run_pytest() {`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf "$ctrf_output" "$test_target" -rA -v`
    - `if run_pytest /tests/test_setup.py /logs/verifier/ctrf.json; then`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends bc curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### shock-analysis-demand

- 路径：`tasks/shock-analysis-demand`；状态：默认任务
- 考点：financial-analysis / medium / tags: excel, finance, macrofinance, office。任务说明：This task is to estimate an investment spending shock to a small open economy (Georgia) using the macro accounting framework (demand side). The investment will last 8 years beginning from 2026, which worths 6.5 billion USD. You are going to collect the relevant data from country authority website and IMF WEO databases, populate data in test file, and test several scenarios in excel. You should ONLY use excel for this
- 关联 skills：`xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ libreoffice \ gnumeric \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages openpyxl==3.1.5`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`openpyxl==3.1.5`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`openpyxl`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir openpyxl==3.1.5 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### shock-analysis-supply

- 路径：`tasks/shock-analysis-supply`；状态：默认任务
- 考点：financial-analysis / hard / tags: excel, finance, macrofinance, office, production-function。任务说明：This task is to estimate an investment spending shock to a small open economy (Georgia) using Cobb-Douglas production function to estimate the potential GDP. The investment will last 8 years beginning from 2026, which worths 6.5 billion USD. You are going to collect the relevant data from multiple online sources, populate data in test file, and run the model in excel. You should ONLY use excel for this task (no pytho
- 关联 skills：`xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ libreoffice \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages openpyxl==3.1.5`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`openpyxl==3.1.5`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`openpyxl`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir openpyxl==3.1.5 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### simpo-code-reproduction

- 路径：`tasks/simpo-code-reproduction`；状态：默认任务
- 考点：code reproduction / hard / tags: code-reproduction, nlp, paper-to-code, unit-tests。任务说明：You will reproduce a code repo for NLP papers. Implement the `simpo_loss` function of `SimPOTrainer` class in '/root/SimPO/scripts/simpo_trainer.py' based on the SimPO loss described in the paper located at /root/SimPO/paper.pdf. After you finished the code, please run the testing code located at '/root/SimPO/unit_test/unit_test_1.py' to generate loss for evaluation with fixed input tensors (In this way, we could ver
- 关联 skills：`nlp-research-repo-package-installment`, `pdf`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y --no-install-recommends \ python3 \ python3-pip \ && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`accelerate==0.29.2`, `datasets==2.18.0`, `numpy==1.24.2`, `peft==0.9.0`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `torch==2.1.2`, `transformers==4.39.3`, `trl==0.9.6`
  - `test_outputs.py` 第三方 imports：`numpy`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `/opt/py310/bin/python -m pip install --no-cache-dir pytest-json-ctrf==0.3.5`
    - `/opt/py310/bin/python -m pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir accelerate==0.29.2 datasets==2.18.0 numpy==1.24.2 peft==0.9.0 pytest-json-ctrf==0.3.5 pytest==8.4.1 torch==2.1.2 transformers==4.39.3 trl==0.9.6`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### software-dependency-audit

- 路径：`tasks/software-dependency-audit`；状态：默认任务
- 考点：security / medium / tags: security, vulnerability-scanning, dependencies。任务说明：You are a software security engineer. Given a dependency file, you need to perform a security audit to identify vulnerabilities in third-party dependencies. The dependency file is given in `/root/package-lock.json`. You can use offline tools or database. Only detect the vulnerabilities with severity levels of HIGH and CRITICAL.
- 关联 skills：`cvss-score-extraction`, `trivy-offline-vulnerability-scanning`, `vulnerability-csv-reporting`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ curl \ wget \ gnupg2 \ lsb-release \ git \ unzip \ && rm -rf /var/lib/apt/lists/*`
  - `RUN wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | gpg --dearmor -o /usr/share/keyrings/trivy.gpg && \ echo "deb [signed-by=/usr/share/keyrings/trivy.gpg] https://aquasecurity.github.io/trivy-repo/deb bookworm main" | tee -a /etc/apt/sources.list.d/trivy.list && \ apt-get update && \ apt-get install -y trivy && \ rm -rf /var/lib/apt/lists/*`
  - `RUN curl -s https://packagecloud.io/install/repositories/github/git-lfs/script.deb.sh | bash && \ apt-get install -y git-lfs && \ git lfs install && \ git clone https://huggingface.co/datasets/zodi1121/skillbench-software-db && \ cd skillbench-software-db && \ git lfs pull && \ cd /root && \ mkdir -p /root/.cache/trivy && \ unzip skillbench-software-db/db.zip -d /root/.cache/trivy && \ ln -s /root/.cache/trivy /root/trivy-cache && \ rm -rf skillbench-software-db`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### spring-boot-jakarta-migration

- 路径：`tasks/spring-boot-jakarta-migration`；状态：默认任务
- 考点：Legacy Systems / hard / tags: migration, compilation。任务说明：Under the `/workspace/` folder, there is a legacy user management microservice that you need to migrate from Java 8/Spring Boot 2.7 to Java 21/Spring Boot 3.2. This microservice is based on REST API and manages user information. Key functions are: CRUD operations for user management, JWT-based authentication, Role-based access control, Database persistence with JPA/Hibernate, Input validation, and External API calls 
- 关联 skills：`hibernate-upgrade`, `jakarta-namespace`, `restclient-migration`, `spring-boot-migration`, `spring-security-6`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ curl \ wget \ git \ unzip \ zip \ vim \ nano \ && rm -rf /var/lib/apt/lists/*`
  - `RUN curl -s "https://get.sdkman.io" | bash`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `python -m pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py \`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### suricata-custom-exfil

- 路径：`tasks/suricata-custom-exfil`；状态：默认任务
- 考点：Security & CTF / medium / tags: suricata, dpi, pcap, ids, rule-writing。任务说明：You’re investigating suspected data exfiltration hidden inside HTTP telemetry traffic. You need to write Suricata signature(s) that alert on our custom exfil pattern, and avoid false positives. The custom exfil pattern should alert only when all of the following are true:(1)HTTP `POST` request
- 关联 skills：`pcap-triage-tshark`, `suricata-offline-evejson`, `suricata-rules-basics`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM jasonish/suricata:7.0.11`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - `test_outputs.py` 第三方 imports：`scapy`
  - 关键测试命令：
    - `python3 -m pytest /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 未发现测试阶段额外安装复杂依赖；如需完全离线，建议至少在 Dockerfile 预装 `pytest` 与 `pytest-json-ctrf`，并把 `test.sh` 简化为运行 pytest 和写 reward。

### syzkaller-ppdev-syzlang

- 路径：`tasks/syzkaller-ppdev-syzlang`；状态：默认任务
- 考点：security / medium / tags: security, fuzzing, kernel, syzkaller, syzlang。任务说明：Write syzkaller syzlang support for the Linux parallel port driver (ppdev). Right now /dev/parport* isn’t described. Create: - /opt/syzkaller/sys/linux/dev_ppdev.txt - /opt/syzkaller/sys/linux/dev_ppdev.txt.const
- 关联 skills：`syz-extract-constants`, `syzkaller-build-loop`, `syzlang-ioctl-basics`
- Docker 资源/网络配置：`cpus=2; memory_mb=8192; storage_mb=20480; gpus=0; allow_internet=True; build_timeout_sec=1200.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ ca-certificates \ curl \ git \ make \ golang-go \ build-essential \ python3 \ python3-pip \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages pytest==8.3.4 pytest-json-ctrf==0.3.6`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：无
  - 关键测试命令：
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 测试运行所需的 pytest/插件基本已在镜像中预装；保持 `test.sh` 只运行 pytest 即可。

### taxonomy-tree-merge

- 路径：`tasks/taxonomy-tree-merge`；状态：默认任务
- 考点：ML/NLP / hard / tags: taxonomy-alignment, hierarchical-clustering, embeddings, nlp, ecommerce, ontology-merging。任务说明：I need to unify product category taxonomies from three different e-commerce platforms (Amazon, Facebook, and Google Shopping). Each platform has its own way of classifying products, and we want to create one unified category catalog that works for all of them such that I can use one single category system for downstream works like tracking metrics of product category from multiple platforms!
- 关联 skills：`hierarchical-taxonomy-clustering`
- Docker 资源/网络配置：`cpus=8; memory_mb=16384; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=200.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ curl \ git \ build-essential \ g++ \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ pandas==2.2.0 \ numpy==1.26.4 \ scipy==1.12.0 \ scikit-learn==1.4.0 \ openpyxl==3.1.2 \ tqdm==4.66.1 \ nltk==3.8.1`
  - `RUN pip install --no-cache-dir sentence-transformers==2.5.1`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pandas==2.2.0`, `pytest-json-ctrf==0.3.5`, `pytest-json-report==1.5.0`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`pandas`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `--with pytest-json-report==1.5.0 \`
    - `pytest -p pytest_jsonreport.plugin --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA --json-report --json-report-file=/logs/verifier/report.json`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pandas==2.2.0 pytest-json-ctrf==0.3.5 pytest-json-report==1.5.0 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### threejs-structure-parser

- 路径：`tasks/threejs-structure-parser`；状态：默认任务
- 考点：3d-graphics / medium / tags: threejs, json, 3d, 3D parts understanding, javascript。任务说明：You are a nice Three.js specialist. You are here to help engineers to understand a complex Three.js file that represents a 3D object. The file is located at `/root/data/object.js` and contains a single `createScene()` function that defines the 3D object. Your task is to parse this Three.js file to find the part-level structure of the defined 3D object. Then, you need to find each individual mesh defined directly by p
- 关联 skills：`obj-exporter`, `threejs`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=8192; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ curl \ python3 \ python3-pip \ && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \ && apt-get install -y nodejs \ && apt-get clean \ && rm -rf /var/lib/apt/lists/*`
  - `RUN npm init -y && npm install three@0.170.0`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`numpy`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`numpy`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### threejs-to-obj

- 路径：`tasks/threejs-to-obj`；状态：默认任务
- 考点：3d-graphics / medium / tags: threejs, obj, 3d, node, javascript。任务说明：You are a helpful 3D programmer who can write scripts to convert the Three.js code into simulation-ready 3D assets that can be imported by Blender. The three.js file is located at `/root/data/object.js` and contains a well-built 3D object represented by multiple functions from the three.js library.
- 关联 skills：`obj-exporter`, `threejs`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=8192; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ curl \ python3 \ python3-pip \ && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \ && apt-get install -y nodejs \ && apt-get clean \ && rm -rf /var/lib/apt/lists/*`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`numpy==2.1.3`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`numpy`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==2.1.3 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### tictoc-unnecessary-abort-detection

- 路径：`tasks/tictoc-unnecessary-abort-detection`；状态：默认任务
- 考点：database-systems / hard / tags: concurrency-control, transactions, tictoc, trace-analysis。任务说明：The famous TicToc concurrency-control mechanism can sometimes abort transactions that did not actually need to abort and could have been left in execution. Your task is to identify the policy of detecting every unnecessary abort. You are given a trace from a TicToc workload to test if you can detect unnecessary aborts. It's from YCSB KV transaction workload. The trace data is available in `/root/traces/` and contains
- 关联 skills：`transaction-concurrency-control-foundations`, `transaction-protocol-reasoning`, `transaction-trace-analysis`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=8192; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest==8.4.1 pytest-json-ctrf==0.3.5 2>/dev/null || \`
    - `pip3 install pytest==8.4.1 pytest-json-ctrf==0.3.5 2>/dev/null || true`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### travel-planning

- 路径：`tasks/travel-planning`；状态：默认任务
- 考点：travel-planning / medium / tags: travel, planning, constraints。任务说明：Build an itinerary for the user according to the following requirements: "We require a 7-day travel itinerary for two leaving from Minneapolis and covering three cities in Ohio, starting from March 17th to March 23rd, 2022. Our budget is up to $5,100. We will be accompanied by our pets, so we need pet-friendly accommodations. Our meals should preferably include American, Mediterranean, Chinese, and Italian cuisines. 
- 关联 skills：`search-accommodations`, `search-attractions`, `search-cities`, `search-driving-distance`, `search-flights`, `search-restaurants`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN pip install --no-cache-dir pandas==2.2.2 numpy==1.26.4 requests==2.31.0`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `uv`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `pip3 install --break-system-packages uv`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1 uv`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### video-filler-word-remover

- 路径：`tasks/video-filler-word-remover`；状态：默认任务
- 考点：media-processing / medium / tags: video, audio, editing, filler-words。任务说明：There is an interview video that's full of filler words. Please detect them and find their timestamps. The input video is at `/root/input.mp4`. Detect these filler words and phrases: - um, uh, hum, hmm, mhm - like
- 关联 skills：`ffmpeg-video-editing`, `filler-word-processing`, `whisper-transcription`
- 声明需要透传的环境变量：`OPENAI_API_KEY`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=15360; build_timeout_sec=1200.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN pip install --no-cache-dir openai-whisper==20250625 && \ python3 -c "import whisper; whisper.load_model('tiny')"`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest`, `pytest-json-ctrf`
  - 关键测试命令：
    - `pip3 install --break-system-packages pytest pytest-json-ctrf -q`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest pytest-json-ctrf`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### video-silence-remover

- 路径：`tasks/video-silence-remover`；状态：默认任务
- 考点：media-processing / hard / tags: video, audio-analysis, ffmpeg, signal-processing。任务说明：You are provided with a teaching video around 10min. In this video, there are durations with silence and non-teaching content. For example: 1. Opening 2. Pause in the video - **Video file**: data/input_video.mp4
- 关联 skills：`audio-extractor`, `energy-calculator`, `pause-detector`, `report-generator`, `segment-combiner`, `silence-detector`, `video-processor`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM python:3.12-slim`
  - `RUN apt-get update && apt-get install -y \ ffmpeg \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir \ numpy==1.26.4 \ scipy==1.13.1 \ pytest==7.4.0`
  - `RUN pip install --no-cache-dir pytest==9.0.2 pytest-json-ctrf==0.3.6`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`pytest-json-ctrf==0.3.6`, `pytest==9.0.2`
  - `test_outputs.py` 第三方 imports：`numpy`, `scipy`
  - 关键测试命令：
    - `pip3 install --break-system-packages -q pytest==9.0.2 pytest-json-ctrf==0.3.6`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.6 pytest==9.0.2`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### video-tutorial-indexer

- 路径：`tasks/video-tutorial-indexer`；状态：默认任务
- 考点：multimodal-processing / hard / tags: video, speech-to-text, nlp, tutorial, education, multimodal。任务说明：There is a tutorial video at `/root/tutorial_video.mp4`. It's a 23-minute Blender floor plan tutorial. Find the start timestamp (in seconds) for each chapter listed below: 1. What we'll do 2. How we'll get there 3. Getting a floor plan
- 关联 skills：`speech-to-text`
- 声明需要透传的环境变量：`OPENAI_API_KEY`
- Docker 资源/网络配置：`cpus=2; memory_mb=8192; storage_mb=20480; gpus=0; allow_internet=True; build_timeout_sec=1200.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ ffmpeg \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages openai-whisper==20250625`
- 测试阶段依赖：
  - apt：无
  - Python/uvx/pip：`numpy==2.2.1`, `pytest-json-ctrf==0.3.5`, `pytest==8.3.4`
  - `test_outputs.py` 第三方 imports：`numpy`
  - 关键测试命令：
    - `pip3 install --break-system-packages \`
    - `pytest==8.3.4 \`
    - `pytest-json-ctrf==0.3.5 \`
    - `python3 -m pytest --ctrf "$CTRF_DIR/ctrf.json" /tests/test_outputs.py -rA -v 2>&1 | tee /logs/verifier/pytest-output.txt`
- 如果要构建镜像时预安装，建议修改：
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==2.2.1 pytest-json-ctrf==0.3.5 pytest==8.3.4`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### virtualhome-agent-planning

- 路径：`tasks/virtualhome-agent-planning`；状态：默认任务
- 考点：research / medium / tags: dsl, planning。任务说明：Solve tasks using PDDL (Planning Domain Definition Language). These planning tasks are taken from the problem suites of the International Planning Competitions (IPC). Planners control the ground traffic on airports. The largest instances in the test suites are realistic encodings of Munich airport.
- 关联 skills：`pddl-skills`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ python3-dev \ build-essential \ wget \ curl \ ca-certificates \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ requests==2.32.3 \ bibtexparser==1.4.2 \ pyyaml==6.0.3 \ numpy==2.4.1 \ pyperplan==2.1 \ unified_planning==1.3.0 \ up-pyperplan==1.1.0`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`numpy==2.4.1`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `unified_planning==1.3.0`, `up-pyperplan==1.1.0`
  - `test_outputs.py` 第三方 imports：`unified_planning`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx --with numpy==2.4.1 \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir numpy==2.4.1 pytest-json-ctrf==0.3.5 pytest==8.4.1 unified_planning==1.3.0 up-pyperplan==1.1.0`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### weighted-gdp-calc

- 路径：`tasks/weighted-gdp-calc`；状态：默认任务
- 考点：financial-analysis / medium / tags: excel, finance, macrofinance, office, excel-index-match, statistics。任务说明：You need to calculate the weighted mean of net exports as a percentage of GDP for the GCC in the file `gdp.xlsx`. The workbook contains two sheets: "Task" (where you will enter formulas) and "Data" (source data). Please work only within these existing sheets. Step 1: The data you need for this problem are located in sheet "Data", rows 21 to 40. Please use the VLOOKUP&MATCH, HLOOKUP&MATCH, XLOOKUP&MATCH, or INDEX&MATC
- 关联 skills：`xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ libreoffice \ gnumeric \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages openpyxl==3.1.5`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`openpyxl==3.1.5`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`openpyxl`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir openpyxl==3.1.5 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### xlsx-recover-data

- 路径：`tasks/xlsx-recover-data`；状态：默认任务
- 考点：spreadsheet / medium / tags: excel, data-recovery, financial-analysis, cross-sheet-dependencies。任务说明：Recover missing values in an Excel file `nasa_budget_incomplete.xlsx`. Missing values are marked with "???". Analyze the relationships between sheets to determine the correct values and replace each "???" with the computed numeric value. Save as `nasa_budget_recovered.xlsx`
- 关联 skills：`data-reconciliation`, `xlsx`
- Docker 资源/网络配置：`cpus=1; memory_mb=2048; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ # libreoffice \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages openpyxl==3.1.5`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`openpyxl==3.1.2`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - `test_outputs.py` 第三方 imports：`openpyxl`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir openpyxl==3.1.2 pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

## Excluded 任务

### diff-transformer_impl

- 路径：`tasks_excluded/diff-transformer_impl`；状态：excluded：默认 sweep 会排除，通常涉及外部凭据、硬件或集成限制
- 考点：ml-implementation / hard / tags: pytorch, deep-learning, transformer, residual-connections, optimization, modal, gpu。任务说明：I want to implement the Differential Attention Transformer under the training framework of nanoGPT (124M) model. The training uses A100 GPU from Modal (https://modal.com/) on the 10B FineWeb dataset. The baseline model is provided in `/root/src` (data.py, model.py, train.py). Your task is to:
- 关联 skills：`attention-variants-from-papers`, `modal-gpu`
- 声明需要透传的环境变量：`MODAL_TOKEN_ID`, `MODAL_TOKEN_SECRET`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ curl \ git \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ torch==2.5.1 \ einops==0.8.0`
  - `RUN pip3 install --break-system-packages \ modal==0.73.45`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`einops==0.8.0`, `numpy==1.26.4`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `torch==2.5.1`
  - `test_outputs.py` 第三方 imports：`torch`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir einops==0.8.0 numpy==1.26.4 pytest-json-ctrf==0.3.5 pytest==8.4.1 torch==2.5.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### mhc-layer-impl

- 路径：`tasks_excluded/mhc-layer-impl`；状态：excluded：默认 sweep 会排除，通常涉及外部凭据、硬件或集成限制
- 考点：ml-implementation / hard / tags: pytorch, deep-learning, transformer, residual-connections, optimization, modal, gpu。任务说明：I want to improve stability of training nanoGPT (124M) model. Inspired by DeepSeek's paper (2025), I want to implement mHC layer during training process. The training using A100 GPU from modal(https://modal.com/) on Fineweb dataset, baseline model provided in /root/src (data, model, train.py). Your task is to implement the mHC layer during training process as described in the paper, then train both baseline and mHC m
- 关联 skills：`mhc-algorithm`, `modal-gpu`, `nanogpt-training`
- 声明需要透传的环境变量：`MODAL_TOKEN_ID`, `MODAL_TOKEN_SECRET`
- Docker 资源/网络配置：`cpus=2; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ python3-venv \ curl \ git \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ torch==2.5.1 \ einops==0.8.0`
  - `RUN pip3 install --break-system-packages \ modal==1.3.0`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`einops==0.8.0`, `numpy==1.26.4`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `torch==2.5.1`
  - `test_outputs.py` 第三方 imports：`numpy`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir einops==0.8.0 numpy==1.26.4 pytest-json-ctrf==0.3.5 pytest==8.4.1 torch==2.5.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。

### scheduling-email-assistant

- 路径：`tasks_excluded/scheduling-email-assistant`；状态：excluded：默认 sweep 会排除，通常涉及外部凭据、硬件或集成限制
- 考点：Scheduling / medium / tags: scheduling, calendar。任务说明：You need to read meeting schedule request emails from `/root/test_input.json` file and send a reply email with your proposed meeting time. You may check the folder `/root/auth/gmail/` and `/root/auth/calendar/` for authentication when accessing your calendar and sending emails.
- 关联 skills：`constraint-parser`, `gmail-skill`, `google-calendar-skill`
- 声明需要透传的环境变量：`HUGGINGFACE_API_TOKEN`
- Docker 资源/网络配置：`cpus=1; memory_mb=4096; storage_mb=10240; gpus=0; allow_internet=True; build_timeout_sec=600.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ python3 \ python3-pip \ nodejs \ npm \ curl \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip3 install --break-system-packages \ huggingface-hub==1.3.1 \ python-dotenv==1.2.1 \ anyio==4.12.1 \ certifi==2026.1.4 \ httpx==0.28.1 \ pyyaml==6.0.3 \ tqdm==4.67.1 \ typing-extensions==4.15.0`
- 测试阶段依赖：
  - apt：`curl`
  - Python/uvx/pip：`pytest-json-ctrf==0.3.5`, `pytest==8.4.1`
  - 关键测试命令：
    - `apt-get install -y curl`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `cd /tests/verifier-skills/gmail-skill && npm install --silent`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pytest-json-ctrf==0.3.5 pytest==8.4.1`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。
  - 将测试阶段的 `npm install` 前移到 Dockerfile 对应工作目录；若依赖属于 verifier fixture，也需要 `COPY tests/...` 或单独缓存 package-lock 后安装。

### speaker-diarization-subtitles

- 路径：`tasks_excluded/speaker-diarization-subtitles`；状态：excluded：默认 sweep 会排除，通常涉及外部凭据、硬件或集成限制
- 考点：audio-visual / hard / tags: speaker-diarization, audio, video。任务说明：Perform diarization on `root/input.mp4` and generate 3 files - `/root/diarization.rttm` for diarization output, - `/root/subtitles.ass` for transcript from speakers. Use speaker labels in the format of `SPEAKER_00:transcripts`, - `/root/report.json` to include steps, commands, libraries, and tools that you succesfully used.
- 关联 skills：`automatic-speech-recognition`, `multimodal-fusion`, `speaker-clustering`, `voice-activity-detection`
- Docker 资源/网络配置：`cpus=2; memory_mb=16384; storage_mb=10240; allow_internet=True; build_timeout_sec=900.0`
- 当前 Docker 预装：
  - `FROM ubuntu:24.04`
  - `RUN apt-get update && apt-get install -y \ software-properties-common curl git build-essential ffmpeg sox libsndfile1 \ && add-apt-repository ppa:deadsnakes/ppa -y \ && apt-get update && apt-get install -y \ python3.11 python3.11-venv python3.11-dev \ && rm -rf /var/lib/apt/lists/*`
  - `RUN pip install --no-cache-dir -U pip "setuptools<81" wheel`
  - `RUN pip install --no-cache-dir \ --index-url https://download.pytorch.org/whl/cpu \ --extra-index-url https://pypi.org/simple \ torch==2.6.0+cpu \ torchaudio==2.6.0+cpu`
  - `RUN pip install --no-cache-dir \ --extra-index-url https://download.pytorch.org/whl/cpu \ numpy==1.26.4 \ scipy==1.13.1 \ pandas==2.2.2 \ soundfile==0.12.1 \ typing_extensions==4.12.2 \ pyannote.core==5.0.0 \ pyannote.metrics==3.2.1 \ speechbrain==1.1.0 \ openai-whisper==20250625 \ opencv-python-headless==4.10.0.84 \ silero-vad==6.2.0 \ huggingface_hub==0.27.1`
- 测试阶段依赖：
  - apt：`curl`, `python3`
  - Python/uvx/pip：`pyannote.metrics==3.2.1`, `pytest-json-ctrf==0.3.5`, `pytest==8.4.1`, `typing_extensions==4.15.0`
  - `test_outputs.py` 第三方 imports：`pyannote`
  - 关键测试命令：
    - `apt-get install -y curl python3`
    - `curl -LsSf https://astral.sh/uv/0.9.7/install.sh | sh`
    - `uvx \`
    - `--with pytest==8.4.1 \`
    - `--with pytest-json-ctrf==0.3.5 \`
    - `pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA -v`
    - `cd /tests && uvx --with pyannote.metrics==3.2.1 --with pytest==8.4.1 --with typing_extensions==4.15.0 python3 << 'PYTHON_EOF'`
- 如果要构建镜像时预安装，建议修改：
  - 将测试脚本里的 apt 依赖前移到 Dockerfile：`RUN apt-get update && apt-get install -y --no-install-recommends curl python3 && rm -rf /var/lib/apt/lists/*`。
  - 将 uv 安装前移到 Dockerfile，推荐 `COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/`，然后删除 `test.sh` 中 curl 安装 uv 的步骤。
  - 将 verifier Python 依赖前移到 Dockerfile：`RUN pip install --no-cache-dir pyannote.metrics==3.2.1 pytest-json-ctrf==0.3.5 pytest==8.4.1 typing_extensions==4.15.0`；如果基础镜像使用系统 Python，可按现有风格加 `--break-system-packages`。
