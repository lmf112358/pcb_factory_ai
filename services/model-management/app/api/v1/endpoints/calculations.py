"""
计算引擎API

提供静态模型计算、动态模型计算、全厂汇总等核心计算接口。
"""

from typing import Dict, List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

# 导入核心计算引擎
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../../../.."))

from shared.schemas.cooling import Process, DynamicFactors
from shared.utils.formulas import (
    calculate_static_cooling_load,
    calculate_k_factor,
    calculate_hourly_demand,
    calculate_design_boundaries,
    aggregate_factory_demands,
    clamp_demand,
)

router = APIRouter()


class StaticCalculationRequest(BaseModel):
    """静态计算请求"""
    process_id: str
    area: float = Field(..., gt=0, description="空间面积(㎡)")
    base_cooling_load_per_sqm: float = Field(..., gt=0, description="单位面积基准冷量(kW/㎡)")
    num_personnel: int = Field(default=0, ge=0, description="人员数量")
    total_lighting_power: float = Field(default=0.0, ge=0, description="照明总功率(kW)")
    total_equipment_heat_power: float = Field(default=0.0, ge=0, description="设备散热功率(kW)")


class StaticCalculationResponse(BaseModel):
    """静态计算响应"""
    process_id: str
    base_load: float
    personnel_load: float
    equipment_load: float
    lighting_load: float
    static_cooling_load_normal: float
    min_static_cooling_load: Optional[float]
    max_static_cooling_load: Optional[float]


class DynamicCalculationRequest(BaseModel):
    """动态计算请求"""
    process_id: str
    static_cooling_load_normal: float
    factors: DynamicFactors
    qmin_static: Optional[float] = None
    qmax_static: Optional[float] = None


class DynamicCalculationResponse(BaseModel):
    """动态计算响应"""
    process_id: str
    k_factor: float
    hourly_cooling_demand: float
    dynamic_cooling_lower_bound: Optional[float]
    dynamic_cooling_upper_bound: Optional[float]
    is_clamped: bool


class FactoryAggregationRequest(BaseModel):
    """全厂汇总请求"""
    factory_id: str
    process_demands: Dict[str, float] = Field(..., description="工序耗冷量字典 {process_id: demand}")
    non_production_ratio: float = Field(default=0.12, ge=0.0, le=1.0)


@router.post("/static", response_model=StaticCalculationResponse)
async def calculate_static(request: StaticCalculationRequest):
    """
    执行静态耗冷量计算

    公式：static_cooling_load = area × base + personnel × 0.1 + equipment + lighting × 0.9
    """
    # 构造Process对象（简化版）
    process = Process(
        process_id=request.process_id,
        workshop_id="",
        production_line_id="",
        factory_id="",
        process_name="",
        product_category="NORMAL_PCB",
        area=request.area,
        height=3.0,
        base_cooling_load_per_sqm=request.base_cooling_load_per_sqm,
        temp_standard=22.0,
        temp_precision=0.5,
        humidity_standard=50.0,
        humidity_precision=5.0,
        cleanliness_class="CLASS_10000",
        production_continuity="CONTINUOUS",
        enclosure_type="SEALED",
        exterior_wall_orientation="NORTH",
        num_personnel=request.num_personnel,
        total_lighting_power=request.total_lighting_power,
        total_equipment_heat_power=request.total_equipment_heat_power,
    )

    result = calculate_static_cooling_load(process)

    return StaticCalculationResponse(
        process_id=result.process_id,
        base_load=result.base_load,
        personnel_load=result.personnel_load,
        equipment_load=result.equipment_load,
        lighting_load=result.lighting_load,
        static_cooling_load_normal=result.static_cooling_load_normal,
        min_static_cooling_load=result.min_static_cooling_load,
        max_static_cooling_load=result.max_static_cooling_load,
    )


@router.post("/dynamic", response_model=DynamicCalculationResponse)
async def calculate_dynamic(request: DynamicCalculationRequest):
    """
    执行动态耗冷量计算

    公式：hourly_cooling_demand = static_cooling_load_normal × K_current
    K = G × C × S × W × O × L × A × E × COP
    """
    # 构建因子字典
    factor_dict = request.factors.dict()

    # 计算K因子
    k = calculate_k_factor(factor_dict)

    # 计算小时级需求
    demand = calculate_hourly_demand(
        static_load=request.static_cooling_load_normal,
        k=k,
        qmin_static=request.qmin_static,
        qmax_static=request.qmax_static,
    )

    # 判断是否被截断
    is_clamped = False
    if request.qmin_static and request.qmax_static:
        raw_demand = request.static_cooling_load_normal * k
        is_clamped = raw_demand < request.qmin_static or raw_demand > request.qmax_static

    # 计算上下界
    k_lower = calculate_k_factor({}, bound="lower")
    k_upper = calculate_k_factor({}, bound="upper")

    lower_bound = None
    upper_bound = None
    if request.qmin_static and request.qmax_static:
        lower_bound = calculate_hourly_demand(
            request.static_cooling_load_normal, k_lower,
            request.qmin_static, request.qmax_static
        )
        upper_bound = calculate_hourly_demand(
            request.static_cooling_load_normal, k_upper,
            request.qmin_static, request.qmax_static
        )

    return DynamicCalculationResponse(
        process_id=request.process_id,
        k_factor=k,
        hourly_cooling_demand=demand,
        dynamic_cooling_lower_bound=lower_bound,
        dynamic_cooling_upper_bound=upper_bound,
        is_clamped=is_clamped,
    )


@router.post("/k-factor")
async def calculate_k_factor_endpoint(factors: DynamicFactors):
    """
    单独计算K因子

    严格乘法叠加：K = G × C × S × W × O × L × A × E × COP
    """
    factor_dict = factors.dict()
    k = calculate_k_factor(factor_dict)

    # 计算上下界
    k_lower = calculate_k_factor({}, bound="lower")
    k_upper = calculate_k_factor({}, bound="upper")

    return {
        "k_current": k,
        "k_lower_bound": k_lower,
        "k_upper_bound": k_upper,
        "factors": factor_dict,
    }


@router.post("/design-boundaries")
async def calculate_design_boundaries_endpoint(
    dynamic_lower: float,
    dynamic_upper: float,
):
    """
    计算工程设计边界

    Qmin_design = dynamic_lower × 1.05
    Qmax_design = dynamic_upper × 1.15
    """
    result = calculate_design_boundaries(dynamic_lower, dynamic_upper)

    return {
        "dynamic_lower_bound": result.dynamic_lower_bound,
        "dynamic_upper_bound": result.dynamic_upper_bound,
        "qmin_design": result.qmin_design,
        "qmax_design": result.qmax_design,
        "redundancy_factor_min": result.redundancy_factor_min,
        "redundancy_factor_max": result.redundancy_factor_max,
    }
