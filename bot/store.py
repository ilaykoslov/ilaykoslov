"""
BOTU Project - Store Module
Handles state.json and trades.json persistence
"""
import json
import logging
from pathlib import Path
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ROOT = Path(__file__).parent.parent
STATE_FILE = ROOT / "state.json"
TRADES_FILE = ROOT / "trades.json"
MAX_TRADES = 500


def atomic_write_json(path, data):
    """A6: Atomik JSON yazma - önce .tmp'ye yaz, sonra replace"""
    import tempfile
    tmp_path = path.with_suffix('.tmp')
    try:
        tmp_path.write_text(json.dumps(data, indent=2), encoding='utf-8')
        tmp_path.replace(path)
    except Exception as e:
        logger.error(f"Atomic write failed for {path}: {e}")
        # Fallback to direct write
        path.write_text(json.dumps(data, indent=2), encoding='utf-8')


def load_state():
    """Load bot state from state.json"""
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, Exception):
            pass
    # Default state
    today = datetime.now().strftime("%Y-%m-%d")
    return {
        "running": True,
        "day": today,
        "daily_pnl": 0.0,
        "spot_positions": {},
        "perp_positions": {},
        "mode": "manual",
        "hedge_mode": True,
        "last_update": datetime.now().isoformat(),
        "cooldowns": {},  # C1: Cooldown tracking
        "config_mtime": 0  # A5: Config mtime tracking
    }


def save_state(state):
    """Save bot state to state.json"""
    state["last_update"] = datetime.now().isoformat()
    atomic_write_json(STATE_FILE, state)


def add_trade(trade):
    """Add a trade record to trades.json (max 500 records)"""
    trades = []
    if TRADES_FILE.exists():
        try:
            trades = json.loads(TRADES_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, Exception):
            trades = []
    
    trade["timestamp"] = datetime.now().isoformat()
    trades.append(trade)
    
    # Keep only last MAX_TRADES
    if len(trades) > MAX_TRADES:
        trades = trades[-MAX_TRADES:]
    
    atomic_write_json(TRADES_FILE, trades)


def load_trades(limit=100):
    """Load recent trades from trades.json"""
    if not TRADES_FILE.exists():
        return []
    try:
        trades = json.loads(TRADES_FILE.read_text(encoding="utf-8"))
        return trades[-limit:] if len(trades) > limit else trades
    except (json.JSONDecodeError, Exception):
        return []


def reset_daily_if_needed(state):
    """B9: Reset daily_pnl if it's a new day (UTC)"""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if state.get("day") != today:
        state["day"] = today
        state["daily_pnl"] = 0.0
    return state
