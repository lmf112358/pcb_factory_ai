# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **PCB factory cooling load simulation and control system** (PCB工厂冷量需求仿真与控制系统). It is currently in the **pre-implementation documentation phase**—the repository contains technical architecture documents, parameter dictionaries, and PRDs, but no source code yet.

The system simulates hourly cooling demand for PCB manufacturing factories across 7 product categories, with the goal of optimizing energy consumption by ≥15% through dynamic load forecasting and closed-loop control.

## Repository Structure

```
技术文档/
├── 1-底层工艺与参数基础/          # Process foundations & base parameters
│   ├── 高价值PCB产品冷量消耗工序梳理文档.docx
│   ├── 高价值PCB各工序冷源参数及能耗占比表.docx
│   └── PCB工艺流程与环境要求.pdf
├── 2-硬件约束与设备选型/          # Equipment constraints & selection
│   └── PCB工厂冷源设备选型约束文档.docx
├── 3-静态基准数据采集/            # Static baseline data collection
│   └── PCB企业冷源消耗静态模型调研问卷体系.docx
├── 4-动态变化与核算规则/          # Dynamic factors & calculation rules
│   ├── PCB工厂冷量消耗动态影响因子研究汇总.docx
│   └── 面向不同类别PCB产品工厂的小时级冷量消耗上下边界手册.docx
├── 5-软件仿真与系统开发/          # Software PRD & development plan
│   └── PCB工厂冷量需求仿真与控制系统开发PRD文档.docx
├── PCB工厂冷量仿真系统-完整可执行技术架构方案.md    # Master architecture doc
└── PCB工厂冷量需求仿真与控制系统 — 统一参数字典.md   # Unified parameter dictionary
```

## Key Documents

| Document | Purpose |
|----------|---------|
| `PCB工厂冷量仿真系统-完整可执行技术架构方案.md` | Master technical architecture: 5-phase roadmap, system architecture, core formulas, Kafka topic design, deployment plan |
| `PCB工厂冷量需求仿真与控制系统 — 统一参数字典.md` | **Single source of truth** for all parameters, formulas, and data schemas. All code must strictly follow definitions here |
| `5-软件仿真与系统开发/PCB工厂冷量需求仿真与控制系统开发PRD文档.docx` | Detailed PRD with phase-by-phase deliverables and acceptance criteria |

## Core Architecture (From Architecture Doc)

The planned system has 4 layers:
- **Presentation**: NL dialog (LLM-driven), 3D visualization (Three.js), monitoring dashboard, reports
- **Application**: NL Service, Model Management Service, Simulation Engine (batch + realtime), Optimization Service
- **Data Flow**: Kafka event bus, TDengine/InfluxDB (time-series), PostgreSQL+TimescaleDB (relational)
- **Edge Layer**: Weather gateway, SCADA/MES gateway (OPC UA), PLC gateway (Modbus TCP)

### Planned Tech Stack
- **Backend**: Python FastAPI, Go Gin (config service), Apache Spark 3.5, Google OR-Tools
- **Frontend**: React 18 + TypeScript, Three.js, ECharts
- **Data**: PostgreSQL 16 + TimescaleDB, TDengine 3.0, Redis 7 Cluster, Apache Kafka 3.6
- **Edge**: ARM Linux gateway, pymodbus, opcua-client
- **AI**: Claude API / OpenAI GPT-4 for NL extraction (target: ≥95% accuracy)

## Critical Formulas (Must Implement Exactly)

All formulas are defined in the **统一参数字典**. Key ones:

**Static cooling load**:
```
static_cooling_load_normal = area × base_cooling_load_per_sqm
                           + num_personnel × 0.1
                           + total_equipment_heat_power
                           + total_lighting_power × 0.9
```

**Dynamic K-factor (strict multiplication)**:
```
K = G × C × S × W × O × L × A × E × COP

Lower bound: all factors at min, COP at max (0.95) — high efficiency = low consumption
Upper bound: all factors at max, COP at min (0.85) — low efficiency = high consumption
```

**Hourly demand**:
```
hourly_cooling_demand = static_cooling_load_normal × K_current
```

**Design boundaries**:
```
Qmin_design = dynamic_cooling_lower_bound × 1.05
Qmax_design = dynamic_cooling_upper_bound × 1.15
```

**Factory total (with non-production deduction)**:
```
factory_demand = sum(all production line demands) × (1 - factory_non_production_ratio)
# default non_production_ratio = 0.12
```

## 5-Phase Implementation Roadmap

| Phase | Duration | Focus | Error Budget |
|-------|----------|-------|-------------|
| Phase 1 | 6 weeks | Static model + object hierarchy + LLM/NL module | ≤±5% |
| Phase 2 | 6 weeks | 9 dynamic factors + K-factor engine + bounds | ≤±8% |
| Phase 3 | 4 weeks | Factory-level aggregation + equipment selection | ≤±3% |
| Phase 4 | 8 weeks | 8760h simulation platform + 3D visualization | ≤±10% |
| Phase 5 | 6 weeks | PLC integration + closed-loop control | ≤±5% |

## Key Business Rules

1. **Parameter dictionary is the single source of truth**. Any conflicts between documents are resolved in favor of the 统一参数字典.
2. **K-factor uses strict multiplication**, not addition. This is a critical correctness requirement.
3. **COP is inversely related to consumption**: higher COP (0.95) → lower coefficient → less cooling needed. Lower COP (0.85) → higher coefficient → more cooling needed.
4. **Dynamic demand is clamped to static bounds**: `demand = max(Qmin_static, min(demand, Qmax_static))`
5. **7 supported PCB categories**: NORMAL_PCB, HDI, HF_HS, IC_SUBSTRATE, THICK_CU, METAL_CERAMIC, EMBEDDED, RIGID_FLEX
6. **2 categories (RIGID_FLEX, EMBEDDED) lack complete data** — use derivation from base categories (HDI and IC_SUBSTRATE respectively) with process adjustments.

## Reading .docx Files

Most source documents are in `.docx` format. To read them, use pandoc (if installed at `"D:\Program Files\Pandoc\pandoc.exe"`) or python-docx:

```bash
# Using pandoc (Windows path from settings.local.json)
"D:\Program Files\Pandoc\pandoc.exe" -f docx -t markdown --wrap=none -o output.md "input.docx"

# Using Python
python -c "import docx; doc = docx.Document('input.docx'); [print(p.text) for p in doc.paragraphs]"
```

The `.claude/settings.local.json` has pre-configured permissions for pandoc commands on all major documents.

## When Implementing Code

- Follow the planned repository structure from the architecture doc (see Section 11.1)
- Use **SymPy** for formula execution engine to ensure formulas are auditable and versionable
- Implement **model version locking** for simulation tasks (prevent upstream changes from affecting running simulations)
- Design for **dual-mode operation**: batch simulation (Spark, 8760h ≤2h) and real-time optimization (in-memory, ≤2s)
- All Kafka topics, event schemas, and database schemas are defined in the architecture document

## Risk Areas to Watch

From the architecture doc risk register:
- **R01**: K-factor implemented as addition instead of multiplication
- **R02**: COP direction reversed (taking min instead of max for lower bound)
- **R08**: Inconsistencies between documents — always resolve using the 统一参数字典
