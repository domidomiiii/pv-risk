"""Firth Logit 评分卡（论文第 7 章）。

流程：缩尾 -> 标准化 -> logit = -1.941 + Σ(βᵢ×z) -> score = 100/(1+exp(-logit)) -> 定级。
lev 贡献取 max(0, β_lev×z_lev)，原始贡献存 raw_contributions。
阈值见 config/risk_levels.json。
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from core.config_loader import (
    get_indicator_order,
    get_intercept,
    get_scorecard_params,
    load_risk_levels,
)
from core.preprocessing import PreprocessResult, preprocess_all

# 需做符号约束的变量
SIGN_CLAMPED_VARS = ("lev",)


@dataclass
class ScoringResult:
    """Firth Logit 评分完整结果。"""

    logit: float
    score: float
    level: str
    level_meaning: str
    contributions: Dict[str, float] = field(default_factory=dict)
    raw_contributions: Dict[str, float] = field(default_factory=dict)
    preprocess: Dict[str, PreprocessResult] = field(default_factory=dict)
    intercept: float = 0.0
    missing_variables: List[str] = field(default_factory=list)


def sigmoid_score(logit: float) -> float:
    """score = 100 / (1 + exp(-logit))。"""
    return 100.0 / (1.0 + math.exp(-logit))


def classify_level(score: float) -> tuple[str, str]:
    """按 risk_levels.json 阈值定级，返回 (等级, 风险含义)。"""
    levels = load_risk_levels()["levels"]
    for lv in levels:
        lo = lv["score_min"]
        hi = lv["score_max"]
        if lo is None and hi is not None and score < hi:
            return lv["level"], lv["meaning"]
        if hi is None and lo is not None and score > lo:
            return lv["level"], lv["meaning"]
        if lo is not None and hi is not None and lo <= score <= hi:
            return lv["level"], lv["meaning"]
    # 兜底分支
    return levels[-1]["level"], levels[-1]["meaning"]


def compute_raw_contributions(preprocess: Dict[str, PreprocessResult]) -> Dict[str, float]:
    """单项贡献 = 系数 × z（未截断）。"""
    params = get_scorecard_params()
    contributions: Dict[str, float] = {}
    for var, pr in preprocess.items():
        coef = float(params[var]["coef"])
        contributions[var] = 0.0 if pr.z is None else coef * pr.z
    return contributions


def apply_sign_constraint(raw: Dict[str, float]) -> Dict[str, float]:
    """lev 负贡献置零，其余项不变。"""
    return {
        v: (max(0.0, c) if v in SIGN_CLAMPED_VARS else c)
        for v, c in raw.items()
    }


def compute_contributions(preprocess: Dict[str, PreprocessResult]) -> Dict[str, float]:
    """截断后的单项贡献。"""
    return apply_sign_constraint(compute_raw_contributions(preprocess))


def score_indicators(indicator_values: Dict[str, Optional[float]]) -> ScoringResult:
    """对八项指标评分。缺失指标贡献按 0 计，记入 missing_variables。"""
    order = get_indicator_order()
    intercept = get_intercept()

    preprocess = preprocess_all(indicator_values)
    raw_contributions = compute_raw_contributions(preprocess)
    contributions = apply_sign_constraint(raw_contributions)

    missing = [v for v in order if preprocess[v].z is None]
    logit = intercept + sum(contributions.get(v, 0.0) for v in order)
    score = sigmoid_score(logit)
    level, meaning = classify_level(score)

    return ScoringResult(
        logit=logit,
        score=score,
        level=level,
        level_meaning=meaning,
        contributions=contributions,
        raw_contributions=raw_contributions,
        preprocess=preprocess,
        intercept=intercept,
        missing_variables=missing,
    )
