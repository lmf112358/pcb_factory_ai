"""
核心计算公式引擎

本模块实现PCB工厂冷量仿真的所有核心计算公式。
所有公式严格对齐《PCB工厂冷量需求仿真与控制系统 — 统一参数字典》。

关键约束：
1. K因子必须严格乘法叠加（非加法）
2. COP反向取值：高能效=低系数，低能效=高系数
3. 动态耗冷量必须截断在静态边界内
"""

import math
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

from ..schemas.parameters import (
    DYNAMIC_FACTOR_CONFIG,
    FACTOR_CODES,
    STATIC_MODEL_CONSTANTS,
    DESIGN_REDUNDANCY,
    DEFAULT_NON_PRODUCTION_RATIO,
)
from ..schemas.cooling import (
    Process,
    StaticResult,
    DynamicFactors,
    DynamicResult,
    DesignBoundaries,
    FactoryDemand,
    WorkshopDemand,
    LineDemand,
)


# ==================== 静态模型计算 ====================

def calculate_static_cooling_load(process: Process) -> StaticResult:
    """
    计算静态耗冷量

    公式（严格对齐统一参数字典）：
    static_cooling_load_normal = area × base_cooling_load_per_sqm
                               + num_personnel × 0.1
                               + total_equipment_heat_power
                               + total_lighting_power × 0.9

    Args:
        process: 工序实体

    Returns:
        StaticResult: 静态计算结果
    """
    # 基础冷负荷
    base_load = process.area * process.base_cooling_load_per_sqm

    # 人员散热冷负荷 (kW)
    personnel_load = process.num_personnel * STATIC_MODEL_CONSTANTS["personnel_heat_per_person"]

    # 设备散热冷负荷 (kW)
    equipment_load = process.total_equipment_heat_power * STATIC_MODEL_CONSTANTS["equipment_heat_factor"]

    # 照明散热冷负荷 (kW)
    lighting_load = process.total_lighting_power * STATIC_MODEL_CONSTANTS["lighting_heat_factor"]

    # 正常工况静态耗冷量
    static_cooling_load_normal = base_load + personnel_load + equipment_load + lighting_load

    # 计算最小/最大静态耗冷量（简化版）
    # 实际应根据min_working_capacity和max_capacity计算
    min_static_cooling_load = _calculate_min_static_load(process)
    max_static_cooling_load = _calculate_max_static_load(process)

    return StaticResult(
        process_id=process.process_id,
        base_load=round(base_load, 1),
        personnel_load=round(personnel_load, 1),
        equipment_load=round(equipment_load, 1),
        lighting_load=round(lighting_load, 1),
        static_cooling_load_normal=round(static_cooling_load_normal, 1),
        min_static_cooling_load=round(min_static_cooling_load, 1) if min_static_cooling_load else None,
        max_static_cooling_load=round(max_static_cooling_load, 1) if max_static_cooling_load else None,
    )


def _calculate_min_static_load(process: Process) -> Optional[float]:
    """计算最小静态耗冷量"""
    if process.min_working_capacity is None:
        # 默认按50%产能计算
        ratio = 0.5
    else:
        ratio = process.min_working_capacity / process.max_capacity if process.max_capacity else 0.5

    base = process.area * process.base_cooling_load_per_sqm * ratio
    personnel = process.num_personnel * STATIC_MODEL_CONSTANTS["personnel_heat_per_person"] * ratio
    equipment = process.total_equipment_heat_power * 0.5  # 待机状态
    lighting = process.total_lighting_power * STATIC_MODEL_CONSTANTS["lighting_heat_factor"] * ratio

    return base + personnel + equipment + lighting


def _calculate_max_static_load(process: Process) -> Optional[float]:
    """计算最大静态耗冷量"""
    # 按100%产能 + 极端条件计算
    base = process.area * process.base_cooling_load_per_sqm * 1.1  # 10%余量
    personnel = process.num_personnel * STATIC_MODEL_CONSTANTS["personnel_heat_per_person"] * 1.2
    equipment = process.total_equipment_heat_power * 1.2  # 满负荷
    lighting = process.total_lighting_power * STATIC_MODEL_CONSTANTS["lighting_heat_factor"] * 1.1

    return base + personnel + equipment + lighting


# ==================== K因子计算 ====================

def calculate_k_factor(factors: Dict[str, float], bound: Optional[str] = None) -> float:
    """
    计算动态因子叠加系数K

    公式（严格乘法叠加）：
    K = G × C × S × W × O × L × A × E × COP

    Args:
        factors: 因子值字典，键为因子代号(G, C, S, W, O, L, A, E, COP)
        bound: 边界类型 ('lower' | 'upper' | None)
               lower: 所有因子取最小值，COP取最大值(0.95)
               upper: 所有因子取最大值，COP取最小值(0.85)

    Returns:
        float: K因子值

    Raises:
        ValueError: 因子值超出范围或缺少必需因子
    """
    if bound == "lower":
        return _calculate_k_lower_bound()
    elif bound == "upper":
        return _calculate_k_upper_bound()

    # 计算当前K值
    k = 1.0
    for code in FACTOR_CODES:
        if code not in factors:
            raise ValueError(f"缺少必需因子: {code}")

        value = factors[code]
        config = DYNAMIC_FACTOR_CONFIG[code]

        # 校验取值范围
        if not (config["min"] <= value <= config["max"]):
            raise ValueError(
                f"因子 {code} 值 {value} 超出范围 [{config['min']}, {config['max']}]"
            )

        k *= value

    return round(k, 4)


def _calculate_k_lower_bound() -> float:
    """计算K下界（所有因子取最小值，COP取最大值）"""
    k = 1.0
    for code in FACTOR_CODES:
        config = DYNAMIC_FACTOR_CONFIG[code]
        if code == "COP":
            # COP反向：下界取最大值（高能效=低消耗）
            value = config["max"]
        else:
            value = config["min"]
        k *= value
    return round(k, 4)


def _calculate_k_upper_bound() -> float:
    """计算K上界（所有因子取最大值，COP取最小值）"""
    k = 1.0
    for code in FACTOR_CODES:
        config = DYNAMIC_FACTOR_CONFIG[code]
        if code == "COP":
            # COP反向：上界取最小值（低能效=高消耗）
            value = config["min"]
        else:
            value = config["max"]
        k *= value
    return round(k, 4)


def calculate_hourly_demand(
    static_load: float,
    k: float,
    qmin_static: Optional[float] = None,
    qmax_static: Optional[float] = None,
) -> float:
    """
    计算小时级动态冷量需求

    公式：
    hourly_cooling_demand = static_cooling_load_normal × K_current

    Args:
        static_load: 正常工况静态耗冷量
        k: K因子值
        qmin_static: 静态最小耗冷量（用于截断）
        qmax_static: 静态最大耗冷量（用于截断）

    Returns:
        float: 小时级动态冷量需求(kW)
    """
    demand = static_load * k

    # 截断到静态边界
    if qmin_static is not None and qmax_static is not None:
        demand = clamp_demand(demand, qmin_static, qmax_static)

    return round(demand, 2)


def clamp_demand(
    demand: float,
    qmin_static: float,
    qmax_static: float,
    bound_type: str = "current",
) -> float:
    """
    边界截断机制

    规则：
    1. 动态耗冷量 ≥ 静态最小耗冷量
    2. 动态耗冷量 ≤ 静态最大耗冷量

    Args:
        demand: 计算出的动态耗冷量
        qmin_static: 静态最小耗冷量
        qmax_static: 静态最大耗冷量
        bound_type: 边界类型 ('lower' | 'upper' | 'current')

    Returns:
        float: 截断后的耗冷量
    """
    if bound_type == "lower":
        # 下界不能超过静态最小值
        return min(demand, qmin_static)
    elif bound_type == "upper":
        # 上界不能低于静态最大值
        return max(demand, qmax_static)
    else:
        # 当前值截断在静态区间内
        return max(qmin_static, min(demand, qmax_static))


# ==================== 工程设计边界 ====================

def calculate_design_boundaries(
    dynamic_lower: float,
    dynamic_upper: float,
) -> DesignBoundaries:
    """
    计算工程设计边界

    公式：
    Qmin_design = dynamic_lower × 1.05
    Qmax_design = dynamic_upper × 1.15

    Args:
        dynamic_lower: 动态耗冷下限
        dynamic_upper: 动态耗冷上限

    Returns:
        DesignBoundaries: 工程设计边界
    """
    qmin_design = dynamic_lower * DESIGN_REDUNDANCY["min_factor"]
    qmax_design = dynamic_upper * DESIGN_REDUNDANCY["max_factor"]

    return DesignBoundaries(
        dynamic_lower_bound=round(dynamic_lower, 2),
        dynamic_upper_bound=round(dynamic_upper, 2),
        qmin_design=round(qmin_design, 2),
        qmax_design=round(qmax_design, 2),
    )


# ==================== 全厂汇总 ====================

def aggregate_factory_demands(
    processes: List[Process],
    process_demands: Dict[str, float],
    non_production_ratio: float = DEFAULT_NON_PRODUCTION_RATIO,
) -> FactoryDemand:
    """
    全厂冷量需求汇总

    公式：
    factory_demand = sum(all production line demands) × (1 - non_production_ratio)

    Args:
        processes: 工序列表
        process_demands: 工序耗冷量字典 {process_id: demand}
        non_production_ratio: 非生产区域占比

    Returns:
        FactoryDemand: 全厂需求汇总
    """
    # 工序→车间汇总
    workshop_demands: Dict[str, WorkshopDemand] = {}
    for process in processes:
        workshop_id = process.workshop_id
        demand = process_demands.get(process.process_id, 0.0)

        if workshop_id not in workshop_demands:
            workshop_demands[workshop_id] = WorkshopDemand(
                workshop_id=workshop_id,
                workshop_name=process.workshop_id,  # 实际应从数据库获取名称
                process_demands={},
                total_demand=0.0,
            )

        workshop_demands[workshop_id].process_demands[process.process_id] = demand
        workshop_demands[workshop_id].total_demand += demand

    # 车间→产线汇总（简化版，实际需要产线-车间关联）
    line_demands: Dict[str, LineDemand] = {}
    for process in processes:
        line_id = process.production_line_id
        workshop_id = process.workshop_id
        demand = process_demands.get(process.process_id, 0.0)

        if line_id not in line_demands:
            line_demands[line_id] = LineDemand(
                production_line_id=line_id,
                line_name=line_id,  # 实际应从数据库获取名称
                workshop_demands={},
                total_demand=0.0,
            )

        if workshop_id in workshop_demands:
            line_demands[line_id].workshop_demands[workshop_id] = workshop_demands[workshop_id]
        line_demands[line_id].total_demand += demand

    # 全厂汇总
    total_production_demand = sum(process_demands.values())
    total_demand = total_production_demand * (1 - non_production_ratio)

    # 计算工程设计边界
    design = calculate_design_boundaries(total_demand * 0.8, total_demand * 1.2)

    return FactoryDemand(
        factory_id=processes[0].factory_id if processes else "",
        factory_name="",  # 实际应从数据库获取
        process_demands=process_demands,
        workshop_demands=workshop_demands,
        line_demands=line_demands,
        total_production_demand=round(total_production_demand, 2),
        non_production_ratio=non_production_ratio,
        total_demand=round(total_demand, 2),
        qmin_design=round(design.qmin_design, 2),
        qmax_design=round(design.qmax_design, 2),
    )


# ==================== 类封装（用于更复杂的场景） ====================

class StaticModelEngine:
    """静态模型计算引擎"""

    def calculate(self, process: Process) -> StaticResult:
        """计算静态耗冷量"""
        return calculate_static_cooling_load(process)

    def validate(self, result: StaticResult, expected_q: float) -> bool:
        """验证计算结果是否在误差范围内"""
        if expected_q <= 0:
            return True

        error = abs(result.static_cooling_load_normal - expected_q) / expected_q
        result.expected_q = expected_q
        result.error_rate = error

        # 第一阶段误差预算: ±5%
        return error <= 0.05


class KFactorEngine:
    """K因子计算引擎"""

    FACTORS = FACTOR_CODES

    def calculate_k(self, factor_values: Dict[str, float], bound: Optional[str] = None) -> float:
        """
        计算K因子

        Args:
            factor_values: 因子值字典
            bound: 'lower' | 'upper' | None
        """
        return calculate_k_factor(factor_values, bound)

    def calculate_demand(
        self,
        static_load: float,
        k: float,
        qmin_static: Optional[float] = None,
        qmax_static: Optional[float] = None,
    ) -> float:
        """计算动态耗冷量"""
        return calculate_hourly_demand(static_load, k, qmin_static, qmax_static)

    def get_factor_bounds(self, code: str) -> Tuple[float, float]:
        """获取因子的取值范围"""
        config = DYNAMIC_FACTOR_CONFIG[code]
        return config["min"], config["max"]

    def validate_factors(self, factors: Dict[str, float]) -> List[str]:
        """验证因子值是否都在有效范围内"""
        errors = []
        for code in self.FACTORS:
            if code not in factors:
                errors.append(f"缺少因子: {code}")
                continue

            value = factors[code]
            min_val, max_val = self.get_factor_bounds(code)
            if not (min_val <= value <= max_val):
                errors.append(
                    f"因子 {code} 值 {value} 超出范围 [{min_val}, {max_val}]"
                )

        return errors
