"""
统一参数字典 - 核心参数定义

本模块定义所有与《PCB工厂冷量需求仿真与控制系统 — 统一参数字典》对齐的枚举和常量。
所有代码实现必须严格遵循此模块中的定义。
"""

from enum import Enum
from typing import Dict, List, Tuple


class ProductCategory(str, Enum):
    """PCB产品类别"""
    NORMAL_PCB = "NORMAL_PCB"
    HDI = "HDI"
    HF_HS = "HF_HS"  # 高频高速
    IC_SUBSTRATE = "IC_SUBSTRATE"
    THICK_CU = "THICK_CU"
    METAL_CERAMIC = "METAL_CERAMIC"
    EMBEDDED = "EMBEDDED"
    RIGID_FLEX = "RIGID_FLEX"


class CleanlinessClass(str, Enum):
    """洁净度等级"""
    CLASS_100 = "CLASS_100"
    CLASS_1000 = "CLASS_1000"
    CLASS_10000 = "CLASS_10000"
    CLASS_100000 = "CLASS_100000"
    ORDINARY = "ORDINARY"


class ProductionContinuity(str, Enum):
    """生产连续性"""
    CONTINUOUS = "CONTINUOUS"
    INTERMITTENT = "INTERMITTENT"


class EnclosureType(str, Enum):
    """四周围蔽类型"""
    SEALED = "SEALED"
    SEMI_SEALED = "SEMI_SEALED"
    OPEN = "OPEN"


class ExteriorWallOrientation(str, Enum):
    """主要外墙朝向"""
    NORTH = "NORTH"
    SOUTH = "SOUTH"
    EAST = "EAST"
    WEST = "WEST"
    MULTIPLE = "MULTIPLE"


class CoolingSourceType(str, Enum):
    """冷源类型"""
    CHILLED_WATER = "CHILLED_WATER"  # 冰水/冷冻水
    COOL_AIR = "COOL_AIR"  # 冷气/低温空气
    DRY_AIR = "DRY_AIR"  # 干燥空气
    CONSTANT_TH_ENV = "CONSTANT_TH_ENV"  # 恒温恒湿环境


class CoolingSupplyMethod(str, Enum):
    """冷量供给方式"""
    CENTRALIZED = "CENTRALIZED"
    INDIVIDUAL = "INDIVIDUAL"


class DataSource(str, Enum):
    """数据来源"""
    MANUAL_INPUT = "MANUAL_INPUT"
    LLM_EXTRACTED = "LLM_EXTRACTED"
    DOC_IMPORTED = "DOC_IMPORTED"
    SYSTEM_CALCULATED = "SYSTEM_CALCULATED"


class ValidationStatus(str, Enum):
    """验证状态"""
    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    CALIBRATED = "CALIBRATED"


class ModelVersionStatus(str, Enum):
    """模型版本状态"""
    DRAFT = "DRAFT"
    VALIDATING = "VALIDATING"
    PENDING_REVIEW = "PENDING_REVIEW"
    PUBLISHED = "PUBLISHED"
    REJECTED = "REJECTED"
    DEPRECATED = "DEPRECATED"
    ARCHIVED = "ARCHIVED"


# 9大动态因子配置（与《上下边界手册》严格对齐）
DYNAMIC_FACTOR_CONFIG: Dict[str, Dict[str, float]] = {
    "G": {
        "name": "geographic_coeff",
        "description": "地理位置系数",
        "min": 1.00,
        "max": 1.30,
        "note": "高纬沿海→低，低纬高海拔内陆→高"
    },
    "C": {
        "name": "climate_coeff",
        "description": "气候/季节系数",
        "min": 1.05,  # 冬季
        "max": 1.25,  # 夏季
        "note": "与季节温湿度波动相关"
    },
    "S": {
        "name": "solar_coeff",
        "description": "日照/太阳辐射系数",
        "min": 1.00,  # 夜间/阴
        "max": 1.35,  # 晴天正午
        "note": "与日照时长、云量相关"
    },
    "W": {
        "name": "weather_coeff",
        "description": "天气状况系数（侧重降雨）",
        "min": 0.85,  # 雨天
        "max": 1.00,  # 阴天
        "note": "雨天除湿负荷增加"
    },
    "O": {
        "name": "orientation_coeff",
        "description": "外墙朝向系数",
        "min": 1.00,  # 北向
        "max": 1.25,  # 南/西向
        "note": "影响太阳辐射得热"
    },
    "L": {
        "name": "load_rate_coeff",
        "description": "生产负荷率系数",
        "min": 1.05,  # 30%负荷
        "max": 1.12,  # 100%负荷
        "note": "与工序特性相关"
    },
    "A": {
        "name": "air_change_coeff",
        "description": "换气次数系数",
        "min": 1.00,  # 低换气
        "max": 1.12,  # 高换气
        "note": "与洁净度等级正相关"
    },
    "E": {
        "name": "equipment_status_coeff",
        "description": "设备运行状态系数",
        "min": 1.20,  # 待机
        "max": 1.50,  # 正常运行
        "note": "正常运行散热量最大"
    },
    "COP": {
        "name": "cop_coeff",
        "description": "冷源能效系数",
        "min": 0.85,  # 低能效（上界使用）
        "max": 0.95,  # 高能效（下界使用）
        "note": "能效越低，所需冷源功率越大。注意：COP反向取值！"
    }
}

# 动态因子代号列表（顺序重要，用于计算）
FACTOR_CODES: List[str] = ["G", "C", "S", "W", "O", "L", "A", "E", "COP"]

# 静态模型常量
STATIC_MODEL_CONSTANTS = {
    "personnel_heat_per_person": 0.1,  # kW/人
    "equipment_heat_factor": 1.0,  # 设备散热全转冷负荷
    "lighting_heat_factor": 0.9,  # 照明散热系数
}

# 工程设计冗余系数
DESIGN_REDUNDANCY = {
    "min_factor": 1.05,  # 最小冗余系数
    "max_factor": 1.15,  # 最大冗余系数
}

# 全厂非生产区域默认比例
DEFAULT_NON_PRODUCTION_RATIO = 0.12

# 误差预算（按阶段）
ERROR_BUDGET = {
    "phase_1_static": 0.05,  # ±5%
    "phase_2_dynamic": 0.08,  # ±8%
    "phase_3_aggregate": 0.03,  # ±3%
    "phase_4_simulation": 0.10,  # ±10%
    "phase_5_control": 0.05,  # ±5%
}

# 模型版本管理
VERSION_CONFIG = {
    "deprecated_after_days": 30,  # 发布后30天废弃
    "calibration_threshold": 0.10,  # 精度漂移阈值 ±10%
}

# 品类扩展规则（缺失品类推导）
CATEGORY_DERIVATION_RULES = {
    ProductCategory.RIGID_FLEX: {
        "base_category": ProductCategory.HDI,
        "process_adjustments": {
            "层压": {"base_cooling_multiplier": 1.15, "note": "刚挠结合需多次压合"},
            "钻孔": {"base_cooling_multiplier": 1.10, "note": "激光钻孔+机械钻孔"},
        },
        "new_processes": ["挠性板蚀刻", "覆盖膜贴合"]
    },
    ProductCategory.EMBEDDED: {
        "base_category": ProductCategory.IC_SUBSTRATE,
        "process_adjustments": {
            "曝光": {"base_cooling_multiplier": 1.20, "note": "嵌入式元件对位精度更高"},
        },
        "new_processes": ["元件嵌入", "填充树脂固化"]
    }
}
