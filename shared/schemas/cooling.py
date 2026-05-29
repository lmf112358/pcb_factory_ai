"""
核心数据模型定义

本模块定义PCB工厂冷量仿真系统的核心Pydantic模型。
所有字段严格对齐《PCB工厂冷量需求仿真与控制系统 — 统一参数字典》。
"""

from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field, field_validator, ConfigDict

from .parameters import (
    ProductCategory,
    CleanlinessClass,
    ProductionContinuity,
    EnclosureType,
    ExteriorWallOrientation,
    CoolingSourceType,
    CoolingSupplyMethod,
    DataSource,
    ValidationStatus,
    ModelVersionStatus,
)


# ==================== 基础实体模型 ====================

class Factory(BaseModel):
    """工厂实体"""
    factory_id: str = Field(..., description="工厂唯一标识")
    name: str = Field(..., description="工厂名称")
    location: Optional[str] = Field(None, description="地理位置")
    latitude: Optional[float] = Field(None, description="纬度")
    longitude: Optional[float] = Field(None, description="经度")
    altitude: Optional[float] = Field(None, description="海拔(m)")
    factory_total_area: Optional[float] = Field(None, description="全厂生产区域总面积(㎡)")
    factory_non_production_ratio: float = Field(
        default=0.12,
        description="全厂非生产区域冷量占比",
        ge=0.10,
        le=0.15
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Workshop(BaseModel):
    """车间实体"""
    workshop_id: str = Field(..., description="车间唯一标识")
    factory_id: str = Field(..., description="所属工厂ID")
    name: str = Field(..., description="车间名称")
    area: float = Field(..., description="空间面积(㎡)", gt=0)
    height: float = Field(..., description="空间高度(m)", gt=0)
    enclosure_type: EnclosureType = Field(..., description="四周围蔽类型")
    has_insulation: bool = Field(default=False, description="是否有保温层")
    insulation_material: Optional[str] = Field(None, description="保温材料类型")
    exterior_wall_orientation: ExteriorWallOrientation = Field(..., description="主要外墙朝向")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ProductionLine(BaseModel):
    """产线实体"""
    production_line_id: str = Field(..., description="产线唯一标识")
    workshop_id: str = Field(..., description="所属车间ID")
    factory_id: str = Field(..., description="所属工厂ID")
    name: str = Field(..., description="产线名称")
    product_category: ProductCategory = Field(..., description="PCB产品类别")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Process(BaseModel):
    """
    工序实体 — 最小耗冷单元

    这是系统的核心实体，对应《统一参数字典》中的完整字段定义。
    """
    process_id: str = Field(..., description="工序唯一标识")
    production_line_id: str = Field(..., description="所属产线ID")
    workshop_id: str = Field(..., description="所属车间ID")
    factory_id: str = Field(..., description="所属工厂ID")

    # 基础信息
    process_name: str = Field(..., description="工序名称")
    product_category: ProductCategory = Field(..., description="PCB产品类别")

    # 空间与物理参数
    area: float = Field(..., description="空间面积(㎡)", gt=0)
    height: float = Field(..., description="空间高度(m)", gt=0)
    enclosure_type: EnclosureType = Field(..., description="四周围蔽类型")
    has_insulation: bool = Field(default=False, description="是否有保温层")
    insulation_material: Optional[str] = Field(None, description="保温材料类型")
    exterior_wall_orientation: ExteriorWallOrientation = Field(..., description="主要外墙朝向")

    # 环境与工艺要求参数
    temp_standard: float = Field(..., description="工艺要求的温度标准(℃)")
    temp_precision: float = Field(..., description="温度控制精度(℃)")
    humidity_standard: float = Field(..., description="工艺要求的湿度标准(%RH)")
    humidity_precision: float = Field(..., description="湿度控制精度(%RH)")
    cleanliness_class: CleanlinessClass = Field(..., description="洁净度等级")
    production_continuity: ProductionContinuity = Field(..., description="生产连续性")

    # 静态模型参数
    base_cooling_load_per_sqm: float = Field(
        ...,
        description="单位面积基准冷量(kW/㎡)",
        gt=0
    )
    num_personnel: int = Field(default=0, description="空间内固定人员数量", ge=0)
    total_lighting_power: float = Field(default=0.0, description="照明总功率(kW)", ge=0)
    num_heat_equipment: int = Field(default=0, description="发热设备总台数", ge=0)
    total_equipment_heat_power: float = Field(
        default=0.0,
        description="发热设备总散热功率(kW)",
        ge=0
    )
    cooling_source_type: List[CoolingSourceType] = Field(
        default=[],
        description="所需冷源类型"
    )
    cooling_supply_method: CoolingSupplyMethod = Field(
        default=CoolingSupplyMethod.CENTRALIZED,
        description="冷量供给方式"
    )
    max_capacity: Optional[float] = Field(None, description="最大产能", ge=0)
    min_working_capacity: Optional[float] = Field(None, description="最小工作条件下的产能", ge=0)

    # 系统管理与质量参数
    data_version: str = Field(default="1.0.0", description="参数数据版本号")
    last_update_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    data_source: DataSource = Field(default=DataSource.MANUAL_INPUT)
    validation_status: ValidationStatus = Field(default=ValidationStatus.PENDING)
    model_error_budget: Optional[float] = Field(None, description="模型允许误差预算")

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = ConfigDict(use_enum_values=True)


# ==================== 计算结果模型 ====================

class StaticResult(BaseModel):
    """静态模型计算结果"""
    process_id: str = Field(..., description="工序ID")

    # 分项计算
    base_load: float = Field(..., description="基础冷负荷(kW)")
    personnel_load: float = Field(..., description="人员散热冷负荷(kW)")
    equipment_load: float = Field(..., description="设备散热冷负荷(kW)")
    lighting_load: float = Field(..., description="照明散热冷负荷(kW)")

    # 核心输出
    static_cooling_load_normal: float = Field(..., description="正常工况静态耗冷量(kW)")
    min_static_cooling_load: Optional[float] = Field(None, description="最小静态耗冷量(kW)")
    max_static_cooling_load: Optional[float] = Field(None, description="最大静态耗冷量(kW)")

    # 校验信息
    expected_q: Optional[float] = Field(None, description="预期冷量（用于校验）")
    error_rate: Optional[float] = Field(None, description="与预期值的误差率")

    calculated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @field_validator('error_rate')
    @classmethod
    def validate_error_rate(cls, v):
        if v is not None and abs(v) > 0.05:
            raise ValueError(f"静态模型误差超过±5%: {v:.2%}")
        return v


class DynamicFactors(BaseModel):
    """动态因子值"""
    G: float = Field(..., description="地理位置系数", ge=1.00, le=1.30)
    C: float = Field(..., description="气候/季节系数", ge=1.05, le=1.25)
    S: float = Field(..., description="日照/太阳辐射系数", ge=1.00, le=1.35)
    W: float = Field(..., description="天气状况系数", ge=0.85, le=1.00)
    O: float = Field(..., description="外墙朝向系数", ge=1.00, le=1.25)
    L: float = Field(..., description="生产负荷率系数", ge=1.05, le=1.12)
    A: float = Field(..., description="换气次数系数", ge=1.00, le=1.12)
    E: float = Field(..., description="设备运行状态系数", ge=1.20, le=1.50)
    COP: float = Field(..., description="冷源能效系数", ge=0.85, le=0.95)


class DynamicResult(BaseModel):
    """动态模型计算结果"""
    process_id: str = Field(..., description="工序ID")

    # 输入
    static_cooling_load_normal: float = Field(..., description="正常工况静态耗冷量(kW)")
    factors: DynamicFactors = Field(..., description="动态因子值")

    # K因子
    k_factor: float = Field(..., description="动态因子叠加系数K")
    k_lower_bound: Optional[float] = Field(None, description="K下界")
    k_upper_bound: Optional[float] = Field(None, description="K上界")

    # 核心输出
    hourly_cooling_demand: float = Field(..., description="小时级动态冷量需求(kW)")
    dynamic_cooling_lower_bound: Optional[float] = Field(None, description="动态耗冷下限(kW)")
    dynamic_cooling_upper_bound: Optional[float] = Field(None, description="动态耗冷上限(kW)")

    # 边界校验
    qmin_static: Optional[float] = Field(None, description="静态最小耗冷量")
    qmax_static: Optional[float] = Field(None, description="静态最大耗冷量")
    is_clamped: bool = Field(default=False, description="是否被截断到静态边界")

    calculated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DesignBoundaries(BaseModel):
    """工程设计边界"""
    process_id: Optional[str] = Field(None, description="工序ID（如为汇总则为空）")

    # 动态边界
    dynamic_lower_bound: float = Field(..., description="动态耗冷下限(kW)")
    dynamic_upper_bound: float = Field(..., description="动态耗冷上限(kW)")

    # 工程设计边界（含冗余）
    qmin_design: float = Field(..., description="工程设计最小冷量供给(kW)")
    qmax_design: float = Field(..., description="工程设计最大冷量供给(kW)")

    # 冗余信息
    redundancy_factor_min: float = Field(default=1.05, description="最小冗余系数")
    redundancy_factor_max: float = Field(default=1.15, description="最大冗余系数")

    calculated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# ==================== 汇总模型 ====================

class WorkshopDemand(BaseModel):
    """车间级冷量需求"""
    workshop_id: str = Field(..., description="车间ID")
    workshop_name: str = Field(..., description="车间名称")
    process_demands: Dict[str, float] = Field(default={}, description="各工序耗冷量")
    total_demand: float = Field(..., description="车间总耗冷量(kW)")


class LineDemand(BaseModel):
    """产线级冷量需求"""
    production_line_id: str = Field(..., description="产线ID")
    line_name: str = Field(..., description="产线名称")
    workshop_demands: Dict[str, WorkshopDemand] = Field(default={})
    total_demand: float = Field(..., description="产线总耗冷量(kW)")


class FactoryDemand(BaseModel):
    """全厂冷量需求汇总"""
    factory_id: str = Field(..., description="工厂ID")
    factory_name: str = Field(..., description="工厂名称")

    # 各级汇总
    process_demands: Dict[str, float] = Field(default={}, description="工序级耗冷量")
    workshop_demands: Dict[str, WorkshopDemand] = Field(default={})
    line_demands: Dict[str, LineDemand] = Field(default={})

    # 全厂总计
    total_production_demand: float = Field(..., description="生产区域总耗冷量(kW)")
    non_production_ratio: float = Field(default=0.12, description="非生产区域占比")
    total_demand: float = Field(..., description="全厂总耗冷量(kW)")

    # 工程设计边界
    qmin_design: Optional[float] = Field(None, description="工程设计最小冷量供给(kW)")
    qmax_design: Optional[float] = Field(None, description="工程设计最大冷量供给(kW)")

    calculated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# ==================== 版本控制模型 ====================

class ModelVersion(BaseModel):
    """模型版本"""
    version_id: str = Field(..., description="版本唯一标识")
    model_type: str = Field(..., description="模型类型(static/dynamic/factor_table)")
    version_number: str = Field(..., description="版本号(语义化)")
    status: ModelVersionStatus = Field(default=ModelVersionStatus.DRAFT)

    # 锁定信息
    factory_id: Optional[str] = Field(None, description="关联工厂ID")
    locked_by: Optional[str] = Field(None, description="锁定者")
    locked_at: Optional[datetime] = Field(None, description="锁定时间")

    # 元数据
    description: Optional[str] = Field(None, description="版本说明")
    change_log: Optional[str] = Field(None, description="变更日志")
    created_by: str = Field(..., description="创建者")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    published_at: Optional[datetime] = Field(None, description="发布时间")

    model_config = ConfigDict(use_enum_values=True)


# ==================== 仿真任务模型 ====================

class SimulationTask(BaseModel):
    """仿真任务"""
    task_id: str = Field(..., description="任务唯一标识")
    factory_id: str = Field(..., description="工厂ID")
    scenario: str = Field(..., description="仿真场景")

    # 版本锁定
    locked_versions: Dict[str, str] = Field(
        default={},
        description="锁定的模型版本"
    )

    # 任务状态
    status: str = Field(default="pending", description="任务状态")
    progress: float = Field(default=0.0, description="进度(0-1)", ge=0, le=1)

    # 时间范围
    start_hour: int = Field(default=0, description="起始小时(0-8759)")
    end_hour: int = Field(default=8759, description="结束小时(0-8759)")

    # 结果
    result_file: Optional[str] = Field(None, description="结果文件路径")
    error_message: Optional[str] = Field(None, description="错误信息")

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    started_at: Optional[datetime] = Field(None)
    completed_at: Optional[datetime] = Field(None)


# ==================== API响应模型 ====================

class ApiResponse(BaseModel):
    """标准API响应"""
    code: int = Field(default=200, description="状态码")
    message: str = Field(default="success", description="状态信息")
    data: Optional[Any] = Field(None, description="响应数据")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class PaginatedResponse(ApiResponse):
    """分页响应"""
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页大小")
    pages: int = Field(..., description="总页数")
