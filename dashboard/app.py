"""
BOTU Project - Flask Dashboard
Web interface for monitoring and controlling the trading bot
Runs on port 8050
"""
import json
import logging
from pathlib import Path
from datetime import datetime

from flask import Flask, jsonify, request, send_from_directory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static')

ROOT = Path(__file__).parent.parent
CONFIG_FILE = ROOT / "config.json"
STATE_FILE = ROOT / "state.json"
TRADES_FILE = ROOT / "trades.json"
STATUS_FILE = ROOT / "status.json"
COMMAND_FILE = ROOT / "bot" / "command.txt"


def load_json(filepath, default=None):
    """Safely load JSON file"""
    if filepath.exists():
        try:
            return json.loads(filepath.read_text(encoding='utf-8'))
        except (json.JSONDecodeError, Exception):
            pass
    return default if default else {}


@app.route('/')
def index():
    """Serve main dashboard page"""
    return send_from_directory('static', 'index.html')


@app.route('/api/status')
def api_status():
    """Get current bot status"""
    mode = request.args.get('mode', 'spot')
    
    # Load status from file (written by bot)
    status = load_json(STATUS_FILE, {})
    
    # Load config
    cfg = load_json(CONFIG_FILE, {})
    
    # Load recent trades
    trades = []
    if TRADES_FILE.exists():
        try:
            all_trades = json.loads(TRADES_FILE.read_text(encoding='utf-8'))
            trades = all_trades[-100:] if len(all_trades) > 100 else all_trades
        except:
            trades = []
    
    # Get live prices for configured symbols
    spot_prices = {}
    perp_prices = {}
    
    # Default symbols if not available
    default_spot = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT']
    default_perp = ['BTCUSDT', 'ETHUSDT']
    
    # Try to get real prices from Bybit public API
    try:
        import requests
        
        # Spot prices
        spot_syms = cfg.get('spot_symbols', default_spot)
        if isinstance(spot_syms, str) and spot_syms == 'auto':
            spot_syms = default_spot
        
        resp = requests.get('https://api-demo.bybit.com/v5/market/tickers?category=spot', timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('retCode') == 0:
                tickers = data.get('result', {}).get('list', [])
                for t in tickers:
                    sym = t.get('symbol', '')
                    if sym in spot_syms or sym in default_spot:
                        spot_prices[sym] = float(t.get('lastPrice', 0))
        
        # Perp prices
        perp_syms = cfg.get('perp_symbols', default_perp)
        if isinstance(perp_syms, str) and perp_syms == 'auto':
            perp_syms = default_perp
        
        resp = requests.get('https://api-demo.bybit.com/v5/market/tickers?category=linear', timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('retCode') == 0:
                tickers = data.get('result', {}).get('list', [])
                for t in tickers:
                    sym = t.get('symbol', '')
                    if sym in perp_syms or sym in default_perp:
                        perp_prices[sym] = float(t.get('lastPrice', 0))
    except Exception as e:
        logger.debug(f"Could not fetch live prices: {e}")
        # Use dummy prices
        spot_prices = {'BTCUSDT': 43250.5, 'ETHUSDT': 2285.3, 'SOLUSDT': 98.5}
        perp_prices = {'BTCUSDT': 43255.0, 'ETHUSDT': 2286.0}
    
    # Build response
    response = {
        'status': {
            'running': status.get('running', False),
            'daily_pnl': status.get('daily_pnl', 0),
            'spot_positions': status.get('spot_positions', {}),
            'perp_positions': status.get('perp_positions', {}),
            'usdt_balance': status.get('usdt_balance', 0),
            'last_update': status.get('last_update', '')
        },
        'balances': {'USDT': {'equity': status.get('usdt_balance', 0)}},
        'spot_prices': spot_prices,
        'perp_prices': perp_prices,
        'positions': {
            **status.get('spot_positions', {}),
            **status.get('perp_positions', {})
        },
        'config': cfg,
        'trades': trades,
        'timestamp': datetime.now().isoformat()
    }
    
    return jsonify(response)


@app.route('/api/kline/<symbol>')
def api_kline(symbol):
    """Get kline data for chart"""
    interval = request.args.get('interval', '5')
    limit = request.args.get('limit', '100')
    category = request.args.get('category', 'spot')
    
    try:
        import requests
        resp = requests.get(
            f'https://api-demo.bybit.com/v5/market/kline?category={category}&symbol={symbol}&interval={interval}&limit={limit}',
            timeout=10
        )
        
        if resp.status_code == 200:
            data = resp.json()
            if data.get('retCode') == 0:
                klines = data.get('result', {}).get('list', [])
                # Return closes and timestamps
                closes = []
                timestamps = []
                for k in reversed(klines):  # Chronological order
                    closes.append(float(k[4]))  # Close price
                    timestamps.append(int(k[0]))  # Timestamp
                
                return jsonify({
                    'symbol': symbol,
                    'closes': closes,
                    'timestamps': timestamps
                })
    except Exception as e:
        logger.error(f"Error fetching kline: {e}")
    
    # Return dummy data
    import random
    base = 43000 if 'BTC' in symbol else 2200
    closes = [base + random.uniform(-50, 50) * i for i in range(100)]
    return jsonify({
        'symbol': symbol,
        'closes': closes,
        'timestamps': list(range(len(closes)))
    })


@app.route('/api/command', methods=['POST'])
def api_command():
    """Send command to bot"""
    data = request.get_json() or {}
    command = data.get('command', '').strip()
    
    if not command:
        return jsonify({'error': 'No command provided'}), 400
    
    try:
        # Write command to file
        COMMAND_FILE.parent.mkdir(parents=True, exist_ok=True)
        COMMAND_FILE.write_text(command, encoding='utf-8')
        logger.info(f"Command sent: {command}")
        return jsonify({'success': True, 'command': command})
    except Exception as e:
        logger.error(f"Error writing command: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/set_mode', methods=['POST'])
def api_set_mode():
    """Update active modes in config"""
    data = request.get_json() or {}
    modes = data.get('modes', [])
    
    if not modes:
        return jsonify({'error': 'No modes provided'}), 400
    
    try:
        cfg = load_json(CONFIG_FILE, {})
        cfg['active_modes'] = modes
        
        CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding='utf-8')
        logger.info(f"Modes updated: {modes}")
        return jsonify({'success': True, 'modes': modes})
    except Exception as e:
        logger.error(f"Error updating modes: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/health')
def api_health():
    """Health check endpoint"""
    # Check bot heartbeat
    status = load_json(STATUS_FILE, {})
    last_heartbeat = status.get('last_heartbeat', 0)
    now = datetime.now().timestamp()
    heartbeat_age = now - last_heartbeat if last_heartbeat else 999
    
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'bot_running': status.get('running', False),
        'heartbeat_age': heartbeat_age
    })


@app.route('/api/config', methods=['GET', 'POST'])
def api_config():
    """Get or update configuration"""
    if request.method == 'GET':
        cfg = load_json(CONFIG_FILE, {})
        return jsonify(cfg)
    
    # POST: Update allowed fields only
    data = request.get_json() or {}
    
    # Allowed fields and their validators
    allowed_fields = {
        'trade_percent': (float, 1, 100),
        'take_profit_percent': (float, 0.1, 10),
        'stop_loss_percent': (float, 0.1, 10),
        'buy_threshold': (float, -10, 10),
        'sell_threshold': (float, -10, 10),
        'leverage': (int, 1, 100),
        'max_positions': (int, 1, 20),
        'cooldown_seconds': (int, 0, 3600),
        'trailing_stop_percent': (float, 0.1, 5),
        'daily_max_loss_percent': (float, 1, 50),
    }
    
    try:
        cfg = load_json(CONFIG_FILE, {})
        updates = {}
        
        for key, value in data.items():
            if key not in allowed_fields:
                return jsonify({'error': f'Field "{key}" cannot be modified'}), 400
            
            validator_type, min_val, max_val = allowed_fields[key]
            
            try:
                typed_value = validator_type(value)
            except (TypeError, ValueError):
                return jsonify({'error': f'Invalid type for "{key}"'}), 400
            
            if typed_value < min_val or typed_value > max_val:
                return jsonify({'error': f'"{key}" must be between {min_val} and {max_val}'}), 400
            
            updates[key] = typed_value
        
        # Apply updates
        cfg.update(updates)
        
        # Atomic write
        tmp_file = CONFIG_FILE.with_suffix('.tmp')
        tmp_file.write_text(json.dumps(cfg, indent=2), encoding='utf-8')
        tmp_file.replace(CONFIG_FILE)
        
        logger.info(f"Config updated: {updates}")
        return jsonify({'success': True, 'updated': updates})
    
    except Exception as e:
        logger.error(f"Error updating config: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/trades')
def api_trades():
    """Get trade history with filters"""
    limit = request.args.get('limit', 100, type=int)
    symbol = request.args.get('symbol', '')
    action = request.args.get('action', '')
    
    trades = []
    if TRADES_FILE.exists():
        try:
            all_trades = json.loads(TRADES_FILE.read_text(encoding='utf-8'))
            
            # Apply filters
            filtered = all_trades
            if symbol:
                filtered = [t for t in filtered if t.get('symbol', '') == symbol]
            if action:
                filtered = [t for t in filtered if t.get('action', '') == action]
            
            # Limit and reverse (newest first)
            trades = filtered[-limit:] if len(filtered) > limit else filtered
            trades.reverse()
        except Exception as e:
            logger.error(f"Error loading trades: {e}")
    
    return jsonify(trades)


@app.route('/api/stats')
def api_stats():
    """Get trading statistics"""
    trades = []
    if TRADES_FILE.exists():
        try:
            all_trades = json.loads(TRADES_FILE.read_text(encoding='utf-8'))
            trades = all_trades
        except:
            trades = []
    
    # Calculate stats
    total_trades = len(trades)
    winning_trades = [t for t in trades if t.get('pnl', 0) > 0]
    losing_trades = [t for t in trades if t.get('pnl', 0) <= 0]
    
    win_count = len(winning_trades)
    loss_count = len(losing_trades)
    win_rate = (win_count / total_trades * 100) if total_trades > 0 else 0
    
    total_pnl = sum(t.get('pnl', 0) for t in trades)
    avg_win = sum(t.get('pnl', 0) for t in winning_trades) / win_count if win_count > 0 else 0
    avg_loss = sum(t.get('pnl', 0) for t in losing_trades) / loss_count if loss_count > 0 else 0
    
    profit_factor = abs(sum(t.get('pnl', 0) for t in winning_trades) / sum(t.get('pnl', 0) for t in losing_trades)) if losing_trades and sum(t.get('pnl', 0) for t in losing_trades) != 0 else float('inf')
    
    # Max drawdown calculation
    running_pnl = 0
    peak_pnl = 0
    max_drawdown = 0
    for t in trades:
        running_pnl += t.get('pnl', 0)
        if running_pnl > peak_pnl:
            peak_pnl = running_pnl
        drawdown = peak_pnl - running_pnl
        if drawdown > max_drawdown:
            max_drawdown = drawdown
    
    # Today's trades
    today = datetime.now().date()
    today_trades = [t for t in trades if datetime.fromisoformat(t.get('timestamp', '2000-01-01')).date() == today]
    today_pnl = sum(t.get('pnl', 0) for t in today_trades)
    
    return jsonify({
        'total_trades': total_trades,
        'win_rate': round(win_rate, 2),
        'profit_factor': round(profit_factor, 2) if profit_factor != float('inf') else 'N/A',
        'avg_win': round(avg_win, 2),
        'avg_loss': round(avg_loss, 2),
        'max_drawdown': round(max_drawdown, 2),
        'today_trades': len(today_trades),
        'today_pnl': round(today_pnl, 2),
        'total_pnl': round(total_pnl, 2)
    })


@app.route('/api/mode', methods=['POST'])
def api_mode():
    """Update active modes"""
    data = request.get_json() or {}
    mode = data.get('mode', '')
    
    valid_modes = ['spot', 'perp', 'both']
    if mode not in valid_modes:
        return jsonify({'error': f'Mode must be one of: {valid_modes}'}), 400
    
    try:
        cfg = load_json(CONFIG_FILE, {})
        
        if mode == 'both':
            cfg['active_modes'] = ['spot', 'perp']
        elif mode == 'spot':
            cfg['active_modes'] = ['spot']
        elif mode == 'perp':
            cfg['active_modes'] = ['perp']
        
        # Atomic write
        tmp_file = CONFIG_FILE.with_suffix('.tmp')
        tmp_file.write_text(json.dumps(cfg, indent=2), encoding='utf-8')
        tmp_file.replace(CONFIG_FILE)
        
        logger.info(f"Mode updated: {mode}")
        return jsonify({'success': True, 'mode': mode})
    except Exception as e:
        logger.error(f"Error updating mode: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/panic', methods=['POST'])
def api_panic():
    """Emergency stop - close all positions"""
    try:
        COMMAND_FILE.parent.mkdir(parents=True, exist_ok=True)
        COMMAND_FILE.write_text('panic', encoding='utf-8')
        logger.warning("PANIC command sent!")
        return jsonify({'success': True, 'message': 'Panic command sent'})
    except Exception as e:
        logger.error(f"Error sending panic command: {e}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    logger.info("Starting BOTU Dashboard on port 8050...")
    app.run(host='0.0.0.0', port=8050, debug=False)
