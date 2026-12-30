"""Authenticated, on-demand research evaluation. Does not affect trading signals."""
import re
import sys
from pathlib import Path

import pandas as pd
import yfinance as yf
from fastapi import APIRouter, Depends, HTTPException, Query
from dependencies.auth import get_current_user

RESEARCH_DIR = Path(__file__).resolve().parents[2] / "research"
if str(RESEARCH_DIR) not in sys.path:
    sys.path.insert(0, str(RESEARCH_DIR))

from regime_experiment import prepare_frame
from walk_forward import walk_forward

router = APIRouter(prefix="/research", tags=["Research"], dependencies=[Depends(get_current_user)])

@router.get("/walk-forward/{symbol}")
def research_walk_forward(
    symbol: str,
    period: str = Query(default="5y", pattern="^(2y|5y)$"),
    horizon: int = Query(default=5, ge=1, le=10),
    threshold: float = Query(default=0.01, ge=0.0, le=0.10),
    min_train: int = Query(default=180, ge=100, le=500),
    test_size: int = Query(default=40, ge=20, le=120),
    abstain_below: float = Query(default=0.0, ge=0.0, lt=1.0),
):
    clean = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9&._-]{0,19}", clean):
        raise HTTPException(status_code=400, detail="Invalid stock symbol")
    yahoo_symbol = clean if clean.endswith((".NS", ".BO")) else clean + ".NS"
    try:
        history = yf.Ticker(yahoo_symbol).history(period=period, interval="1d", auto_adjust=True, timeout=12)
        if history is None or history.empty:
            raise HTTPException(status_code=404, detail="No historical prices for this symbol")
        frame = history.reset_index()
        frame.columns = [str(c).lower() for c in frame.columns]
        frame = frame.rename(columns={"datetime": "date"})
        if "date" not in frame or "close" not in frame or "volume" not in frame:
            raise ValueError("Price provider returned incomplete data")
        frame = frame[["date", "close", "volume"]].copy()
        frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None)
        prepared = prepare_frame(frame, horizon=horizon, threshold=threshold)
        results = walk_forward(prepared, horizon=horizon, min_train=min_train,
                               test_size=test_size, abstain_below=abstain_below)
        return {"success": True, "symbol": yahoo_symbol, "period": period,
                "data_source": "Yahoo Finance via yfinance (adjusted daily OHLCV)",
                "sample_rows": len(prepared), **results}
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Historical data or research evaluation unavailable") from exc
