def ema(values, period):
    if len(values) < period:
        return None
    alpha = 2 / (period + 1)
    result = values[0]
    for value in values[1:]:
        result = alpha * value + (1 - alpha) * result
    return result

def signal(closes):
    # Educational EMA crossover: compare fast and slow EMA on recent closes.
    if len(closes) < 30:
        return "HOLD"
    fast_now = ema(closes[-20:], 8)
    slow_now = ema(closes[-30:], 21)
    fast_prev = ema(closes[-21:-1], 8)
    slow_prev = ema(closes[-31:-1], 21) if len(closes) >= 31 else slow_now
    if None in (fast_now, slow_now, fast_prev, slow_prev):
        return "HOLD"
    if fast_prev <= slow_prev and fast_now > slow_now:
        return "BUY"
    if fast_prev >= slow_prev and fast_now < slow_now:
        return "SELL"
    return "HOLD"
