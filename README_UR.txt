# ICT Futures Bot v1 — صرف Paper Trading

یہ ابتدائی ورژن Binance USD-M Futures کی عوامی مارکیٹ قیمتیں پڑھتا ہے اور فرضی ٹریڈز چلاتا ہے۔
یہ **کوئی حقیقی یا Demo API آرڈر نہیں بھیجتا** اور اسے API Key کی ضرورت نہیں۔

## موبائل پر چلانے کا آسان راستہ
اس پیکج کو چلانے کے لیے Python runtime درکار ہے۔ صرف موبائل پر مستقل 24/7 چلانا قابلِ اعتماد نہیں؛ بعد میں اسے محفوظ cloud server پر deploy کیا جا سکتا ہے۔
ابتدا میں کمپیوٹر/کلاؤڈ Python ماحول میں:
1. ZIP extract کریں۔
2. `pip install -r requirements.txt`
3. `python bot.py`

## حکمتِ عملی کی حدود
- 4H اور 1H پر سادہ swing-structure bias۔
- 15m پر sweep + three-candle FVG + breakout proxy۔
- یہ ICT کی مکمل discretionary تشریح نہیں؛ BOS/CHoCH/OB کی خودکار شناخت صرف اندازاً ہے۔
- اس ورژن میں Order Block، CHoCH، funding، fees، slippage، liquidation یا exchange order execution شامل نہیں۔
- نتائج فرضی ہیں؛ منافع کی ضمانت نہیں۔

## حفاظتی اصول
- اس ورژن میں API keys نہ ڈالیں۔
- حقیقی اکاؤنٹ سے کبھی نہ جوڑیں۔
- اگلے مرحلے میں پہلے Binance Futures Demo API پر الگ execution module بنایا جائے گا۔
- Withdrawal permission کبھی فعال نہ کریں؛ Secret Key چیٹ میں کبھی نہ بھیجیں۔

## اختیاری سیٹنگز
`SYMBOLS=BTC/USDT,ETH/USDT,SOL/USDT`
`PAPER_BALANCE=1000`
`RISK_PCT=0.5`
`RR=2`
`POLL_SECONDS=60`