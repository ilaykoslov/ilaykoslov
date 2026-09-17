"""
BOTU Project - Technical Analysis Signals Module
Pure Python stdlib - no external dependencies
Calculates: RSI, EMA, MACD, Bollinger Bands, Volume analysis, FOMO score
"""
from collections import deque


def ema(values, period):
    """Calculate Exponential Moving Average"""
    if len(values) < period:
        return None
    multiplier = 2 / (period + 1)
    ema_val = sum(values[:period]) / period
    for val in values[period:]:
        ema_val = (val * multiplier) + (ema_val * (1 - multiplier))
    return ema_val


def rsi(closes, period=14):
    """Calculate Relative Strength Index"""
    if len(closes) < period + 1:
        return 50.0  # neutral default
    
    gains = []
    losses = []
    for i in range(1, len(closes)):
        diff = closes[i] - closes[i-1]
        if diff > 0:
            gains.append(diff)
            losses.append(0)
        else:
            gains.append(0)
            losses.append(abs(diff))
    
    if len(gains) < period:
        return 50.0
    
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    if avg_loss == 0:
        return 100.0
    
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def macd(closes, fast=12, slow=26, signal=9):
    """Calculate MACD and Signal line"""
    if len(closes) < slow + signal:
        return 0.0, 0.0
    
    ema_fast = ema(closes, fast)
    ema_slow = ema(closes, slow)
    
    if ema_fast is None or ema_slow is None:
        return 0.0, 0.0
    
    macd_line = ema_fast - ema_slow
    
    # Calculate signal line (EMA of MACD)
    # Simplified: use recent MACD values
    macd_values = []
    for i in range(signal, len(closes)):
        ef = ema(closes[:i+1], fast)
        es = ema(closes[:i+1], slow)
        if ef and es:
            macd_values.append(ef - es)
    
    if len(macd_values) < signal:
        signal_line = macd_line
    else:
        signal_line = ema(macd_values, signal) or macd_line
    
    return macd_line, signal_line


def bollinger_bands(closes, period=20, std_dev=2):
    """Calculate Bollinger Bands"""
    if len(closes) < period:
        mid = sum(closes) / len(closes) if closes else 0
        return mid, mid, mid
    
    mid = sum(closes[-period:]) / period
    
    variance = sum((x - mid) ** 2 for x in closes[-period:]) / period
    sd = variance ** 0.5
    
    upper = mid + (std_dev * sd)
    lower = mid - (std_dev * sd)
    
    return upper, mid, lower


def analyze(klines, cfg):
    """
    Analyze kline data and return signals
    klines: list of [timestamp, open, high, low, close, volume]
    Returns dict with price, indicators, signals, and FOMO score
    """
    if not klines or len(klines) < 30:
        return None
    
    # Extract closes and volumes
    closes = [float(k[4]) for k in klines]
    volumes = [float(k[5]) for k in klines]
    highs = [float(k[2]) for k in klines]
    lows = [float(k[3]) for k in klines]
    
    current_price = closes[-1]
    
    # Calculate indicators
    e9 = ema(closes, 9)
    e21 = ema(closes, 21)
    rsi_val = rsi(closes, 14)
    macd_val, signal_line = macd(closes)
    bb_upper, bb_mid, bb_lower = bollinger_bands(closes)
    
    # Calculate signals
    signals = {}
    signal_score = 0
    
    # EMA signal
    if e9 and e21:
        if e9 > e21:
            signals['ema'] = 1
            signal_score += 1
        elif e9 < e21:
            signals['ema'] = -1
            signal_score -= 1
        else:
            signals['ema'] = 0
    else:
        signals['ema'] = 0
    
    # RSI signal
    if rsi_val < 30:
        signals['rsi'] = 1
        signal_score += 1
    elif rsi_val > 70:
        signals['rsi'] = -1
        signal_score -= 1
    else:
        signals['rsi'] = 0
    
    # MACD signal
    if macd_val > signal_line:
        signals['macd'] = 1
        signal_score += 1
    else:
        signals['macd'] = -1
        signal_score -= 1
    
    # Bollinger Bands signal
    if current_price < bb_lower:
        signals['bollinger'] = 1
        signal_score += 1
    elif current_price > bb_upper:
        signals['bollinger'] = -1
        signal_score -= 1
    else:
        signals['bollinger'] = 0
    
    # Trend signal
    if e21 and current_price > e21:
        signals['trend'] = 1
        signal_score += 1
    elif e21 and current_price < e21:
        signals['trend'] = -1
        signal_score -= 1
    else:
        signals['trend'] = 0
    
    # Volume signal
    if len(volumes) >= 20:
        avg_vol = sum(volumes[-20:]) / 20
        if volumes[-1] > avg_vol * 1.5:
            signals['volume'] = 1
            signal_score += 1
        else:
            signals['volume'] = 0
    else:
        signals['volume'] = 0
    
    # FOMO Scalper additional signals
    momentum = 0
    price_action = 0
    vol_breakout = 0
    
    if len(closes) >= 5:
        # Momentum: last 3 candles
        up_count = sum(1 for i in range(-3, 0) if closes[i] > closes[i-1])
        down_count = sum(1 for i in range(-3, 0) if closes[i] < closes[i-1])
        if up_count == 3:
            momentum = 1
        elif down_count == 3:
            momentum = -1
        
        # Price action: last candle vs 5 candles ago
        if closes[-1] > closes[-5]:
            price_action = 1
        elif closes[-1] < closes[-5]:
            price_action = -1
    
    # Volatility breakout
    if len(closes) >= 10:
        sma10 = sum(closes[-10:]) / 10
        volatility = abs(current_price - sma10) / sma10 if sma10 else 0
        if volatility > 0.01:  # 1% move
            vol_breakout = 1
    
    # Calculate FOMO score
    strategy = cfg.get('strategy', 'fomo_scalper')
    if strategy == 'fomo_scalper':
        fomo_score = signal_score + (momentum * 1.5) + (price_action * 1.2) + (vol_breakout * 0.8)
    else:
        fomo_score = signal_score
    
    return {
        'price': current_price,
        'rsi': rsi_val,
        'ema9': e9,
        'ema21': e21,
        'macd': macd_val,
        'signal_line': signal_line,
        'bb_upper': bb_upper,
        'bb_mid': bb_mid,
        'bb_lower': bb_lower,
        'signals': signals,
        'base_score': signal_score,
        'momentum': momentum,
        'price_action': price_action,
        'vol_breakout': vol_breakout,
        'score': fomo_score,
        'fomo_score': fomo_score
    }
