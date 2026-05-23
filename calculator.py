"""
选择生猛 · 终身收入9路径模拟器 - 计算核心
================================================
零UI依赖 · 纯函数 · 未来可直接迁移到 React/Vue/API
"""

from dataclasses import dataclass
from typing import List, Dict, Tuple


# ============================================================
# 常量定义（源自薪智·2025 系列报告 / 易路&薪智·2025 毕业生报告）
# ============================================================

CAREER_YEARS = 40  # 25岁硕士毕业 → 65岁

# 9 个阶段（与原 Excel 完全对齐 + 新增 36-40 年）
STAGES = [
    {"name": "1-3年",    "start": 1,  "end": 3,  "label": "起步期"},
    {"name": "4-5年",    "start": 4,  "end": 5,  "label": "跳槽爆发期"},
    {"name": "6-10年",   "start": 6,  "end": 10, "label": "上升期"},
    {"name": "11-15年",  "start": 11, "end": 15, "label": "中期"},
    {"name": "16-20年",  "start": 16, "end": 20, "label": "平台期"},
    {"name": "21-25年",  "start": 21, "end": 25, "label": "平台末期"},
    {"name": "26-30年",  "start": 26, "end": 30, "label": "35岁危机"},
    {"name": "31-35年",  "start": 31, "end": 35, "label": "下行期"},
    {"name": "36-40年",  "start": 36, "end": 40, "label": "退休前"},
]

# 各阶段「乐观加成 / 保守折扣」（百分点 pp）
# 源自薪智 2025 系列报告的乐观-中性-保守典型差距
STAGE_SPREADS = {
    "1-3年":   {"optimistic": 4.0,  "conservative": 3.0},
    "4-5年":   {"optimistic": 7.0,  "conservative": 4.0},  # 跳槽爆发期差距最大
    "6-10年":  {"optimistic": 5.0,  "conservative": 3.0},
    "11-15年": {"optimistic": 3.0,  "conservative": 1.5},
    "16-20年": {"optimistic": 1.5,  "conservative": 1.5},
    "21-25年": {"optimistic": 1.0,  "conservative": 2.0},
    "26-30年": {"optimistic": 1.0,  "conservative": 2.0},
    "31-35年": {"optimistic": 1.0,  "conservative": 2.0},
    "36-40年": {"optimistic": 1.0,  "conservative": 2.0},  # 沿用 31-35 规则
}

# 滑块默认值（薪智报告中性档基准，%）
DEFAULT_NEUTRAL_GROWTH = {
    "1-3年":    6.0,
    "4-5年":    8.0,
    "6-10年":   5.0,
    "11-15年":  2.0,
    "16-20年":  0.5,
    "21-25年":  0.0,
    "26-30年": -1.0,
    "31-35年": -3.0,
    "36-40年": -3.0,
}

# 溢价参数默认值（%）
DEFAULT_PREMIUMS = {
    "ai":     25.0,  # 普华永道·2024 全球AI就业动态调查
    "comp":   15.0,  # 薪智·2025 物业管理行业薪酬报告
    "school": 30.0,  # 易路&薪智·2025 毕业生报告
    "jump":   20.0,  # 任仕达·2025 科技与数字化薪酬指南
}


# ============================================================
# 9 条路径定义
# ============================================================

@dataclass
class Path:
    name: str             # 显示名（含 emoji）
    short_name: str       # X轴短名
    group: str            # 所属角色（蓝图画手/蓄能工匠/营造师傅）
    scenario: str         # optimistic / neutral / conservative
    salary_month: int     # 起薪 元/月
    ai: int               # AI溢价开关 0/1
    comp: int             # 复合溢价开关 0/1
    school: int           # 院校溢价开关 0/1
    jump: int             # 跳槽溢价开关 0/1
    color: str            # 主色
    note: str             # 数据来源说明


PATHS: List[Path] = [
    Path("🔮 蓝图画手·乐观",   "蓝图画手<br />乐观", "蓝图画手", "optimistic",   11154, 1, 1, 1, 1, "#1F4E79", "AI硕士→核心算法（薪智·2025Q2 AI报告）"),
    Path("🔮 蓝图画手·中性",   "蓝图画手<br />中性", "蓝图画手", "neutral",       8352, 0, 0, 0, 0, "#5B9BD5", "半导体本科普通技术岗（薪智·2025Q3）"),
    Path("🔮 蓝图画手·保守",   "蓝图画手<br />保守", "蓝图画手", "conservative",  7404, 0, 0, 0, 0, "#A6C8E8", "非核心IT岗（薪智·2025 毕业生报告）"),
    Path("⚡ 蓄能工匠·乐观",   "蓄能工匠<br />乐观", "蓄能工匠", "optimistic",    8815, 1, 1, 0, 1, "#C65911", "汽车研发+AI叠加（薪智·2025Q2 汽车）"),
    Path("⚡ 蓄能工匠·中性",   "蓄能工匠<br />中性", "蓄能工匠", "neutral",       7290, 0, 0, 0, 0, "#ED7D31", "制造业研发本科（薪智·2025 毕业生）"),
    Path("⚡ 蓄能工匠·保守",   "蓄能工匠<br />保守", "蓄能工匠", "conservative",  6572, 0, 0, 0, 0, "#F4B183", "制造业支持类本科（薪智·2025 毕业生）"),
    Path("🔧 营造师傅·乐观",   "营造师傅<br />乐观", "营造师傅", "optimistic",    7000, 0, 1, 0, 1, "#385723", "技能型+AI工具（薪智·2025 物业管理）"),
    Path("🔧 营造师傅·中性",   "营造师傅<br />中性", "营造师傅", "neutral",       7500, 0, 0, 0, 0, "#70AD47", "建筑业普通职员（智联·2025 白皮书）"),
    Path("🔧 营造师傅·保守",   "营造师傅<br />保守", "营造师傅", "conservative",  3750, 0, 0, 0, 0, "#A9D18E", "餐饮服务员（一线城市行情）"),
]


# ============================================================
# 核心计算函数
# ============================================================

def get_stage_of_year(year: int) -> dict:
    """根据年份返回所属阶段"""
    for stage in STAGES:
        if stage["start"] <= year <= stage["end"]:
            return stage
    return STAGES[-1]


def get_scenario_rate(neutral_rate: float, scenario: str, stage_name: str) -> float:
    """
    根据中性涨薪率 + 情景 + 阶段，自动派生该路径的实际涨薪率
    neutral_rate: 用户拖动滑块设置的中性档涨薪率（%）
    scenario: optimistic / neutral / conservative
    stage_name: 阶段名（如 "4-5年"）
    返回：实际涨薪率（%）
    """
    spread = STAGE_SPREADS[stage_name]
    if scenario == "optimistic":
        return neutral_rate + spread["optimistic"]
    elif scenario == "conservative":
        return neutral_rate - spread["conservative"]
    else:
        return neutral_rate


def calc_path_total(
    path: Path,
    neutral_growth: Dict[str, float],
    premiums: Dict[str, float],
    discount_rate: float,
) -> Tuple[float, List[float]]:
    """
    计算单条路径的 40 年总收入（万元）
    返回：(总收入, 每年收入列表)
    """
    # Year 1: 起薪 × 各种溢价
    base_year = path.salary_month * 12 / 10000  # 万元/年
    y1 = (
        base_year
        * (1 + path.ai     * premiums["ai"]     / 100)
        * (1 + path.comp   * premiums["comp"]   / 100)
        * (1 + path.school * premiums["school"] / 100)
    )

    incomes = [y1]

    # Year 2 ~ 40: 复合增长
    for year in range(2, CAREER_YEARS + 1):
        stage = get_stage_of_year(year)
        rate = get_scenario_rate(
            neutral_growth[stage["name"]],
            path.scenario,
            stage["name"]
        ) / 100

        next_income = incomes[-1] * (1 + rate)

        # 第5年跳槽溢价
        if year == 5 and path.jump:
            next_income *= (1 + premiums["jump"] / 100)

        incomes.append(next_income)

    # 折现
    if discount_rate == 0:
        total = sum(incomes)
    else:
        r = discount_rate / 100
        total = sum(inc / ((1 + r) ** (y - 1)) for y, inc in enumerate(incomes, 1))

    return total, incomes


def calc_all_paths(
    neutral_growth: Dict[str, float],
    premiums: Dict[str, float],
    discount_rate: float,
) -> List[Dict]:
    """计算所有 9 条路径"""
    results = []
    for path in PATHS:
        total, _ = calc_path_total(path, neutral_growth, premiums, discount_rate)
        results.append({
            "name": path.name,
            "short_name": path.short_name,
            "group": path.group,
            "scenario": path.scenario,
            "color": path.color,
            "total": total,
            "note": path.note,
        })
    return results


def get_key_findings(results: List[Dict]) -> Dict:
    """计算关键发现的三个数值"""
    by_name = {r["name"]: r["total"] for r in results}

    # 蓄能工匠乐观 - 保守
    charger_gap = by_name["⚡ 蓄能工匠·乐观"] - by_name["⚡ 蓄能工匠·保守"]

    # 营造师傅乐观 - 蓝图画手保守
    maker_vs_decoder = by_name["🔧 营造师傅·乐观"] - by_name["🔮 蓝图画手·保守"]

    # 全局极差
    totals = [r["total"] for r in results]
    max_t, min_t = max(totals), min(totals)
    ratio = max_t / min_t if min_t > 0 else 0

    return {
        "charger_gap": charger_gap,
        "maker_vs_decoder": maker_vs_decoder,
        "max_min_ratio": ratio,
        "max_min_diff": max_t - min_t,
    }