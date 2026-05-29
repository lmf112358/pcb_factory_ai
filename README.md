# PCB工厂冷量需求仿真与控制系统

PCB工厂冷量需求仿真与控制系统 — 数据驱动、精准调控的PCB工厂冷量仿真与优化控制平台。

## 系统目标

- **工序级精度**：最小耗冷单元定位到单工序，支持7大PCB品类
- **小时级粒度**：全年8760小时逐时仿真，实时动态优化响应≤2秒
- **闭环验证**：仿真策略→控制系统下发→PLC执行→运行数据反馈→精度校准
- **能耗降低目标**：相较于传统模式，整体能耗降低≥15%

## 技术栈

- **后端**: Python FastAPI, Go Gin, Apache Spark, Google OR-Tools
- **前端**: React 18 + TypeScript, Three.js, ECharts
- **数据**: PostgreSQL 16, Redis 7, Apache Kafka 3.6
- **边缘**: ARM Linux, pymodbus, opcua-client
- **AI**: Claude API / OpenAI GPT-4

## 快速开始

### 环境要求

- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- Make

### 1. 克隆仓库

```bash
git clone <repository-url>
cd pcb-cooling-simulation
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入实际的API密钥
```

### 3. 启动开发环境

使用Docker Compose启动所有服务：

```bash
make dev-build
```

或手动启动各个服务：

```bash
make dev
```

### 4. 访问服务

| 服务 | 地址 |
|------|------|
| 前端界面 | http://localhost:3000 |
| 模型管理API | http://localhost:8001/docs |
| NL交互API | http://localhost:8002/docs |
| 仿真引擎API | http://localhost:8003/docs |
| 优化调度API | http://localhost:8004/docs |
| 数据流API | http://localhost:8005/docs |
| 配置服务API | http://localhost:8006 |

## 项目结构

```
pcb-cooling-simulation/
├── services/              # 微服务
│   ├── nl-service/        # 自然语言交互服务
│   ├── model-management/  # 模型管理服务
│   ├── simulation-engine/ # 仿真核心引擎
│   │   ├── batch/         # 批量仿真(Spark)
│   │   └── realtime/      # 实时计算
│   ├── optimization/      # 优化调度服务
│   ├── data-flow/         # 数据流服务
│   └── config-service/    # 配置管理服务(Go)
├── frontend/              # 前端应用
├── shared/                # 共享代码
│   ├── schemas/           # 数据模型
│   ├── models/            # ORM模型
│   └── utils/             # 工具函数
├── edge-gateway/          # 边缘网关
├── infra/                 # 基础设施配置
├── tests/                 # 测试
├── scripts/               # 脚本
└── docs/                  # 文档
```

## 开发命令

```bash
# 启动开发环境
make dev

# 运行测试
make test

# 运行单元测试
make test-unit

# 运行集成测试
make test-integration

# 代码格式化
make format

# 代码检查
make lint

# 数据库迁移
make migrate

# 初始化数据库
make init-db

# 停止所有服务
make stop

# 清理环境
make clean
```

## 核心公式

### 静态耗冷量
```
static_cooling_load_normal = area × base_cooling_load_per_sqm
                           + num_personnel × 0.1
                           + total_equipment_heat_power
                           + total_lighting_power × 0.9
```

### 动态K因子（严格乘法叠加）
```
K = G × C × S × W × O × L × A × E × COP

下界：所有因子取最小值，COP取最大值(0.95)
上界：所有因子取最大值，COP取最小值(0.85)
```

### 小时级需求
```
hourly_cooling_demand = static_cooling_load_normal × K_current
```

## 文档

- [技术架构方案](docs/architecture/技术架构方案.md)
- [统一参数字典](docs/architecture/统一参数字典.md)
- [API文档](docs/api/)

## 许可证

[待补充]
