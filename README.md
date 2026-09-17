# BOTU Trading Bot

Bybit V5 API'ye bağlanan, Spot + Perp (Futures/Cross) otomatik al/sat yapan kripto trading botu + Flask dashboard.

## Kurulum

1. Bağımlılıkları yükleyin:
```bash
pip install -r requirements.txt
```

2. (İsteğe bağlı) Gerçek trading için API anahtarlarınızı `.env` dosyasına ekleyin:
```
BYBIT_API_KEY=sizin_api_key
BYBIT_API_SECRET=sizin_api_secret
```

## Çalıştırma

### Windows:
```bat
run.bat
```

### Linux/Mac:
```bash
# Terminal 1: Dashboard
python dashboard/app.py

# Terminal 2: Bot
python bot/main.py
```

Dashboard: http://localhost:8050

## Yapı

```
FATURES İŞLEMLER/
├── bot/
│   ├── main.py           # Ana bot döngüsü
│   ├── signals.py        # Teknik analiz (RSI, EMA, MACD, Bollinger, FOMO)
│   ├── risk.py           # Risk yönetimi (pozisyon boyutu, TP/SL, trailing stop)
│   ├── exchange.py       # Bybit V5 API istemcisi
│   ├── paper.py          # Paper/sanal trading
│   └── store.py          # State ve trades kayıtları
├── dashboard/
│   ├── app.py            # Flask web sunucusu (port 8050)
│   └── static/
│       └── index.html    # Dashboard UI
├── config.json           # Tüm ayarlar
├── state.json            # Botun anlık durumu
├── trades.json           # İşlem geçmişi
├── status.json           # Dashboard snapshot
├── requirements.txt      # Python bağımlılıkları
└── run.bat               # Windows çalıştırıcı
```

## Ayarlar (config.json)

| Parametre | Varsayılan | Açıklama |
|-----------|------------|----------|
| `paper_mode` | `true` | Sanal trading modu |
| `market_type` | `"spot"` | Piyasa tipi: spot/perp/both |
| `trade_percent` | `10` | İşlem başı bütçe yüzdesi |
| `daily_max_loss_percent` | `15` | Günlük max zarar % |
| `take_profit_percent` | `1.5` | Kar alma % |
| `stop_loss_percent` | `1.0` | Zarar kes % |
| `buy_threshold` | `2` | Alım FOMO skoru eşiği |
| `sell_threshold` | `-2` | Satış FOMO skoru eşiği |
| `max_positions` | `5` | Max eşzamanlı pozisyon |
| `trailing_stop_percent` | `0.5` | Trailing stop % |

## Komutlar

Dashboard komut panelinden veya `bot/command.txt` dosyasına yazarak:

- `start` - Botu başlat
- `stop` - Botu durdur
- `buy BTCUSDT` - Manuel alım
- `sell ETHUSDT` - Manuel satış
- `start perp` - Perp modunu aktif et
- `start both` - Hem spot hem perp
- `hedge` - Hedge mode toggle
- `unwind` - Tüm pozisyonları kapat

## Strateji: FOMO Scalper

Bot şu göstergeleri kullanır:
- RSI (14)
- EMA (9, 21)
- MACD
- Bollinger Bands (20, 2)
- Trend
- Hacim analizi
- Momentum (3 mum üst üste)
- Price action
- Volatility breakout

FOMO skoru = base_score + momentum×1.5 + price_action×1.2 + vol_breakout×0.8

## Risk Yönetimi

- Günlük zarar limiti (%15)
- Take Profit (%1.5)
- Stop Loss (%1.0)
- Trailing Stop (%0.5, min kar %1.0'dan sonra aktif)
- Likidasyon riski kontrolü (perp)
- Max pozisyon sayısı (5)

## Modlar

### Paper Mode (Varsayılan)
- Sanal bakiye: 10,000 USDT
- Gerçek emir göndermez
- Test ve strateji geliştirme için

### Real Mode
- `.env` dosyasında API key gerekli
- Gerçek emirler gider
- Gerçek para riski!

## Notlar

- Bot her 10 saniyede bir tarama yapar
- Sembol listesi her 5 dakikada hacme göre güncellenir
- Max 500 trade kaydı saklanır
- Yeni günde daily_pnl sıfırlanır

## Uyarı

**Bu bot gerçek para kaybına neden olabilir. Sadece kaybetmeyi göze alabileceğiniz miktarlarla işlem yapın. Geçmiş performans gelecek sonuçların garantisi değildir.**
