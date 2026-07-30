# Universal Trading Concepts

Reusable calculation patterns that ANY indicator can use. These are pure building blocks — independent of any specific trading methodology.

---

## 1. Trend Direction

### Moving Average Trend

```pinescript
// Price relative to MA = trending or not
sma50 = ta.sma(close, 50)

uptrend   = close > sma50
downtrend = close < sma50

// MA slope
maSlope = sma50 - sma50[1]
maAccelerating = maSlope > maSlope[1]

// Multi-MA alignment (stacked MAs = strong trend)
sma20  = ta.sma(close, 20)
sma50  = ta.sma(close, 50)
sma200 = ta.sma(close, 200)

strongUptrend   = sma20 > sma50 and sma50 > sma200
strongDowntrend = sma20 < sma50 and sma50 < sma200
```

### Swing-Based Trend

```pinescript
// Higher highs + higher lows = uptrend
// Lower highs + lower lows = downtrend

swingHigh = ta.pivothigh(lookback, lookback)
swingLow  = ta.pivotlow(lookback, lookback)

var float lastHigh = na
var float lastLow  = na

if not na(swingHigh)
    lastHigh := swingHigh
if not na(swingLow)
    lastLow  := swingLow

trendDirection = (not na(lastHigh) and not na(lastLow)) ?
    (lastHigh > lastHigh[1] and lastLow > lastLow[1] ? 1 :
     lastHigh < lastHigh[1] and lastLow < lastLow[1] ? -1 : 0) : 0
```

---

## 2. Volatility Measurement

```pinescript
// ATR — most common volatility measure
atr14 = ta.atr(14)
atr7  = ta.atr(7)

// Standard deviation
stdDev  = ta.stdev(close, 20)
stdDevPct = stdDev / close * 100  // Relative volatility

// Volatility regime
highVol  = atr14 > ta.sma(atr14, 50) * 1.2  // Elevated volatility
lowVol   = atr14 < ta.sma(atr14, 50) * 0.8  // Compressed volatility

// Average true range percentile
atrPercentile = 100 * (ta.highest(atr14, 100) - atr14) / (ta.highest(atr14, 100) - ta.lowest(atr14, 100))
```

---

## 3. Support & Resistance

### Simple Pivot Levels

```pinescript
lookback = input.int(5, "Pivot Lookback", 2, 20)

swingHigh = ta.pivothigh(lookback, lookback)
swingLow  = ta.pivotlow(lookback, lookback)

// Plot as horizontal lines
plot(swingHigh, style=plot.style_cross, color=color.new(color.red, 40))
plot(swingLow, style=plot.style_cross, color=color.new(color.green, 40))
```

### Recent High/Low Levels

```pinescript
period = input.int(20, "Period", group="S/R")

recentHigh = ta.highest(high, period)
recentLow  = ta.lowest(low, period)
midLevel   = (recentHigh + recentLow) / 2

// Breakout detection
breakoutUp   = close > recentHigh[1]  // Above recent range
breakoutDown = close < recentLow[1]   // Below recent range
```

### Volume-Weighted Levels

```pinescript
// Price levels weighted by volume (simplified VWAP-style)
vwapStd = ta.vwap(hlc3)

// Standard deviation bands around VWAP
vwapStdDev = ta.stdev(close, 20)
vwapUpper  = vwapStd + vwapStdDev * 2
vwapLower  = vwapStd - vwapStdDev * 2
```

---

## 4. Momentum

```pinescript
// Rate of change
roc = (close[1] > 0) ? (close - close[1]) / close[1] * 100 : 0

// RSI
rsi14 = ta.rsi(close, 14)

// MACD
[macdLine, signalLine, histLine] = ta.macd(close, 12, 26, 9)

// Momentum convergence / divergence
macdBullish = ta.crossover(macdLine, signalLine)
macdBearish = ta.crossunder(macdLine, signalLine)

// Stochastic
[stochK, stochD] = ta.stoch(close, high, low, 14)
```

---

## 5. Volume Analysis

```pinescript
// Volume comparisons
avgVolume   = ta.sma(volume, 20)
volRatio    = volume / avgVolume
highVolume  = volRatio >= 1.5
lowVolume   = volRatio <= 0.5

// Volume-weighted direction
bullVol = close > open ? volume : 0.0
bearVol = close < open ? volume : 0.0

avgBullVol = ta.sma(bullVol, 20)
avgBearVol = ta.sma(bearVol, 20)

bullPressure = avgBullVol / (avgBullVol + avgBearVol) * 100

// Volume divergence (price making new high, volume declining)
priceHigh = close == ta.highest(close, 20)
volLow    = volume == ta.lowest(volume, 10)

bearVolDiv = priceHigh and volLow
```

---

## 6. Session & Time Awareness

```pinescript
// TradingView time is in UTC
// NY = UTC-4 (EDT) or UTC-5 (EST)
nyHour = (hour(time) - 4 + 24) % 24

// Session filters (adjust hours to user's session definitions)
isAsian   = nyHour >= 0  and nyHour < 9    // 00:00-09:00 NY
isLondon  = nyHour >= 3  and nyHour < 12   // 03:00-12:00 NY
isNewYork = nyHour >= 8  and nyHour < 17   // 08:00-17:00 NY

// Day of week filter
isWeekday = dayofweek(time) >= dayofweek.monday and dayofweek(time) <= dayofweek.friday

// First and last bar of session
isSessionStart = ta.change(time("D")) != 0
isSessionEnd   = ta.change(time("D"))[1] != 0
```

---

## 7. Position Sizing

```pinescript
// Fixed risk percentage
accountRiskPct = input.float(1.0, "Account Risk %", 0.1, 5.0, 0.1, group="Risk")
accountSize    = 10000  // Or from strategy.initial_capital

positionSize(entryPrice, stopPrice) =>
    riskAmount    = accountSize * (accountRiskPct / 100)
    riskPerUnit   = math.abs(entryPrice - stopPrice)
    size = riskPerUnit > 0 ? riskAmount / riskPerUnit : 0
    size

// Kelly criterion sizing (fractional)
kellySizeWinRate = input.float(60, "Win Rate %", 1, 100, group="Kelly")
kellyAvgWin      = input.float(200, "Avg Win ($)", group="Kelly")
kellyAvgLoss     = input.float(100, "Avg Loss ($)", group="Kelly")

kellyFraction(keyWinRate, keyAvgWin, keyAvgLoss) =>
    if keyAvgLoss == 0
        0.0
    else
        b = keyAvgWin / keyAvgLoss
        p = keyWinRate / 100
        q = 1 - p
        kelly = (b * p - q) / b
        math.max(0, kelly * 0.5)  // Half-Kelly for safety
```

---

## 8. Risk-Reward

```pinescript
// Calculate R:R for any trade
riskReward(entry, stopLoss, takeProfit, isLong) =>
    if isLong
        risk   = entry - stopLoss
        reward = takeProfit - entry
    else
        risk   = stopLoss - entry
        reward = entry - takeProfit

    ratio = risk > 0 ? reward / risk : 0
    [ratio, risk, reward]

// Dynamic SL based on volatility
atrSL = atr14 * 1.5  // 1.5× ATR stop loss
atrTP = atr14 * 3.0  // 3× ATR take profit (2:1 reward:risk)
```

---

## 9. Divergence Detection (Generic)

```pinescript
// Regular divergence: price makes new high/low, oscillator does NOT
// Hidden divergence: price makes lower high/higher low, oscillator makes higher high/lower low

// Generic divergence: works with ANY oscillator
divergenceDetection(price, oscillator, pivotLB) =>
    priceHigh = ta.pivothigh(price, pivotLB, pivotLB)
    priceLow  = ta.pivotlow(price, pivotLB, pivotLB)
    oscHigh   = ta.valuewhen(ta.pivothigh(oscillator, pivotLB, pivotLB), oscillator, 0)
    oscLow    = ta.valuewhen(ta.pivotlow(oscillator, pivotLB, pivotLB), oscillator, 0)

    // Regular bearish
    bearReg = not na(priceHigh) and not na(oscHigh) and
              priceHigh > priceHigh[1] and oscHigh < oscHigh[1]

    // Regular bullish
    bullReg = not na(priceLow) and not na(oscLow) and
              priceLow < priceLow[1] and oscLow > oscLow[1]

    [bearReg, bullReg]

// Usage:
// [bearDiv, bullDiv] = divergenceDetection(close, ta.rsi(close, 14), 5)
```

---

## 10. Confluence Scoring

```pinescript
// Aggregate multiple signals into a single score
// Each condition adds or subtracts from the score

calculateScore() =>
    score = 0.0

    // Trend
    if uptrend
        score := score + 1.0
    if downtrend
        score := score - 1.0

    // Momentum
    if rsi14 > 50
        score := score + 0.5
    if rsi14 < 50
        score := score - 0.5

    // Volume
    if highVolume and close > open
        score := score + 0.5

    // Session
    if activeSession
        score := score + 0.25

    score

// Direction based on score
bullScore = calculateScore()
overallDirection = bullScore > 1.0 ? 1 : bullScore < -1.0 ? -1 : 0
```

---

## How to Use This Reference

Each concept is a **building block**, not a complete indicator. When the user describes their logic:

1. Identify which concepts match their description
2. Copy the relevant code blocks
3. Adapt the variable names and parameters to the user's specification
4. Combine multiple concepts as needed
5. Add the wrapping structure (indicator() declaration, inputs, visualization, alerts)

**Example:** If user wants a "volatility-based breakout indicator with RSI confirmation":
- Take **Volatility Measurement** for ATR
- Take **Support & Resistance** for breakout detection
- Take **Momentum** for RSI
- Wrap with **Condition-to-Signal Pattern** from indicator-patterns.md
