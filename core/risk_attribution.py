"""风险来源分解：取正向贡献最大的三项。"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from core.config_loader import load_indicators

# 变量 -> 中文名映射（来自表 3-1）
_INDICATOR_CN: Dict[str, str] = {
    ind["variable"]: ind["name_cn"] for ind in load_indicators()["indicators"]
}


@dataclass
class RiskSource:
    """单条风险来源。"""

    variable: str
    name_cn: str
    contribution: float


def rank_risk_sources(contributions: Dict[str, float], top_n: int = 3) -> List[RiskSource]:
    """按贡献降序排序，返回正向贡献最大的前 top_n 项。

    仅纳入贡献为正（> 0）的指标；若正向指标不足 top_n，则返回实际数量。
    """
    positive = [
        RiskSource(variable=v, name_cn=_INDICATOR_CN.get(v, v), contribution=c)
        for v, c in contributions.items()
        if c > 0
    ]
    positive.sort(key=lambda rs: rs.contribution, reverse=True)
    return positive[:top_n]


def full_attribution(contributions: Dict[str, float]) -> List[RiskSource]:
    """返回全部指标的贡献排序（降序），用于结果明细展示。"""
    items = [
        RiskSource(variable=v, name_cn=_INDICATOR_CN.get(v, v), contribution=c)
        for v, c in contributions.items()
    ]
    items.sort(key=lambda rs: rs.contribution, reverse=True)
    return items


def indicator_cn(variable: str) -> str:
    """获取指标中文名。"""
    return _INDICATOR_CN.get(variable, variable)
