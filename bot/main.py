"""
BOTU Project - Main Bot Loop
Core trading logic for Spot and Perpetual futures
Reads config.json, manages state, executes trades based on FOMO signals
"""
import json
import time
import logging
from pathlib import Path
from datetime import datetime

from bot.store import load_state, save_state, add_trade, reset_daily_if_needed, load_trades
from bot.signals import analyze
from bot.risk import (
    position_size, calculate_perp_position_size, daily_loss_exceeded,
    should_take_profit, should_stop_loss, check_trailing_stop,
    check_liquidation_risk, calculate_fomo_score
)
from bot.exchange import BybitClient
from bot.paper import PaperClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

ROOT = Path(__file__).parent.parent
CONFIG_FILE = ROOT / "config.json"
COMMAND_FILE = ROOT / "bot" / "command.txt"
STATUS_FILE = ROOT / "status.json"


def load_config():
    """Load configuration from config.json"""
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding='utf-8'))
        except (json.JSONDecodeError, Exception) as e:
            logger.error(f"Error loading config: {e}")
    # Default config
    return {
        'base_url': 'https://api-demo.bybit.com',
        'paper_mode': True,
        'market_type': 'spot',
        'trade_percent': 10,
        'daily_max_loss_percent': 15,
        'take_profit_percent': 1.5,
        'stop_loss_percent': 1.0,
        'buy_threshold': 2,
        'sell_threshold': -2,
        'poll_seconds': 10,
        'paper_balance': 10000,
        'max_positions': 5,
        'strategy': 'fomo_scalper'
    }


def get_available_symbols(client, cfg, category='spot'):
    """Get top symbols by volume"""
    symbol_filter = cfg.get('symbol_filter', 'USDT')
    top_n = cfg.get('top_symbols', 20)
    
    tickers = client.get_tickers_public(category)
    
    # Filter and sort by volume
    filtered = []
    for t in tickers:
        symbol = t.get('symbol', '')
        if symbol_filter and symbol_filter not in symbol:
            continue
        try:
            vol = float(t.get('volume24h', 0))
            price = float(t.get('lastPrice', 0))
            if price > 0 and vol > 0:
                filtered.append((symbol, vol))
        except (ValueError, TypeError):
            continue
    
    # Sort by volume descending
    filtered.sort(key=lambda x: x[1], reverse=True)
    
    return [s[0] for s in filtered[:top_n]]


def process_command(cmd, state, cfg, client):
    """Process manual command from dashboard"""
    cmd = cmd.strip().lower()
    
    if cmd == 'stop':
        state['running'] = False
        logger.info("Bot stopped by command")
        return True
    
    elif cmd == 'start' or cmd.startswith('start '):
        state['running'] = True
        if 'perp' in cmd:
            if 'perp' not in cfg.get('active_modes', []):
                cfg['active_modes'] = cfg.get('active_modes', []) + ['perp']
        elif 'both' in cmd:
            cfg['active_modes'] = ['spot', 'perp']
        else:
            if 'spot' not in cfg.get('active_modes', []):
                cfg['active_modes'] = cfg.get('active_modes', []) + ['spot']
        logger.info(f"Bot started with modes: {cfg['active_modes']}")
        return True
    
    elif cmd.startswith('buy '):
        symbol = cmd.split()[1].upper()
        state['manual_buy'] = symbol
        logger.info(f"Manual buy command for {symbol}")
        return True
    
    elif cmd.startswith('sell '):
        symbol = cmd.split()[1].upper()
        state['manual_sell'] = symbol
        logger.info(f"Manual sell command for {symbol}")
        return True
    
    # A9: CLOSE komutu desteği
    elif cmd.startswith('close '):
        symbol = cmd.split()[1].upper()
        state['manual_close'] = symbol
        logger.info(f"Manual close command for {symbol}")
        return True
    
    elif cmd == 'hedge':
        state['hedge_mode'] = not state.get('hedge_mode', True)
        logger.info(f"Hedge mode toggled to {state['hedge_mode']}")
        return True
    
    elif cmd == 'unwind':
        # Close all positions
        state['unwind_all'] = True
        logger.info("Unwind all positions commanded")
        return True
    
    elif cmd == 'panic':
        # B10: Panic - tüm pozisyonları kapat ve dur
        state['panic_close'] = True
        logger.info("PANIC command received - closing all positions")
        return True
    
    return False


def run_spot_trading(client, cfg, state, symbol, usdt):
    """Execute spot trading logic for a single symbol"""
    # Get kline data
    klines = client.klines(symbol, interval='5', limit=200, category='spot')
    
    if not klines or len(klines) < 30:
        return None
    
    # Analyze
    analysis = analyze(klines, cfg)
    if not analysis:
        return None
    
    price = analysis['price']
    fomo_score = calculate_fomo_score(analysis, cfg)
    
    # Check daily loss limit
    if daily_loss_exceeded(state, usdt, cfg):
        logger.warning(f"Daily loss limit exceeded, no new trades")
        return {'symbol': symbol, 'price': price, 'score': fomo_score, 'action': 'BLOCKED'}
    
    # Check existing position
    positions = state.get('spot_positions', {})
    
    if symbol not in positions:
        # No position - check for buy signal
        active_count = len(positions)
        max_positions = cfg.get('max_positions', 5)
        buy_threshold = cfg.get('buy_threshold', 2)
        
        if active_count < max_positions and fomo_score >= buy_threshold:
            # BUY signal
            trade_pct = cfg.get('trade_percent', 10)
            qty = position_size(usdt, price, trade_pct, leverage=1)
            
            if qty > 0:
                result = client.market_order(symbol, 'Buy', qty, category='spot')
                
                if result.get('retCode') == 0:
                    # Record position
                    positions[symbol] = {
                        'entry': price,
                        'qty': qty,
                        'side': 'Buy',
                        'highest': price
                    }
                    state['spot_positions'] = positions
                    
                    # Log trade
                    add_trade({
                        'symbol': symbol,
                        'action': 'BUY',
                        'price': price,
                        'qty': qty,
                        'score': fomo_score,
                        'market': 'spot'
                    })
                    
                    logger.info(f"SPOT BUY {symbol} @ {price} qty={qty} score={fomo_score:.2f}")
                    return {'symbol': symbol, 'price': price, 'score': fomo_score, 'action': 'BUY'}
    else:
        # Have position - check exit conditions
        pos = positions[symbol]
        entry = pos['entry']
        
        tp_cfg = cfg.get('take_profit_percent', 1.5)
        sl_cfg = cfg.get('stop_loss_percent', 1.0)
        sell_threshold = cfg.get('sell_threshold', -2)
        
        reason = None
        
        # Take profit
        if should_take_profit(entry, price, cfg, 'Buy'):
            reason = 'TAKE_PROFIT'
        
        # Stop loss
        elif should_stop_loss(entry, price, cfg, 'Buy'):
            reason = 'STOP_LOSS'
        
        # Trailing stop
        elif check_trailing_stop(pos, price, cfg):
            reason = 'TRAILING_STOP'
        
        # Signal reversal
        elif fomo_score <= sell_threshold:
            reason = 'SIGNAL'
        
        if reason:
            # SELL
            qty = pos['qty']
            result = client.market_order(symbol, 'Sell', qty, category='spot')
            
            if result.get('retCode') == 0:
                # Calculate PnL
                pnl = (price - entry) * qty
                state['daily_pnl'] = state.get('daily_pnl', 0) + pnl
                
                # Remove position
                del positions[symbol]
                state['spot_positions'] = positions
                
                # Log trade
                add_trade({
                    'symbol': symbol,
                    'action': 'SELL',
                    'price': price,
                    'qty': qty,
                    'entry': entry,
                    'pnl': pnl,
                    'reason': reason,
                    'market': 'spot'
                })
                
                logger.info(f"SPOT SELL {symbol} @ {price} qty={qty} PnL={pnl:.2f} reason={reason}")
                return {'symbol': symbol, 'price': price, 'score': fomo_score, 'action': 'SELL', 'pnl': pnl}
        
        # Update highest for trailing stop
        if price > pos.get('highest', entry):
            pos['highest'] = price
    
    return {'symbol': symbol, 'price': price, 'score': fomo_score, 'action': 'HOLD'}


def run_perp_trading(client, cfg, state, symbol, usdt):
    """Execute perpetual futures trading logic for a single symbol"""
    # Get kline data
    klines = client.klines(symbol, interval='5', limit=200, category='linear')
    
    if not klines or len(klines) < 30:
        return None
    
    # Analyze
    analysis = analyze(klines, cfg)
    if not analysis:
        return None
    
    price = analysis['price']
    fomo_score = calculate_fomo_score(analysis, cfg)
    
    # Check daily loss limit
    if daily_loss_exceeded(state, usdt, cfg):
        return {'symbol': symbol, 'price': price, 'score': fomo_score, 'action': 'BLOCKED'}
    
    positions = state.get('perp_positions', {})
    leverage = cfg.get('perp_settings', {}).get('leverage', 10)
    
    if symbol not in positions:
        # No position - check for entry
        active_count = len(positions)
        max_positions = cfg.get('max_positions', 5)
        buy_threshold = cfg.get('buy_threshold', 2)
        sell_threshold = cfg.get('sell_threshold', -2)
        
        if active_count >= max_positions:
            return {'symbol': symbol, 'price': price, 'score': fomo_score, 'action': 'MAX_POSITIONS'}
        
        side = None
        if fomo_score >= buy_threshold:
            side = 'Buy'  # LONG
        elif fomo_score <= sell_threshold:
            side = 'Sell'  # SHORT
        
        if side:
            trade_pct = cfg.get('trade_percent', 10)
            qty = calculate_perp_position_size(usdt, price, trade_pct, leverage)
            
            if qty > 0:
                position_idx = 1 if side == 'Buy' else 2  # Hedge mode
                result = client.market_order(symbol, side, qty, category='linear', position_idx=position_idx)
                
                if result.get('retCode') == 0:
                    positions[symbol] = {
                        'entry': price,
                        'qty': qty,
                        'side': side,
                        'highest': price,
                        'lowest': price
                    }
                    state['perp_positions'] = positions
                    
                    add_trade({
                        'symbol': symbol,
                        'action': f'OPEN_{side}',
                        'price': price,
                        'qty': qty,
                        'score': fomo_score,
                        'market': 'perp',
                        'leverage': leverage
                    })
                    
                    logger.info(f"PERP {side} {symbol} @ {price} qty={qty} lev={leverage} score={fomo_score:.2f}")
                    return {'symbol': symbol, 'price': price, 'score': fomo_score, 'action': f'OPEN_{side}'}
    else:
        # Have position - check exit
        pos = positions[symbol]
        entry = pos['entry']
        side = pos['side']
        
        reason = None
        
        # Take profit / Stop loss based on side
        if should_take_profit(entry, price, cfg, side):
            reason = 'TAKE_PROFIT'
        elif should_stop_loss(entry, price, cfg, side):
            reason = 'STOP_LOSS'
        
        # Liquidation risk
        elif check_liquidation_risk(entry, price, leverage, side):
            reason = 'LIQUIDATION_RISK'
        
        # Trailing stop
        elif check_trailing_stop(pos, price, cfg):
            reason = 'TRAILING_STOP'
        
        # Signal reversal
        elif (side == 'Buy' and fomo_score <= sell_threshold) or \
             (side == 'Sell' and fomo_score >= buy_threshold):
            reason = 'SIGNAL'
        
        if reason:
            qty = pos['qty']
            position_idx = 1 if side == 'Buy' else 2
            
            result = client.close_position(symbol, side, qty, category='linear', position_idx=position_idx)
            
            if result.get('retCode') == 0:
                # Calculate PnL (CANLI: No leverage multiplication)
                if side == 'Buy':
                    pnl = (price - entry) * qty
                else:
                    pnl = (entry - price) * qty
                
                state['daily_pnl'] = state.get('daily_pnl', 0) + pnl
                
                del positions[symbol]
                state['perp_positions'] = positions
                
                add_trade({
                    'symbol': symbol,
                    'action': f'CLOSE_{side}',
                    'price': price,
                    'qty': qty,
                    'entry': entry,
                    'pnl': pnl,
                    'reason': reason,
                    'market': 'perp'
                })
                
                logger.info(f"PERP CLOSE {side} {symbol} @ {price} qty={qty} PnL={pnl:.2f} reason={reason}")
                return {'symbol': symbol, 'price': price, 'score': fomo_score, 'action': f'CLOSE_{side}', 'pnl': pnl}
        
        # Update highest/lowest for trailing stop
        if side == 'Buy':
            if price > pos.get('highest', entry):
                pos['highest'] = price
        else:
            if price < pos.get('lowest', entry):
                pos['lowest'] = price
    
    return {'symbol': symbol, 'price': price, 'score': fomo_score, 'action': 'HOLD'}


def run_once(client, cfg, state, spot_symbols, perp_symbols):
    """Single iteration of trading loop"""
    # Reset daily PnL if new day
    reset_daily_if_needed(state)
    
    # Process manual commands
    if state.get('manual_buy'):
        symbol = state['manual_buy']
        # Simple manual buy logic
        ticker = client.ticker(symbol, 'spot')
        if ticker:
            price = float(ticker.get('lastPrice', 0))
            usdt_balance = client.balance().get('USDT', {}).get('equity', 0)
            qty = position_size(usdt_balance, price, cfg.get('trade_percent', 10))
            result = client.market_order(symbol, 'Buy', qty, category='spot')
            if result and result.get('retCode') == 0:
                logger.info(f"Manual BUY {symbol} executed")
        state.pop('manual_buy', None)
    
    if state.get('manual_sell'):
        symbol = state['manual_sell']
        if symbol in state.get('spot_positions', {}):
            pos = state['spot_positions'][symbol]
            ticker = client.ticker(symbol, 'spot')
            if ticker:
                price = float(ticker.get('lastPrice', 0))
                result = client.market_order(symbol, 'Sell', pos['qty'], category='spot')
                if result and result.get('retCode') == 0:
                    pnl = (price - pos['entry']) * pos['qty']
                    state['daily_pnl'] += pnl
                    del state['spot_positions'][symbol]
                    logger.info(f"Manual SELL {symbol} executed, PnL={pnl}")
        state.pop('manual_sell', None)
    
    # A9: CLOSE komutu işleme
    if state.get('manual_close'):
        symbol = state['manual_close']
        # Spot pozisyonunu kapat
        if symbol in state.get('spot_positions', {}):
            pos = state['spot_positions'][symbol]
            ticker = client.ticker(symbol, 'spot')
            if ticker:
                price = float(ticker.get('lastPrice', 0))
                result = client.market_order(symbol, 'Sell', pos['qty'], category='spot')
                if result and result.get('retCode') == 0:
                    pnl = (price - pos['entry']) * pos['qty']
                    state['daily_pnl'] += pnl
                    del state['spot_positions'][symbol]
                    add_trade({'symbol': symbol, 'action': 'MANUAL_CLOSE', 'pnl': pnl, 'market': 'spot'})
                    logger.info(f"Manual CLOSE spot {symbol} executed, PnL={pnl}")
        # Perp pozisyonunu kapat
        if symbol in state.get('perp_positions', {}):
            pos = state['perp_positions'][symbol]
            ticker = client.ticker(symbol, 'linear')
            if ticker:
                price = float(ticker.get('lastPrice', 0))
                position_idx = 1 if pos['side'] == 'Buy' else 2
                result = client.close_position(symbol, pos['side'], pos['qty'], category='linear', position_idx=position_idx)
                if result and result.get('retCode') == 0:
                    if pos['side'] == 'Buy':
                        pnl = (price - pos['entry']) * pos['qty']
                    else:
                        pnl = (pos['entry'] - price) * pos['qty']
                    state['daily_pnl'] += pnl
                    del state['perp_positions'][symbol]
                    add_trade({'symbol': symbol, 'action': 'MANUAL_CLOSE', 'pnl': pnl, 'market': 'perp'})
                    logger.info(f"Manual CLOSE perp {symbol} executed, PnL={pnl}")
        state.pop('manual_close', None)
    
    # B10: PANIC komutu - tüm pozisyonları kapat
    if state.get('panic_close'):
        logger.warning("PANIC: Closing all positions...")
        for sym in list(state.get('spot_positions', {}).keys()):
            pos = state['spot_positions'][sym]
            ticker = client.ticker(sym, 'spot')
            if ticker:
                price = float(ticker.get('lastPrice', 0))
                result = client.market_order(sym, 'Sell', pos['qty'], category='spot')
                if result and result.get('retCode') == 0:
                    pnl = (price - pos['entry']) * pos['qty']
                    state['daily_pnl'] += pnl
                    add_trade({'symbol': sym, 'action': 'PANIC_CLOSE', 'pnl': pnl, 'market': 'spot'})
        state['spot_positions'] = {}
        
        for sym in list(state.get('perp_positions', {}).keys()):
            pos = state['perp_positions'][sym]
            ticker = client.ticker(sym, 'linear')
            if ticker:
                price = float(ticker.get('lastPrice', 0))
                position_idx = 1 if pos['side'] == 'Buy' else 2
                result = client.close_position(sym, pos['side'], pos['qty'], category='linear', position_idx=position_idx)
                if result and result.get('retCode') == 0:
                    if pos['side'] == 'Buy':
                        pnl = (price - pos['entry']) * pos['qty']
                    else:
                        pnl = (pos['entry'] - price) * pos['qty']
                    state['daily_pnl'] += pnl
                    add_trade({'symbol': sym, 'action': 'PANIC_CLOSE', 'pnl': pnl, 'market': 'perp'})
        state['perp_positions'] = {}
        state['running'] = False
        state.pop('panic_close', None)
        logger.warning("PANIC: All positions closed, bot stopped")
    
    if state.get('unwind_all'):
        # Close all positions
        for symbol in list(state.get('spot_positions', {}).keys()):
            pos = state['spot_positions'][symbol]
            ticker = client.ticker(symbol, 'spot')
            if ticker:
                price = float(ticker.get('lastPrice', 0))
                client.market_order(symbol, 'Sell', pos['qty'], category='spot')
                pnl = (price - pos['entry']) * pos['qty']
                state['daily_pnl'] += pnl
                add_trade({'symbol': symbol, 'action': 'UNWIND', 'pnl': pnl, 'market': 'spot'})
        state['spot_positions'] = {}
        
        for symbol in list(state.get('perp_positions', {}).keys()):
            pos = state['perp_positions'][symbol]
            position_idx = 1 if pos['side'] == 'Buy' else 2
            client.close_position(symbol, pos['side'], pos['qty'], category='linear', position_idx=position_idx)
            ticker = client.ticker(symbol, 'linear')
            if ticker:
                price = float(ticker.get('lastPrice', 0))
                if pos['side'] == 'Buy':
                    pnl = (price - pos['entry']) * pos['qty']
                else:
                    pnl = (pos['entry'] - price) * pos['qty']
                state['daily_pnl'] += pnl
                add_trade({'symbol': symbol, 'action': 'UNWIND', 'pnl': pnl, 'market': 'perp'})
        state['perp_positions'] = {}
        
        state.pop('unwind_all', None)
        logger.info("All positions unwound")
    
    # Get USDT balance
    balances = client.balance()
    usdt = balances.get('USDT', {}).get('equity', 0)
    
    results = []
    
    # Spot trading
    if 'spot' in cfg.get('active_modes', ['spot']):
        for symbol in spot_symbols:
            try:
                result = run_spot_trading(client, cfg, state, symbol, usdt)
                if result:
                    results.append(result)
            except Exception as e:
                logger.error(f"Error in spot trading for {symbol}: {e}")
    
    # Perp trading
    if 'perp' in cfg.get('active_modes', []):
        for symbol in perp_symbols:
            try:
                result = run_perp_trading(client, cfg, state, symbol, usdt)
                if result:
                    results.append(result)
            except Exception as e:
                logger.error(f"Error in perp trading for {symbol}: {e}")
    
    return {
        'usdt_balance': usdt,
        'positions': {
            'spot': state.get('spot_positions', {}),
            'perp': state.get('perp_positions', {})
        },
        'daily_pnl': state.get('daily_pnl', 0),
        'results': results
    }


def main():
    """Main bot entry point"""
    logger.info("=" * 60)
    logger.info("BOTU Trading Bot Starting...")
    logger.info("=" * 60)
    
    # Load config
    cfg = load_config()
    logger.info(f"Config loaded: paper_mode={cfg.get('paper_mode')}, market_type={cfg.get('market_type')}")
    
    # Load state
    state = load_state()
    logger.info(f"State loaded: running={state.get('running')}, daily_pnl={state.get('daily_pnl')}")
    
    # Create client
    if cfg.get('paper_mode', True):
        client = PaperClient(
            base_url=cfg.get('base_url', 'https://api-demo.bybit.com'),
            paper_balance=cfg.get('paper_balance', 10000)
        )
        logger.info("Paper trading mode enabled")
    else:
        # Real trading - need API keys
        import os
        api_key = os.environ.get('BYBIT_API_KEY', '')
        api_secret = os.environ.get('BYBIT_API_SECRET', '')
        
        if not api_key or not api_secret:
            logger.warning("No API keys found, falling back to paper mode")
            client = PaperClient(base_url=cfg.get('base_url'), paper_balance=cfg.get('paper_balance', 10000))
        else:
            client = BybitClient(
                api_key=api_key,
                api_secret=api_secret,
                base_url=cfg.get('base_url', 'https://api.bybit.com')
            )
            logger.info("Real trading mode enabled")
            
            # Set leverage and margin mode for perp
            if 'perp' in cfg.get('active_modes', []):
                perp_cfg = cfg.get('perp_settings', {})
                client.set_margin_mode(perp_cfg.get('margin_mode', 'cross'), category='linear')
    
    # Initialize symbols
    spot_symbols = []
    perp_symbols = []
    last_symbol_refresh = 0
    
    # Main loop
    while True:
        try:
            # Check for commands
            if COMMAND_FILE.exists():
                try:
                    cmd = COMMAND_FILE.read_text(encoding='utf-8').strip()
                    if cmd:
                        process_command(cmd, state, cfg, client)
                        COMMAND_FILE.unlink()  # Delete after reading
                except Exception as e:
                    logger.error(f"Error reading command file: {e}")
            
            # Refresh symbols every 5 minutes
            now = time.time()
            if now - last_symbol_refresh > 300:
                if cfg.get('spot_symbols') == 'auto':
                    spot_symbols = get_available_symbols(client, cfg, 'spot')
                    logger.info(f"Refreshed {len(spot_symbols)} spot symbols")
                else:
                    spot_symbols = cfg.get('spot_symbols', ['BTCUSDT', 'ETHUSDT'])
                
                if cfg.get('perp_symbols') == 'auto':
                    perp_symbols = get_available_symbols(client, cfg, 'linear')
                    logger.info(f"Refreshed {len(perp_symbols)} perp symbols")
                else:
                    perp_symbols = cfg.get('perp_symbols', ['BTCUSDT', 'ETHUSDT'])
                
                last_symbol_refresh = now
            
            # Run trading loop if active
            if state.get('running', True):
                snapshot = run_once(client, cfg, state, spot_symbols, perp_symbols)
                
                # Save state
                save_state(state)
                
                # Write status for dashboard with heartbeat
                STATUS_FILE.write_text(json.dumps({
                    'timestamp': datetime.now().isoformat(),
                    'running': state.get('running', True),
                    'daily_pnl': state.get('daily_pnl', 0),
                    'spot_positions': state.get('spot_positions', {}),
                    'perp_positions': state.get('perp_positions', {}),
                    'usdt_balance': snapshot.get('usdt_balance', 0),
                    'last_update': datetime.now().isoformat(),
                    'last_heartbeat': datetime.now().timestamp()
                }, indent=2), encoding='utf-8')
            else:
                logger.info("Bot is stopped, waiting...")
            
            # Sleep
            time.sleep(cfg.get('poll_seconds', 10))
            
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
            state['running'] = False
            save_state(state)
            break
        except Exception as e:
            logger.error(f"Error in main loop: {e}", exc_info=True)
            time.sleep(5)


if __name__ == '__main__':
    main()
