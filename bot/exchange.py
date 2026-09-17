"""
BOTU Project - Bybit V5 API Client
Handles REST API communication with Bybit V5
Includes: signing, rate limiting, retry logic, error handling
DUZELTME: Public endpoint'lerde auth header göndermeme (10004 hatası önleme)
CANLI: Hedge modda positionIdx zorunluluğu, close_position fallback
"""
import hmac
import hashlib
import time
import logging
from urllib.parse import urlencode
from datetime import datetime

try:
    import requests
except ImportError:
    requests = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RateLimiter:
    """Sliding window rate limiter for Bybit API (120 requests per 60 seconds)"""
    
    def __init__(self, max_requests=120, window_seconds=60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = []
    
    def wait_if_needed(self):
        """Wait if rate limit would be exceeded"""
        now = time.time()
        # Remove old requests outside window
        self.requests = [t for t in self.requests if now - t < self.window_seconds]
        
        if len(self.requests) >= self.max_requests:
            sleep_time = self.window_seconds - (now - self.requests[0]) + 0.5
            if sleep_time > 0:
                logger.warning(f"Rate limit reached, sleeping {sleep_time:.1f}s")
                time.sleep(sleep_time)
                self.requests = []
        
        self.requests.append(time.time())


class BybitClient:
    """Bybit V5 API Client"""
    
    VALID_INTERVALS = ['1', '3', '5', '15', '30', '60', '120', '240', '360', '720', 'D', 'W', 'M']
    
    def __init__(self, api_key='', api_secret='', base_url='https://api-demo.bybit.com'):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip('/')
        self.rate_limiter = RateLimiter()
        self.symbol_cache = {}
        self.symbol_cache_time = 0
    
    def _sign(self, params, ts):
        """Create HMAC-SHA256 signature"""
        if not self.api_secret:
            return ''
        
        param_str = f"{ts}{self.api_key}{self.recv_window}{params}"
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            param_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _request(self, method, path, params=None, auth=True):
        """Make HTTP request to Bybit API"""
        if requests is None:
            logger.error("requests library not installed")
            return {'retCode': -1, 'retMsg': 'requests library not installed', 'result': {}}
        
        ts = str(int(time.time() * 1000))
        self.recv_window = '5000'
        
        # DUZELTME: Public endpoint'lerde auth=False
        public_paths = ['/v5/market/kline', '/v5/market/tickers', '/v5/market/instruments-info']
        if path in public_paths:
            auth = False
        
        headers = {}
        
        if auth and self.api_key and self.api_secret:
            if method == 'GET':
                query_string = urlencode(params) if params else ''
                signature = self._sign(query_string, ts)
            else:  # POST
                query_string = urlencode(params) if params else ''
                signature = self._sign(query_string, ts)
            
            headers.update({
                'X-BAPI-API-KEY': self.api_key,
                'X-BAPI-SIGN': signature,
                'X-BAPI-SIGN-TYPE': '2',
                'X-BAPI-TIMESTAMP': ts,
                'X-BAPI-RECV-WINDOW': self.recv_window,
                'Content-Type': 'application/json'
            })
        
        url = f"{self.base_url}{path}"
        if params and method == 'GET':
            url += f"?{urlencode(params)}"
        
        # Retry logic with exponential backoff
        max_retries = 3
        for attempt in range(max_retries):
            try:
                self.rate_limiter.wait_if_needed()
                
                if method == 'GET':
                    resp = requests.get(url, headers=headers, timeout=10)
                else:
                    import json
                    resp = requests.post(url, headers=headers, json=params or {}, timeout=10)
                
                resp.raise_for_status()
                result = resp.json()
                
                ret_code = result.get('retCode', 0)
                if ret_code != 0:
                    # Retry on specific errors
                    if ret_code in [10001, 10006, 10019] and attempt < max_retries - 1:
                        sleep_time = 2 ** attempt
                        logger.warning(f"Bybit error {ret_code}, retrying in {sleep_time}s")
                        time.sleep(sleep_time)
                        continue
                    
                    logger.warning(f"Bybit API error: {ret_code} - {result.get('retMsg', '')}")
                
                return result
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code in [429, 500, 502, 503] and attempt < max_retries - 1:
                    sleep_time = 2 ** attempt
                    logger.warning(f"HTTP {e.response.status_code}, retrying in {sleep_time}s")
                    time.sleep(sleep_time)
                    continue
                logger.error(f"HTTP error: {e}")
                return {'retCode': -1, 'retMsg': str(e), 'result': {}}
                
            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
                if attempt < max_retries - 1:
                    sleep_time = 2 ** attempt
                    logger.warning(f"Connection error, retrying in {sleep_time}s")
                    time.sleep(sleep_time)
                    continue
                logger.error(f"Connection error: {e}")
                return {'retCode': -1, 'retMsg': str(e), 'result': {}}
                
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                return {'retCode': -1, 'retMsg': str(e), 'result': {}}
        
        return {'retCode': -1, 'retMsg': 'Max retries exceeded', 'result': {}}
    
    def klines(self, symbol, interval='5', limit=200, category='spot'):
        """Get kline/candlestick data"""
        # HATA-2: Interval validasyonu
        if interval not in self.VALID_INTERVALS:
            logger.warning(f"Invalid interval {interval}, using '5'")
            interval = '5'
        
        # HATA-2: Limit aralığı kontrolü
        limit = max(1, min(limit, 200))
        
        params = {
            'category': category,
            'symbol': symbol,
            'interval': interval,
            'limit': limit
        }
        
        result = self._request('GET', '/v5/market/kline', params, auth=False)
        
        if result.get('retCode') == 0 and result.get('result'):
            klines = result['result'].get('list', [])
            # Reverse to get chronological order
            return list(reversed(klines))
        
        return []
    
    def ticker(self, symbol, category='spot'):
        """Get latest ticker price"""
        params = {
            'category': category,
            'symbol': symbol
        }
        
        result = self._request('GET', '/v5/market/tickers', params, auth=False)
        
        if result.get('retCode') == 0 and result.get('result'):
            tickers = result['result'].get('list', [])
            if tickers:
                return tickers[0]
        
        # HATA-3: Ticker boş geldiğinde None yerine hata
        logger.warning(f"No ticker data for {symbol}")
        return None
    
    def balance(self, account_type='UNIFIED'):
        """Get wallet balance"""
        params = {'accountType': account_type}
        result = self._request('GET', '/v5/account/wallet-balance', params, auth=True)
        
        if result.get('retCode') == 0 and result.get('result'):
            accounts = result['result'].get('list', [])
            if accounts:
                coins = accounts[0].get('coin', [])
                balances = {}
                for coin_data in coins:
                    coin = coin_data.get('coin', 'USDT')
                    # HATA-4: Bakiye parse crash koruması
                    try:
                        equity = float(coin_data.get('walletBalance', 0))
                        available = float(coin_data.get('availableToWithdraw', 0))
                        balances[coin] = {
                            'equity': equity,
                            'available': available
                        }
                    except (ValueError, TypeError):
                        balances[coin] = {'equity': 0, 'available': 0}
                return balances
        
        return {'USDT': {'equity': 0, 'available': 0}}
    
    def market_order(self, symbol, side, qty, category='spot', position_idx=None, take_profit=None, stop_loss=None):
        """Place market order with optional TP/SL (A2: Server-side TP/SL)"""
        # A8: MIN NOTIONAL & QTY=0 KORUMASI
        if qty <= 0:
            logger.warning(f"SKIP: qty çok küçük ({qty})")
            return None
        
        # CANLI: Perp emrinde qty string + hedge positionIdx
        if category == 'linear':
            # HATA-5: Qty quantization for perp
            qty = str(round(qty, 3))  # Simplified quantization
            if position_idx is None:
                position_idx = 1 if side == 'Buy' else 2  # CANLI: Hedge mode positionIdx
        else:
            qty = str(qty)
        
        params = {
            'category': category,
            'symbol': symbol,
            'side': side,
            'orderType': 'Market',
            'qty': qty,
            'timeInForce': 'IOC'
        }
        
        if position_idx is not None and category == 'linear':
            params['positionIdx'] = position_idx
        
        # A2: Server-side TP/SL for perp
        if category == 'linear' and take_profit and stop_loss:
            params['takeProfit'] = str(take_profit)
            params['stopLoss'] = str(stop_loss)
            params['tpslMode'] = 'Full'
        
        result = self._request('POST', '/v5/order/create', params, auth=True)
        return result
    
    def set_leverage(self, symbol, leverage, category='linear'):
        """Set leverage for perpetual futures"""
        params = {
            'category': category,
            'symbol': symbol,
            'buyLeverage': str(leverage),
            'sellLeverage': str(leverage)
        }
        result = self._request('POST', '/v5/position/set-leverage', params, auth=True)
        return result
    
    def set_margin_mode(self, margin_mode, category='linear'):
        """Set margin mode (cross/isolated)"""
        params = {
            'category': category,
            'setMarginMode': margin_mode
        }
        result = self._request('POST', '/v5/account/set-margin-mode', params, auth=True)
        return result
    
    def close_position(self, symbol, side, qty, category='linear', position_idx=None):
        """Close position with reduceOnly order"""
        # CANLI: Hedge modda positionIdx zorunlu
        if position_idx is None:
            position_idx = 1 if side == 'Buy' else 2
        
        params = {
            'category': category,
            'symbol': symbol,
            'side': 'Sell' if side == 'Buy' else 'Buy',  # Opposite side to close
            'orderType': 'Market',
            'qty': str(round(qty, 3)),
            'timeInForce': 'IOC',
            'reduceOnly': True,
            'positionIdx': position_idx
        }
        
        result = self._request('POST', '/v5/order/create', params, auth=True)
        
        # CANLI: close_position fallback - hata verirse market_order ile kapat
        if result.get('retCode') != 0:
            logger.warning(f"close_position failed, trying market_order fallback")
            fallback_params = {
                'category': category,
                'symbol': symbol,
                'side': 'Sell' if side == 'Buy' else 'Buy',
                'orderType': 'Market',
                'qty': str(round(qty, 3)),
                'timeInForce': 'IOC',
                'positionIdx': position_idx
            }
            result = self._request('POST', '/v5/order/create', fallback_params, auth=True)
        
        return result
    
    def get_positions(self, category='linear', symbol=None):
        """A3: Get position list from Bybit for reconciliation"""
        params = {'category': category}
        if symbol:
            params['symbol'] = symbol
        
        result = self._request('GET', '/v5/position/list', params, auth=True)
        
        if result.get('retCode') == 0 and result.get('result'):
            return result['result'].get('list', [])
        return []
    
    def get_position_mode(self, category='linear'):
        """B1: Get current position mode (hedge/one-way)"""
        params = {'category': category}
        result = self._request('GET', '/v5/position/info', params, auth=True)
        
        if result.get('retCode') == 0 and result.get('result'):
            # Check if hedge mode is enabled
            positions = result['result'].get('list', [])
            if positions:
                # In hedge mode, positionIdx will be present
                return 'hedge' if 'positionIdx' in positions[0] else 'one-way'
        return 'one-way'  # Default assumption
    
    def switch_position_mode(self, category='linear', mode='hedge'):
        """B1: Switch between hedge and one-way mode"""
        params = {
            'category': category,
            'mode': 'BothSide' if mode == 'hedge' else 'MergedSingle'
        }
        result = self._request('POST', '/v5/position/switch-mode', params, auth=True)
        return result
    
    def get_server_time(self):
        """B2: Get server time for clock skew calculation"""
        result = self._request('GET', '/v5/market/time', {}, auth=False)
        if result.get('retCode') == 0 and result.get('result'):
            return int(result['result'].get('timeSecond', 0))
        return int(time.time())
    
    def get_symbols(self, category='spot'):
        """Get available symbols"""
        now = time.time()
        # Cache symbols for 5 minutes
        cache_key = f"{category}_symbols"
        if cache_key in self.symbol_cache and (now - self.symbol_cache_time) < 300:
            return self.symbol_cache[cache_key]
        
        params = {'category': category}
        result = self._request('GET', '/v5/market/instruments-info', params, auth=False)
        
        symbols = []
        if result.get('retCode') == 0 and result.get('result'):
            instruments = result['result'].get('list', [])
            symbols = [inst.get('symbol', '') for inst in instruments]
        
        self.symbol_cache[cache_key] = symbols
        self.symbol_cache_time = now
        return symbols
    
    def get_tickers_public(self, category='spot'):
        """Get all tickers (public endpoint)"""
        params = {'category': category}
        result = self._request('GET', '/v5/market/tickers', params, auth=False)
        
        if result.get('retCode') == 0 and result.get('result'):
            return result['result'].get('list', [])
        return []
