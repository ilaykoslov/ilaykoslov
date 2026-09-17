"""
BOTU Project - Paper Trading Client
Simulates trading without real money
Implements same interface as BybitClient for easy switching
"""
import time
from bot.exchange import BybitClient


class PaperClient:
    """Paper trading client that simulates Bybit API"""
    
    def __init__(self, base_url='https://api-demo.bybit.com', paper_balance=10000):
        # Real market client for price data (no auth needed for public endpoints)
        self.market = BybitClient(api_key='', api_secret='', base_url=base_url)
        
        # Virtual balances
        self.cash = paper_balance
        self.holdings = {}  # {symbol: qty} for spot
        self.positions = {}  # {symbol: {long, short, entry_long, entry_short, highest, lowest}} for perp
        
        self.base_url = base_url
    
    def klines(self, symbol, interval='5', limit=200, category='spot'):
        """Get kline data from real market"""
        return self.market.klines(symbol, interval, limit, category)
    
    def ticker(self, symbol, category='spot'):
        """Get ticker from real market"""
        return self.market.ticker(symbol, category)
    
    def balance(self, account_type='UNIFIED'):
        """Get virtual balance including unrealized PnL"""
        # Calculate unrealized PnL from perp positions
        unrealized_pnl = 0
        
        for symbol, pos in self.positions.items():
            ticker = self.ticker(symbol, 'linear')
            if ticker:
                price = float(ticker.get('lastPrice', 0))
                
                if pos.get('long', 0) > 0:
                    entry = pos.get('entry_long', 0)
                    unrealized_pnl += (price - entry) * pos['long']
                
                if pos.get('short', 0) > 0:
                    entry = pos.get('entry_short', 0)
                    unrealized_pnl += (entry - price) * pos['short']
        
        # Add spot holdings value
        spot_value = 0
        for sym, qty in self.holdings.items():
            if 'USDT' in sym:
                ticker = self.ticker(sym, 'spot')
                if ticker:
                    price = float(ticker.get('lastPrice', 0))
                    spot_value += price * qty
        
        total_equity = self.cash + unrealized_pnl + spot_value
        
        return {
            'USDT': {
                'equity': total_equity,
                'available': self.cash
            }
        }
    
    def market_order(self, symbol, side, qty, category='spot', position_idx=None):
        """Execute virtual market order"""
        # Get current price
        ticker = self.ticker(symbol, category)
        if not ticker:
            return {'retCode': -1, 'retMsg': 'No ticker data', 'result': {}}
        
        price = float(ticker.get('lastPrice', 0))
        
        if category == 'spot':
            if side == 'Buy':
                cost = price * qty
                if cost > self.cash:
                    return {'retCode': -1, 'retMsg': 'Insufficient cash', 'result': {}}
                
                self.cash -= cost
                self.holdings[symbol] = self.holdings.get(symbol, 0) + qty
                
            else:  # Sell
                if self.holdings.get(symbol, 0) < qty:
                    return {'retCode': -1, 'retMsg': 'Insufficient holdings', 'result': {}}
                
                self.holdings[symbol] -= qty
                self.cash += price * qty
        
        elif category == 'linear':
            # Perpetual futures
            if symbol not in self.positions:
                self.positions[symbol] = {
                    'long': 0, 'short': 0,
                    'entry_long': 0, 'entry_short': 0,
                    'highest': 0, 'lowest': 999999
                }
            
            pos = self.positions[symbol]
            
            if side == 'Buy':  # Open/Increase long
                if pos['long'] == 0:
                    pos['entry_long'] = price
                else:
                    # Average entry price
                    total_qty = pos['long'] + qty
                    pos['entry_long'] = (pos['entry_long'] * pos['long'] + price * qty) / total_qty
                
                pos['long'] += qty
                pos['highest'] = max(pos['highest'], price)
            
            else:  # Sell - Open/Increase short
                if pos['short'] == 0:
                    pos['entry_short'] = price
                else:
                    total_qty = pos['short'] + qty
                    pos['entry_short'] = (pos['entry_short'] * pos['short'] + price * qty) / total_qty
                
                pos['short'] += qty
                pos['lowest'] = min(pos['lowest'], price)
        
        return {
            'retCode': 0,
            'retMsg': 'OK',
            'result': {
                'orderId': f"paper_{int(time.time()*1000)}",
                'price': str(price),
                'qty': str(qty)
            }
        }
    
    def close_position(self, symbol, side, qty, category='linear', position_idx=None):
        """Close perp position"""
        if symbol not in self.positions:
            return {'retCode': -1, 'retMsg': 'No position', 'result': {}}
        
        ticker = self.ticker(symbol, 'linear')
        if not ticker:
            return {'retCode': -1, 'retMsg': 'No ticker data', 'result': {}}
        
        price = float(ticker.get('lastPrice', 0))
        pos = self.positions[symbol]
        
        pnl = 0
        
        if side == 'Buy':  # Close long
            close_qty = min(qty, pos['long'])
            if close_qty <= 0:
                return {'retCode': -1, 'retMsg': 'No long position', 'result': {}}
            
            pnl = (price - pos['entry_long']) * close_qty
            pos['long'] -= close_qty
            
            if pos['long'] == 0:
                pos['entry_long'] = 0
                pos['highest'] = 0
        
        else:  # Close short
            close_qty = min(qty, pos['short'])
            if close_qty <= 0:
                return {'retCode': -1, 'retMsg': 'No short position', 'result': {}}
            
            pnl = (pos['entry_short'] - price) * close_qty
            pos['short'] -= close_qty
            
            if pos['short'] == 0:
                pos['entry_short'] = 0
                pos['lowest'] = 999999
        
        # Add PnL to cash
        self.cash += pnl
        
        return {
            'retCode': 0,
            'retMsg': 'OK',
            'result': {
                'pnl': pnl,
                'close_qty': close_qty,
                'price': price
            }
        }
    
    def set_leverage(self, symbol, leverage, category='linear'):
        """Set leverage (simulated - no effect in paper mode)"""
        return {'retCode': 0, 'retMsg': 'OK', 'result': {}}
    
    def set_margin_mode(self, margin_mode, category='linear'):
        """Set margin mode (simulated)"""
        return {'retCode': 0, 'retMsg': 'OK', 'result': {}}
    
    def get_symbols(self, category='spot'):
        """Get symbols from real market"""
        return self.market.get_symbols(category)
    
    def get_tickers_public(self, category='spot'):
        """Get tickers from real market"""
        return self.market.get_tickers_public(category)
