import ccxt
import pandas as pd
import ta
import sqlite3
from datetime import datetime, timedelta
import logging
import json

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class RAVESignalGenerator:
    def __init__(self, symbol='RAVE/USDT', db_path='signals.db'):
        self.symbol = symbol
        self.exchange = ccxt.mexc()
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database for signal tracking."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY,
                timestamp TEXT,
                timeframe TEXT,
                signal TEXT,
                confidence REAL,
                price REAL,
                indicators TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
    
    def fetch_data(self, timeframe='15m', limit=200):
        """Fetch OHLCV data from MEXC."""
        try:
            logger.info(f"Fetching {timeframe} data ({limit} candles)...")
            ohlcv = self.exchange.fetch_ohlcv(self.symbol, timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            logger.info(f"Successfully fetched {len(df)} candles for {timeframe}")
            return df
        except Exception as e:
            logger.error(f"Error fetching {timeframe} data: {e}")
            return None
    
    def calculate_indicators(self, df):
        """Calculate all technical indicators."""
        if df is None or len(df) < 50:
            logger.warning(f"Insufficient data: {len(df) if df is not None else 0} < 50")
            return None
        
        try:
            # Trend Indicators
            df['sma_9'] = ta.trend.sma_indicator(df['close'], window=9)
            df['sma_21'] = ta.trend.sma_indicator(df['close'], window=21)
            df['ema_12'] = ta.trend.ema_indicator(df['close'], window=12)
            df['ema_26'] = ta.trend.ema_indicator(df['close'], window=26)
            
            # MACD
            macd_obj = ta.trend.MACD(df['close'])
            df['macd'] = macd_obj.macd()
            df['macd_signal'] = macd_obj.macd_signal()
            df['macd_diff'] = macd_obj.macd_diff()
            
            # Momentum Indicators
            df['rsi'] = ta.momentum.rsi(df['close'], window=14)
            stoch = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'])
            df['stoch_k'] = stoch.stoch()
            df['stoch_d'] = stoch.stoch_signal()
            
            # Volatility Indicators
            bb = ta.volatility.BollingerBands(df['close'])
            df['bb_upper'] = bb.bollinger_hband()
            df['bb_middle'] = bb.bollinger_mavg()
            df['bb_lower'] = bb.bollinger_lband()
            
            df['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
            
            # Volume Indicators
            df['obv'] = ta.volume.on_balance_volume(df['close'], df['volume'])
            
            # Trend Strength
            df['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
            
            logger.info("All indicators calculated successfully")
            return df
        except Exception as e:
            logger.error(f"Error calculating indicators: {e}")
            return None
    
    def generate_signal(self, df, timeframe):
        """Generate trading signal from indicators using weighted scoring."""
        if df is None or len(df) < 2:
            logger.warning("Insufficient data for signal generation")
            return None
        
        latest = df.iloc[-1]
        previous = df.iloc[-2]
        
        scores = {'buy': 0, 'sell': 0, 'neutral': 0}
        max_score = 0
        indicator_signals = []
        
        # 1. SMA Crossover (Weight: 2 points)
        if previous['sma_9'] <= previous['sma_21'] and latest['sma_9'] > latest['sma_21']:
            scores['buy'] += 2
            indicator_signals.append("✓ SMA 9/21: Bullish Crossover")
        elif previous['sma_9'] >= previous['sma_21'] and latest['sma_9'] < latest['sma_21']:
            scores['sell'] += 2
            indicator_signals.append("✗ SMA 9/21: Bearish Crossover")
        else:
            indicator_signals.append("= SMA 9/21: No crossover")
        max_score += 2
        
        # 2. MACD (Weight: 2 points)
        if previous['macd_diff'] <= 0 and latest['macd_diff'] > 0:
            scores['buy'] += 2
            indicator_signals.append("✓ MACD: Bullish Histogram Crossover")
        elif previous['macd_diff'] >= 0 and latest['macd_diff'] < 0:
            scores['sell'] += 2
            indicator_signals.append("✗ MACD: Bearish Histogram Crossover")
        elif latest['macd'] > latest['macd_signal']:
            scores['buy'] += 1
            indicator_signals.append("~ MACD: Above Signal (Weak Buy)")
        else:
            indicator_signals.append("= MACD: Below Signal or Neutral")
        max_score += 2
        
        # 3. RSI (Weight: 2 points)
        if latest['rsi'] < 30:
            scores['buy'] += 2
            indicator_signals.append(f"✓ RSI: Oversold ({latest['rsi']:.1f})")
        elif latest['rsi'] > 70:
            scores['sell'] += 2
            indicator_signals.append(f"✗ RSI: Overbought ({latest['rsi']:.1f})")
        elif latest['rsi'] < 50:
            scores['buy'] += 1
            indicator_signals.append(f"~ RSI: Below 50 ({latest['rsi']:.1f})")
        elif latest['rsi'] > 50:
            scores['sell'] += 1
            indicator_signals.append(f"~ RSI: Above 50 ({latest['rsi']:.1f})")
        max_score += 2
        
        # 4. Bollinger Bands (Weight: 2 points)
        if latest['close'] < latest['bb_lower']:
            scores['buy'] += 2
            indicator_signals.append("✓ BB: Below Lower Band (Oversold)")
        elif latest['close'] > latest['bb_upper']:
            scores['sell'] += 2
            indicator_signals.append("✗ BB: Above Upper Band (Overbought)")
        elif latest['close'] > latest['bb_middle']:
            scores['buy'] += 1
            indicator_signals.append("~ BB: Above Middle Band")
        else:
            scores['sell'] += 1
            indicator_signals.append("~ BB: Below Middle Band")
        max_score += 2
        
        # 5. Stochastic (Weight: 2 points)
        if latest['stoch_k'] < 20:
            scores['buy'] += 2
            indicator_signals.append(f"✓ Stoch: Oversold ({latest['stoch_k']:.1f})")
        elif latest['stoch_k'] > 80:
            scores['sell'] += 2
            indicator_signals.append(f"✗ Stoch: Overbought ({latest['stoch_k']:.1f})")
        else:
            indicator_signals.append(f"= Stoch: Neutral ({latest['stoch_k']:.1f})")
        max_score += 2
        
        # 6. OBV Trend (Weight: 1 point)
        if len(df) > 5:
            if latest['obv'] > df.iloc[-5]['obv']:
                scores['buy'] += 1
                indicator_signals.append("✓ OBV: Increasing (Bullish)")
            else:
                scores['sell'] += 1
                indicator_signals.append("✗ OBV: Decreasing (Bearish)")
        max_score += 1
        
        # 7. ADX Trend Strength (Weight: 1 point)
        if latest['adx'] > 25:
            if latest['close'] > latest['sma_21']:
                scores['buy'] += 1
                indicator_signals.append(f"✓ ADX: Strong Trend ({latest['adx']:.1f})")
            else:
                scores['sell'] += 1
                indicator_signals.append(f"✗ ADX: Strong Down Trend ({latest['adx']:.1f})")
        else:
            indicator_signals.append(f"= ADX: Weak Trend ({latest['adx']:.1f})")
        max_score += 1
        
        # Determine final signal
        total_score = scores['buy'] - scores['sell']
        highest_score = max(scores['buy'], scores['sell'])
        confidence = (highest_score / max_score * 100) if max_score > 0 else 0
        
        if total_score >= 8:
            signal = 'STRONG_BUY'
        elif total_score >= 4:
            signal = 'BUY'
        elif total_score <= -8:
            signal = 'STRONG_SELL'
        elif total_score <= -4:
            signal = 'SELL'
        else:
            signal = 'HOLD'
        
        return {
            'timestamp': latest['timestamp'],
            'timeframe': timeframe,
            'signal': signal,
            'confidence': confidence,
            'close_price': latest['close'],
            'score': {
                'buy': scores['buy'],
                'sell': scores['sell'],
                'total': total_score,
                'max': max_score
            },
            'indicators': {
                'sma_9': float(latest['sma_9']),
                'sma_21': float(latest['sma_21']),
                'rsi': float(latest['rsi']),
                'macd': float(latest['macd']),
                'macd_signal': float(latest['macd_signal']),
                'bb_upper': float(latest['bb_upper']),
                'bb_middle': float(latest['bb_middle']),
                'bb_lower': float(latest['bb_lower']),
                'atr': float(latest['atr']),
                'adx': float(latest['adx']),
                'stoch_k': float(latest['stoch_k']),
                'obv': float(latest['obv']),
            },
            'signals': indicator_signals
        }
    
    def run(self, timeframe='15m'):
        """Run signal generator for single timeframe."""
        logger.info(f"=== Generating signal for {self.symbol} on {timeframe} ===")
        
        df = self.fetch_data(timeframe)
        if df is None:
            return
        
        df = self.calculate_indicators(df)
        if df is None:
            return
        
        signal = self.generate_signal(df, timeframe)
        if signal:
            self._save_signal(signal)
            self._print_signal(signal)
            return signal
        
        return None
    
    def _save_signal(self, signal):
        """Save signal to database."""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('''
                INSERT INTO signals (timestamp, timeframe, signal, confidence, price, indicators)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                str(signal['timestamp']),
                signal['timeframe'],
                signal['signal'],
                signal['confidence'],
                signal['close_price'],
                json.dumps(signal['indicators'])
            ))
            conn.commit()
            conn.close()
            logger.info(f"✓ Signal saved to database")
        except Exception as e:
            logger.error(f"Error saving signal: {e}")
    
    def _print_signal(self, signal):
        """Print signal in formatted way."""
        print("\n" + "="*70)
        print(f"  RAVE/USDT SIGNAL GENERATOR - {signal['timeframe'].upper()}")
        print("="*70)
        print(f"  Time: {signal['timestamp']}")
        print(f"  Current Price: {signal['close_price']:.8f} USDT")
        print("-"*70)
        
        # Signal with confidence
        signal_color = {
            'STRONG_BUY': '🟢',
            'BUY': '🟢',
            'HOLD': '🟡',
            'SELL': '🔴',
            'STRONG_SELL': '🔴'
        }
        
        print(f"  {signal_color.get(signal['signal'], '⚪')} SIGNAL: {signal['signal']} (Confidence: {signal['confidence']:.1f}%)")
        print(f"  Score: Buy {signal['score']['buy']} | Sell {signal['score']['sell']} | Total {signal['score']['total']}")
        print("-"*70)
        
        # Indicator readings
        print("  INDICATOR SIGNALS:")
        for ind_signal in signal['signals']:
            print(f"    {ind_signal}")
        
        print("-"*70)
        print("  KEY LEVELS:")
        print(f"    SMA 9/21: {signal['indicators']['sma_9']:.8f} / {signal['indicators']['sma_21']:.8f}")
        print(f"    RSI 14: {signal['indicators']['rsi']:.2f}")
        print(f"    MACD: {signal['indicators']['macd']:.8f} | Signal: {signal['indicators']['macd_signal']:.8f}")
        print(f"    BB: {signal['indicators']['bb_lower']:.8f} - {signal['indicators']['bb_middle']:.8f} - {signal['indicators']['bb_upper']:.8f}")
        print(f"    Stoch K: {signal['indicators']['stoch_k']:.2f}")
        print(f"    ADX: {signal['indicators']['adx']:.2f}")
        print("="*70 + "\n")

if __name__ == "__main__":
    gen = RAVESignalGenerator()
    gen.run('15m')
