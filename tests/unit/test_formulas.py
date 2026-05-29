"""
核心公式单元测试

测试所有公式与《统一参数字典》对齐情况。
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from shared.schemas.cooling import Process, DynamicFactors
from shared.schemas.parameters import ProductCategory, FACTOR_CODES, DYNAMIC_FACTOR_CONFIG
from shared.utils.formulas import (
    calculate_static_cooling_load,
    calculate_k_factor,
    calculate_hourly_demand,
    clamp_demand,
    calculate_design_boundaries,
    aggregate_factory_demands,
    _calculate_k_lower_bound,
    _calculate_k_upper_bound,
    StaticModelEngine,
    KFactorEngine,
)


# ==================== 静态模型测试 ====================

def _make_test_process(**kwargs) -> Process:
    """创建测试工序"""
    defaults = dict(
        process_id="test_process_001",
        production_line_id="line_001",
        workshop_id="workshop_001",
        factory_id="factory_001",
        process_name="曝光",
        product_category=ProductCategory.IC_SUBSTRATE,
        area=80.0,
        height=4.0,
        base_cooling_load_per_sqm=1.20,
        num_personnel=5,
        total_lighting_power=10.0,
        total_equipment_heat_power=20.0,
        temp_standard=22.0,
        temp_precision=0.5,
        humidity_standard=50.0,
        humidity_precision=5.0,
        cleanliness_class="CLASS_10000",
        production_continuity="CONTINUOUS",
        enclosure_type="SEALED",
        exterior_wall_orientation="NORTH",
    )
    defaults.update(kwargs)
    return Process(**defaults)


class TestStaticModel:
    """静态模型计算测试"""

    def test_normal_calculation(self):
        """测试正常工况静态耗冷量计算"""
        process = _make_test_process()
        result = calculate_static_cooling_load(process)

        # 基准冷负荷: 80 * 1.20 = 96.0
        assert result.base_load == 96.0
        # 人员散热: 5 * 0.1 = 0.5
        assert result.personnel_load == 0.5
        # 设备散热: 20 * 1.0 = 20.0
        assert result.equipment_load == 20.0
        # 照明散热: 10 * 0.9 = 9.0
        assert result.lighting_load == 9.0
        # 总计: 96.0 + 0.5 + 20.0 + 9.0 = 125.5
        assert result.static_cooling_load_normal == 125.5

    def test_minimal_values(self):
        """测试最小参数值"""
        process = _make_test_process(
            area=10.0,
            base_cooling_load_per_sqm=0.5,
            num_personnel=0,
            total_equipment_heat_power=0.0,
            total_lighting_power=0.0,
        )
        result = calculate_static_cooling_load(process)

        # 基准: 10 * 0.5 = 5.0
        # 人员: 0
        # 设备: 0
        # 照明: 0
        assert result.static_cooling_load_normal == 5.0

    def test_maximum_values(self):
        """测试最大参数值"""
        process = _make_test_process(
            area=500.0,
            base_cooling_load_per_sqm=3.0,
            num_personnel=50,
            total_equipment_heat_power=200.0,
            total_lighting_power=100.0,
        )
        result = calculate_static_cooling_load(process)

        # 基准: 500 * 3.0 = 1500.0
        # 人员: 50 * 0.1 = 5.0
        # 设备: 200.0
        # 照明: 100 * 0.9 = 90.0
        expected = 1500.0 + 5.0 + 200.0 + 90.0
        assert result.static_cooling_load_normal == expected

    def test_static_engine(self):
        """测试静态引擎封装"""
        engine = StaticModelEngine()
        process = _make_test_process()
        result = engine.calculate(process)

        assert result.static_cooling_load_normal == 125.5


# ==================== K因子乘法测试（核心）====================

class TestKFactor:
    """K因子计算测试（严格乘法叠加验证）"""

    def test_current_k_factor(self):
        """测试当前K因子计算"""
        factors = {
            "G": 1.10,
            "C": 1.20,
            "S": 1.30,
            "W": 0.95,
            "O": 1.15,
            "L": 1.10,
            "A": 1.08,
            "E": 1.40,
            "COP": 0.88,
        }
        k = calculate_k_factor(factors)

        expected = 1.10 * 1.20 * 1.30 * 0.95 * 1.15 * 1.10 * 1.08 * 1.40 * 0.88
        assert k == pytest.approx(expected, rel=1e-4)

    def test_strict_multiplication_not_addition(self):
        """
        验证K因子是严格乘法（非加法）。
        这是R01风险的关键测试。
        """
        # 使用各因子的最小值（C=1.05, S=1.0等不能全为1.0）
        factors = {code: DYNAMIC_FACTOR_CONFIG[code]["min"] for code in FACTOR_CODES}
        k = calculate_k_factor(factors)

        # 验证是乘法不是加法
        # 如果是加法，结果会是各因子值相加
        sum_result = sum(factors.values())
        assert k != sum_result, f"K因子不能是加法: {k} == {sum_result}"

        # 严格乘法：所有因子相乘
        expected = 1.0
        for code in FACTOR_CODES:
            expected *= factors[code]
        assert k == pytest.approx(expected, rel=1e-4)

    def test_lower_bound_cop_max(self):
        """
        验证下界COP取最大值(0.95)。
        这是R02风险的关键测试。
        """
        k_lower = _calculate_k_lower_bound()

        # 手动计算下界: 所有因子最小值相乘，COP取最大值0.95
        expected = 1.00  # G
        expected *= DYNAMIC_FACTOR_CONFIG["C"]["min"]  # C = 1.05
        expected *= 1.00  # S
        expected *= 0.85  # W
        expected *= 1.00  # O
        expected *= 1.05  # L
        expected *= 1.00  # A
        expected *= 1.20  # E
        expected *= 0.95  # COP MAX = 0.95 (高能效=低消耗)

        assert k_lower == pytest.approx(expected, rel=1e-4)

    def test_upper_bound_cop_min(self):
        """
        验证上界COP取最小值(0.85)。
        这是R02风险的关键测试。
        """
        k_upper = _calculate_k_upper_bound()

        # 手动计算上界: 所有因子最大值相乘，COP取最小值0.85
        expected = 1.30  # G
        expected *= DYNAMIC_FACTOR_CONFIG["C"]["max"]  # C = 1.25
        expected *= 1.35  # S
        expected *= 1.00  # W
        expected *= 1.25  # O
        expected *= 1.12  # L
        expected *= 1.12  # A
        expected *= 1.50  # E
        expected *= 0.85  # COP MIN = 0.85 (低能效=高消耗)

        assert k_upper == pytest.approx(expected, rel=1e-4)

    def test_lower_less_than_upper(self):
        """验证K下界<上界（这是物理合理的）"""
        k_lower = _calculate_k_lower_bound()
        k_upper = _calculate_k_upper_bound()
        assert k_lower < k_upper

    def test_factor_range_validation(self):
        """验证因子值越界检测"""
        with pytest.raises(ValueError):
            calculate_k_factor({"G": 999.0, "C": 1.0, "S": 1.0, "W": 1.0,
                                "O": 1.0, "L": 1.0, "A": 1.0, "E": 1.0, "COP": 1.0})

    def test_missing_factor(self):
        """验证缺少因子报错"""
        with pytest.raises(ValueError, match="缺少必需因子"):
            calculate_k_factor({"G": 1.0})  # 只传了一个因子

    def test_k_engine(self):
        """测试K因子引擎封装"""
        engine = KFactorEngine()
        # 使用各因子最小值（在有效范围内）
        factors = {code: DYNAMIC_FACTOR_CONFIG[code]["min"] for code in FACTOR_CODES}

        k = engine.calculate_k(factors)
        expected = 1.0
        for code in FACTOR_CODES:
            expected *= factors[code]
        assert k == pytest.approx(expected, rel=1e-4)

        # 验证因子范围
        for code in FACTOR_CODES:
            min_val, max_val = engine.get_factor_bounds(code)
            assert min_val <= max_val

        # 验证缺失因子检测
        errors = engine.validate_factors({"G": 1.0})
        assert len(errors) > 0

    def test_k_factor_example_from_docs(self):
        """
        验证与架构文档2.3节中的示例一致。
        IC封装基板曝光工序示例：
        K_lower = 1.00 * 1.05 * 1.00 * 0.85 * 1.00 * 1.05 * 1.00 * 1.20 * 0.95
        """
        # 文档中的下界计算
        factors_lower = {
            "G": 1.00, "C": 1.05, "S": 1.00, "W": 0.85,
            "O": 1.00, "L": 1.05, "A": 1.00, "E": 1.20, "COP": 0.95,
        }
        k = calculate_k_factor(factors_lower)
        # 文档期望值 ≈ 1.063
        assert k == pytest.approx(1.063, abs=0.01)


# ==================== 小时级需求计算测试 ====================

class TestHourlyDemand:
    """小时级动态冷量需求计算测试"""

    def test_basic_calculation(self):
        """测试基本小时级需求计算"""
        # 使用文档示例: static=96.0, K=2.35, expected=225.6
        demand = calculate_hourly_demand(
            static_load=96.0,
            k=2.35,
        )
        assert demand == 225.6

    def test_with_clamping(self):
        """测试带边界截断的计算"""
        demand = calculate_hourly_demand(
            static_load=96.0,
            k=10.0,  # 超大K值
            qmin_static=100.0,
            qmax_static=500.0,
        )
        # 96 * 10 = 960，被截断到500
        assert demand == 500.0

    def test_lower_clamping(self):
        """测试下界截断"""
        demand = calculate_hourly_demand(
            static_load=96.0,
            k=0.5,  # 超小K值
            qmin_static=80.0,
            qmax_static=500.0,
        )
        # 96 * 0.5 = 48，被截断到80
        assert demand == 80.0


# ==================== Clamp机制测试 ====================

class TestClampMechanism:
    """边界截断机制测试"""

    def test_clamp_lower_bound(self):
        """下界截断：不能超过静态最小值"""
        result = clamp_demand(demand=50.0, qmin_static=80.0, qmax_static=200.0, bound_type="lower")
        assert result == 50.0  # lower 类型返回 min(demand, qmin)

    def test_clamp_upper_bound(self):
        """上界截断：不能低于静态最大值"""
        result = clamp_demand(demand=50.0, qmin_static=80.0, qmax_static=200.0, bound_type="upper")
        assert result == 200.0  # upper 类型返回 max(demand, qmax)

    def test_clamp_current_within(self):
        """当前值在范围内"""
        result = clamp_demand(demand=150.0, qmin_static=80.0, qmax_static=200.0)
        assert result == 150.0

    def test_clamp_current_below(self):
        """当前值低于下界"""
        result = clamp_demand(demand=50.0, qmin_static=80.0, qmax_static=200.0)
        assert result == 80.0

    def test_clamp_current_above(self):
        """当前值高于上界"""
        result = clamp_demand(demand=300.0, qmin_static=80.0, qmax_static=200.0)
        assert result == 200.0


# ==================== 工程设计边界测试 ====================

class TestDesignBoundaries:
    """工程设计边界计算测试"""

    def test_design_boundaries(self):
        """测试工程设计边界"""
        result = calculate_design_boundaries(
            dynamic_lower=100.0,
            dynamic_upper=300.0,
        )

        assert result.dynamic_lower_bound == 100.0
        assert result.dynamic_upper_bound == 300.0
        assert result.qmin_design == 100.0 * 1.05
        assert result.qmax_design == 300.0 * 1.15
        assert result.redundancy_factor_min == 1.05
        assert result.redundancy_factor_max == 1.15


# ==================== DynamicFactors模型测试 ====================

class TestDynamicFactorsModel:
    """DynamicFactors Pydantic模型验证测试"""

    def test_valid_factors(self):
        """验证有效因子值"""
        factors = DynamicFactors(
            G=1.10, C=1.15, S=1.20, W=0.90, O=1.10,
            L=1.08, A=1.05, E=1.35, COP=0.90,
        )
        assert factors.G == 1.10
        assert factors.COP == 0.90

    def test_cop_out_of_range_low(self):
        """验证COP低于范围（0.85以下）"""
        with pytest.raises(ValueError):
            DynamicFactors(
                G=1.0, C=1.05, S=1.0, W=0.85, O=1.0,
                L=1.05, A=1.0, E=1.20, COP=0.50,  # < 0.85
            )

    def test_cop_out_of_range_high(self):
        """验证COP高于范围（0.95以上）"""
        with pytest.raises(ValueError):
            DynamicFactors(
                G=1.0, C=1.05, S=1.0, W=0.85, O=1.0,
                L=1.05, A=1.0, E=1.20, COP=1.50,  # > 0.95
            )


# ==================== KFactorEngine 集成测试 ====================

class TestKFactorEngineIntegration:
    """K因子引擎集成测试"""

    def test_full_workflow(self):
        """测试完整计算工作流"""
        engine = KFactorEngine()

        # 1. 设置因子值
        factors = {
            "G": 1.10, "C": 1.20, "S": 1.30, "W": 0.95,
            "O": 1.15, "L": 1.10, "A": 1.08, "E": 1.40, "COP": 0.88,
        }

        # 2. 验证因子
        errors = engine.validate_factors(factors)
        assert len(errors) == 0

        # 3. 计算K
        k = engine.calculate_k(factors)

        # 4. 计算需求
        demand = engine.calculate_demand(
            static_load=96.0,
            k=k,
            qmin_static=80.0,
            qmax_static=400.0,
        )

        # 5. 验证
        assert demand > 0
        assert 80.0 <= demand <= 400.0
