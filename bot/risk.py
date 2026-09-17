"""
BOTU Project - Risk Management Module
Position sizing, daily loss limits, TP/SL, trailing stop, liquidation risk, FOMO score
"""


def position_size(usdt_balance, price, trade_percent, leverage=1):
    """Calculate position size for spot trading (NO LEVERAGE)"""
    budget = usdt_balance * trade_percent / 100
    qty = budget / price  # DUZELTME A1: Spot'ta leverage çarpımı kaldırıldı
    return qty


def calculate_perp_position_size(usdt_balance, price, trade_percent, leverage=10):
    """Calculate position size for perpetual futures"""
    budget = usdt_balance * trade_percent / 100
    qty = (budget * leverage) / price
    return qty


def daily_loss_exceeded(state, usdt_balance, cfg):
    """Check if daily loss limit has been exceeded"""
    daily_pnl = state.get('daily_pnl', 0)
    max_loss_pct = cfg.get('daily_max_loss_percent', 15)
    max_loss = usdt_balance * max_loss_pct / 100
    return daily_pnl <= -max_loss


def should_take_profit(entry_price, current_price, cfg, side):
    """Check if take profit condition is met"""
    tp_pct = cfg.get('take_profit_percent', 1.5) / 100
    
    if side == 'Buy':  # Long position
        return current_price >= entry_price * (1 + tp_pct)
    else:  # Sell/Short position
        return current_price <= entry_price * (1 - tp_pct)


def should_stop_loss(entry_price, current_price, cfg, side):
    """Check if stop loss condition is met"""
    sl_pct = cfg.get('stop_loss_percent', 1.0) / 100
    
    if side == 'Buy':  # Long position
        return current_price <= entry_price * (1 - sl_pct)
    else:  # Sell/Short position
        return current_price >= entry_price * (1 + sl_pct)


def check_trailing_stop(position, current_price, cfg):
    """
    Check if trailing stop should trigger
    position: dict with entry, qty, side, highest (for long) or lowest (for short)
    Returns True if should close position
    """
    trail_pct = cfg.get('trailing_stop_percent', 0.5) / 100
    min_profit_pct = cfg.get('min_profit_to_trail', 1.0) / 100
    
    entry = position.get('entry', 0)
    side = position.get('side', 'Buy')
    
    # Check if minimum profit reached
    if side == 'Buy':
        profit_pct = (current_price - entry) / entry
        if profit_pct < min_profit_pct:
            return False
        
        # Update highest price
        highest = position.get('highest', entry)
        if current_price > highest:
            position['highest'] = current_price
            highest = current_price
        
        # Trailing stop price
        trail_price = highest * (1 - trail_pct)
        return current_price <= trail_price
    else:  # Short
        profit_pct = (entry - current_price) / entry
        if profit_pct < min_profit_pct:
            return False
        
        # Update lowest price
        lowest = position.get('lowest', entry)
        if current_price < lowest:
            position['lowest'] = current_price
            lowest = current_price
        
        # Trailing stop price
        trail_price = lowest * (1 + trail_pct)
        return current_price >= trail_price
    
    return False


def check_liquidation_risk(entry_price, current_price, leverage, side):
    """
    Check if position is approaching liquidation price
    Returns True if liquidation risk is high (within 10% of liq price)
    """
    if leverage <= 1:
        return False
    
    if side == 'Buy':  # Long
        liq_price = entry_price * (1 - 1 / leverage)
        distance = (current_price - liq_price) / liq_price
        return distance < 0.10  # Within 10% of liquidation
    else:  # Short
        liq_price = entry_price * (1 + 1 / leverage)
        distance = (liq_price - current_price) / liq_price
        return distance < 0.10  # Within 10% of liquidation


def calculate_fomo_score(analysis, cfg):
    """
    Calculate FOMO score from analysis data
    analysis: dict from signals.analyze()
    Returns weighted FOMO score
    """
    if not analysis:
        return 0
    
    strategy = cfg.get('strategy', 'fomo_scalper')
    
    if strategy == 'fomo_scalper':
        base_score = analysis.get('base_score', 0)
        momentum = analysis.get('momentum', 0)
        price_action = analysis.get('price_action', 0)
        vol_breakout = analysis.get('vol_breakout', 0)
        
        fomo_score = base_score + (momentum * 1.5) + (price_action * 1.2) + (vol_breakout * 0.8)
        return fomo_score
    else:
        return analysis.get('score', 0)
