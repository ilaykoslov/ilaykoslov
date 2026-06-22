"""
Multi-Timeframe Signal Generator for RAVE/USDT
Generates signals across multiple timeframes and provides unified recommendation
"""

import sys
from datetime import datetime
from raveusdt_signal_generator_v2 import RAVESignalGenerator
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MultiTimeframeAnalyzer:
    def __init__(self, symbol='RAVE/USDT'):
        self.symbol = symbol
        self.generator = RAVESignalGenerator(symbol)
        self.timeframes = ['5m', '15m', '1h', '4h']
        self.signals = {}
    
    def run(self):
        """Run signal generation for all timeframes."""
        print("\n" + "="*80)
        print(f"  RAVE/USDT MULTI-TIMEFRAME ANALYSIS")
        print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80 + "\n")
        
        for timeframe in self.timeframes:
            try:
                signal = self.generator.run(timeframe)
                if signal:
                    self.signals[timeframe] = signal
            except Exception as e:
                logger.error(f"Error processing {timeframe}: {e}")
        
        # Generate unified recommendation
        if self.signals:
            self._generate_recommendation()
    
    def _generate_recommendation(self):
        """Analyze all timeframe signals and generate unified recommendation."""
        print("\n" + "="*80)
        print("  UNIFIED MULTI-TIMEFRAME RECOMMENDATION")
        print("="*80)
        
        signal_counts = {'STRONG_BUY': 0, 'BUY': 0, 'HOLD': 0, 'SELL': 0, 'STRONG_SELL': 0}
        total_confidence = 0
        
        # Count signals
        for timeframe, signal in self.signals.items():
            signal_counts[signal['signal']] += 1
            total_confidence += signal['confidence']
        
        avg_confidence = total_confidence / len(self.signals)
        
        # Determine unified signal
        if signal_counts['STRONG_BUY'] >= 3:
            unified = 'STRONG_BUY'
        elif signal_counts['STRONG_BUY'] + signal_counts['BUY'] >= 3:
            unified = 'BUY'
        elif signal_counts['STRONG_SELL'] >= 3:
            unified = 'STRONG_SELL'
        elif signal_counts['STRONG_SELL'] + signal_counts['SELL'] >= 3:
            unified = 'SELL'
        else:
            unified = 'HOLD'
        
        # Print summary
        print(f"\n  📊 SIGNAL DISTRIBUTION:")
        print(f"     🟢 STRONG_BUY: {signal_counts['STRONG_BUY']} | 🟢 BUY: {signal_counts['BUY']}")
        print(f"     🟡 HOLD: {signal_counts['HOLD']}")
        print(f"     🔴 SELL: {signal_counts['SELL']} | 🔴 STRONG_SELL: {signal_counts['STRONG_SELL']}")
        print(f"\n  📈 AVERAGE CONFIDENCE: {avg_confidence:.1f}%")
        print(f"\n  ⚡ UNIFIED RECOMMENDATION: {unified}")
        
        # Timeframe breakdown
        print(f"\n  📌 TIMEFRAME BREAKDOWN:")
        for tf in self.timeframes:
            if tf in self.signals:
                sig = self.signals[tf]
                print(f"     {tf.ljust(5)} → {sig['signal'].ljust(12)} ({sig['confidence']:.1f}%)")
        
        # Risk assessment
        print(f"\n  ⚠️  RISK ASSESSMENT:")
        if 'HOLD' in [self.signals[tf]['signal'] for tf in self.signals if tf in self.signals]:
            print(f"     ⚠️  Mixed signals on some timeframes - proceed with caution")
        
        if avg_confidence < 50:
            print(f"     ⚠️  Low average confidence - wait for stronger confirmation")
        
        if signal_counts['HOLD'] >= 2:
            print(f"     ⚠️  Multiple HOLD signals - trend unclear")
        
        print("\n" + "="*80)
        print(f"  Analysis completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80 + "\n")

if __name__ == "__main__":
    try:
        analyzer = MultiTimeframeAnalyzer('RAVE/USDT')
        analyzer.run()
    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
