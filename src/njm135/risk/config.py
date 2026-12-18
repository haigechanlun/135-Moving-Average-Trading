"""风控参数：回测与实盘共用。所有项默认 None = 关闭。"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RiskConfig:
    stop_loss_pct: float | None = None  # 固定止损，相对进场价
    trailing_pct: float | None = None  # 移动止损，相对持仓期最高收盘
    atr_mult: float | None = None  # ATR 跟踪止损倍数
    atr_window: int = 14
    loss_streak: int | None = None  # 连亏 N 笔后冷却
    cooldown_bars: int | None = None  # 冷却 K 线根数
    regime_ma: int | None = None  # 收盘不低于该均线才允许开仓

    def __post_init__(self) -> None:
        if (self.loss_streak is None) != (self.cooldown_bars is None):
            raise ValueError("loss_streak 与 cooldown_bars 需同时设置")
        for name in ("stop_loss_pct", "trailing_pct"):
            v = getattr(self, name)
            if v is not None and not 0 < v < 1:
                raise ValueError(f"{name} 需在 (0, 1) 之间")
        if self.atr_mult is not None and self.atr_mult <= 0:
            raise ValueError("atr_mult 需大于 0")
        if self.atr_window < 1:
            raise ValueError("atr_window 需 ≥ 1")
        if self.loss_streak is not None and self.loss_streak < 1:
            raise ValueError("loss_streak 需 ≥ 1")
        if self.cooldown_bars is not None and self.cooldown_bars < 0:
            raise ValueError("cooldown_bars 需 ≥ 0")
        if self.regime_ma is not None and self.regime_ma < 1:
            raise ValueError("regime_ma 需 ≥ 1")

    def enabled(self) -> bool:
        return any(
            v is not None
            for v in (
                self.stop_loss_pct,
                self.trailing_pct,
                self.atr_mult,
                self.loss_streak,
                self.regime_ma,
            )
        )
