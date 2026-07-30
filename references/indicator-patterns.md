# Universal Indicator Patterns

Structural templates that adapt to ANY indicator logic the user describes. These are not pre-built indicators — they are reusable code structures for common Pine Script patterns.

---

## 1. Multi-Timeframe Data Pattern

Use whenever the user's indicator needs data from a higher timeframe (confirmation, context, filtering).

```pinescript
//@version=6
indicator("MTF Analysis", overlay=true, dynamic_requests=false)

// ── INPUTS ──
mtfResolution = input.timeframe("D", "Higher Timeframe", group="MTF")

// ── MTF DATA (safe: lookahead_off + [1] offset) ──
htfHigh  = request.security(syminfo.tickerid, mtfResolution, high[1], lookahead=barmerge.lookahead_off)
htfLow   = request.security(syminfo.tickerid, mtfResolution, low[1],  lookahead=barmerge.lookahead_off)
htfClose = request.security(syminfo.tickerid, mtfResolution, close[1], lookahead=barmerge.lookahead_off)
htfVolume = request.security(syminfo.tickerid, mtfResolution, volume[1], lookahead=barmerge.lookahead_off)
htfRsi    = request.security(syminfo.tickerid, mtfResolution, ta.rsi(close, 14)[1], lookahead=barmerge.lookahead_off)

// Usage: integrate HTF data into the user's conditions
// e.g., trendFilter = close > htfClose (price above HTF close = bullish bias)
```

**When to use:** User asks for "higher timeframe confirmation", "multi-timeframe analysis", "HTF trend filter"

---

## 2. Condition-to-Signal Pattern (Anti-Repainting)

The core pattern for ANY signal generation. Adapts to whatever condition the user defines.

```pinescript
//@version=6
indicator("Signal Generator", overlay=true, max_labels_count=50, dynamic_requests=false)

// ── INPUTS ──
// (User-defined parameters go here)

// ── CALCULATIONS ──
// (User-defined logic goes here)

// ── SIGNAL LOGIC ──
// Step 1: Define the condition (adapt to user's rules)
buyCondition  = close > ta.sma(close, 20)   // ← Replace with user's logic
sellCondition = close < ta.sma(close, 50)   // ← Replace with user's logic

// Step 2: Capture with anti-repainting guards
var bool buySignal  = false
var bool sellSignal = false
var int  buyBar     = 0
var int  sellBar    = 0

if buyCondition
    buySignal := true
    buyBar    := bar_index
if sellCondition
    sellSignal := true
    sellBar    := bar_index

// Step 3: Auto-reset after N bars (prevent stacked signals)
signalResetBars = 5
if buySignal and bar_index - buyBar > signalResetBars
    buySignal := false
if sellSignal and bar_index - sellBar > signalResetBars
    sellSignal := false

// ── VISUALIZATION ──
plotshape(buySignal and bar_index == buyBar, "BUY", shape.labelup, location.belowbar,
  color.new(color.green, 0), size=size.normal, text="BUY")
plotshape(sellSignal and bar_index == sellBar, "SELL", shape.labeldown, location.abovebar,
  color.new(color.red, 0), size=size.normal, text="SELL")

// ── ALERTS ──
alertcondition(buyCondition, "BUY", "🟢 BUY {{ticker}} at {{close}}")
alertcondition(sellCondition, "SELL", "🔻 SELL {{ticker}} at {{close}}")
```

**Adaptation guide:** Replace `buyCondition`/`sellCondition` with whatever the user's indicator logic is. The anti-repainting, label guard, and alert wrapping remain the same for ANY indicator.

---

## 3. Crossover / Crossunder Pattern

For ANY crossover-based signal (MA crossover, RSI level cross, stochastic cross, etc.).

```pinescript
// ── CROSSOVER DETECTION ──
// Generic: replace value1 and value2 with user's series
value1 = ta.sma(close, 10)                     // ← Replace with first series
value2 = ta.sma(close, 30)                     // ← Replace with second series

crossUp   = ta.crossover(value1, value2)
crossDown = ta.crossunder(value1, value2)

// Usage: combine with additional filters
buySignal  = crossUp and close > ta.sma(close, 200)   // Add user's filters
sellSignal = crossDown and close < ta.sma(close, 200)  // Add user's filters

// Visual: mark crossovers
plotshape(crossUp, "Cross Up", shape.triangleup, location.belowbar, color.new(color.green, 0))
plotshape(crossDown, "Cross Down", shape.triangledown, location.abovebar, color.new(color.red, 0))
```

---

## 4. Threshold / Level Detection Pattern

For ANY threshold-based logic (overbought/oversold, breakout, deviation bands).

```pinescript
// ── THRESHOLD DETECTION ──
// The user specifies: a series, an upper threshold, a lower threshold
series     = ta.rsi(close, 14)                 // ← Replace with user's series
upperLevel = 70                                // ← Replace with user's upper bound
lowerLevel = 30                                // ← Replace with user's lower bound

aboveUpper = series > upperLevel
belowLower = series < lowerLevel

// Optional: crossover of threshold (for entry signals)
entersUpper = ta.crossover(series, upperLevel)
exitsLower  = ta.crossunder(series, lowerLevel)

// Visual: threshold lines
hline(upperLevel, "Upper", color=color.new(color.red, 50), linestyle=hline.style_dashed)
hline(lowerLevel, "Lower", color=color.new(color.green, 50), linestyle=hline.style_dashed)
hline((upperLevel + lowerLevel) / 2, "Mid", color=color.new(color.gray, 60), linestyle=hline.style_dotted)

// Background coloring
bgcolor(aboveUpper ? color.new(color.red, 90) : belowLower ? color.new(color.green, 90) : na)
```

---

## 5. Multi-Condition Fusion Pattern

For indicators that combine multiple conditions into a single signal. The user describes N rules; this pattern merges them.

```pinescript
// ── MULTI-CONDITION FUSION ──
// Each condition is independent; signal requires M of N conditions

// Condition 1: Trend
trendUp   = close > ta.sma(close, 50)
trendDown = close < ta.sma(close, 50)

// Condition 2: Momentum
momentumUp   = ta.rsi(close, 14) > 50
momentumDown = ta.rsi(close, 14) < 50

// Condition 3: Volatility
volatilityLow = ta.atr(14) < ta.sma(ta.atr(14), 20)

// Condition 4: Volume
volumeHigh = volume > ta.sma(volume, 20)

// Fusion: require N of M conditions
requiredConditions = 3  // ← Adjust based on user's strictness

buyScore = (trendUp ? 1 : 0) + (momentumUp ? 1 : 0) + (volatilityLow ? 1 : 0) + (volumeHigh ? 1 : 0)
buySignal = buyScore >= requiredConditions

// Visual: show score as table or label
plotshape(buySignal, "BUY", shape.labelup, location.belowbar, color.new(color.green, 0),
  text=str.tostring(buyScore) + "/4")  // Show how many conditions met
```

---

## 6. Pipeline Calculation Pattern

For indicators with chained calculations where each step depends on the previous one.

```pinescript
// ── PIPELINE CALCULATIONS ──
// Step 1: Raw input calculation
rawValue = (high + low + close) / 3

// Step 2: Smooth / filter
smoothed = ta.sma(rawValue, 10)

// Step 3: Normalize / scale
normalized = (smoothed - ta.lowest(smoothed, 50)) / (ta.highest(smoothed, 50) - ta.lowest(smoothed, 50)) * 100

// Step 4: Threshold
isHigh = normalized > 80
isLow  = normalized < 20

// Step 5: Signal
signal = isHigh ? -1 : isLow ? 1 : 0

// Plot each stage for debugging
plot(rawValue, "Raw", color.new(color.gray, 50))
plot(smoothed, "Smoothed", color.new(color.blue, 50))
plot(normalized, "Normalized", color.new(color.purple, 50))
hline(80, "High", color.new(color.red, 60), hline.style_dashed)
hline(20, "Low", color.new(color.green, 60), hline.style_dashed)
```

**When to use:** User describes multi-step indicators: "first calculate X, then smooth it, then compare to Y, then if Z happens, signal"

---

## 7. State Machine Pattern

For indicators with distinct modes/states (entry → holding → exit, or accumulation → distribution → manipulation).

```pinescript
// ── STATE MACHINE ──
// States: 0 = neutral, 1 = bullish, -1 = bearish
var int marketState = 0
var int barEntered  = 0

// State transitions (define based on user's logic)
if marketState == 0 and buyCondition
    marketState := 1
    barEntered  := bar_index
if marketState == 0 and sellCondition
    marketState := -1
    barEntered  := bar_index

// Exit conditions
if marketState == 1 and exitBuyCondition
    marketState := 0
if marketState == -1 and exitSellCondition
    marketState := 0

// Time-based exit (max hold bars)
maxHoldBars = 20
if marketState != 0 and bar_index - barEntered > maxHoldBars
    marketState := 0

// Visual: state indicator
plotshape(marketState == 1, "Long", shape.triangleup, location.belowbar, color.new(color.green, 30), size=size.small)
plotshape(marketState == -1, "Short", shape.triangledown, location.abovebar, color.new(color.red, 30), size=size.small)
bgcolor(marketState == 1 ? color.new(color.green, 95) : marketState == -1 ? color.new(color.red, 95) : na)
```

---

## 8. Pivot Detection Pattern

For indicators that need swing highs/lows as reference points (supports, resistances, trendlines, zones).

```pinescript
// ── PIVOT DETECTION ──
lookback = input.int(5, "Pivot Lookback (bars)", 2, 20, group="Pivots")

swingHigh = ta.pivothigh(lookback, lookback)
swingLow  = ta.pivotlow(lookback, lookback)

// Track pivots
var float lastSwingHigh = na
var float lastSwingLow  = na

if not na(swingHigh)
    lastSwingHigh := swingHigh
if not na(swingLow)
    lastSwingLow  := swingLow

// Plot pivot levels
plot(swingHigh, "Swing High", color.new(color.red, 40), 1, plot.style_cross)
plot(swingLow, "Swing Low", color.new(color.green, 40), 1, plot.style_cross)

// Extended lines for current pivot levels
plot(lastSwingHigh, "Resistance", color.new(color.red, 30), 1, style=plot.style_linebr)
plot(lastSwingLow, "Support", color.new(color.green, 30), 1, style=plot.style_linebr)
```

---

## 9. Bar Statistic Pattern

For indicators that analyze individual candle properties (body size, wick length, range, patterns).

```pinescript
// ── BAR STATISTICS ──
bodySize  = math.abs(close - open)
upperWick = high - math.max(open, close)
lowerWick = math.min(open, close) - low
totalRange = high - low

// Body percentage (how much of the candle is body vs wick)
bodyPct = totalRange > 0 ? bodySize / totalRange * 100 : 0

// Candle classification (adjust thresholds per user's needs)
isMarubozu   = bodyPct > 90     // Nearly full body, tiny wicks
isSpinningTop = bodyPct < 30    // Tiny body, long wicks
isHammer      = lowerWick > bodySize * 2 and upperWick < bodySize * 0.5
isDoji        = bodySize < totalRange * 0.1

// Bullish / bearish
isBullish = close > open
isBearish = close < open

// Visual: color-code bars by classification
barcolor(isMarubozu and isBullish ? color.new(color.green, 40) :
         isMarubozu and isBearish ? color.new(color.red, 40) :
         isDoji ? color.new(color.yellow, 40) : na)
```

---

## 10. Dynamic Threshold Pattern

For indicators where thresholds adapt to market conditions (ATR-based, percentile-based, volatility-adjusted).

```pinescript
// ── DYNAMIC THRESHOLD ──
// Instead of fixed levels, use ATR or standard deviation for adaptive thresholds

atrLen    = input.int(14, "ATR Length", group="Adaptive")
atrMult   = input.float(2.0, "ATR Multiplier", 0.5, 5.0, 0.1, group="Adaptive")
basisLen  = input.int(20, "Basis Length", group="Adaptive")

basis  = ta.sma(close, basisLen)
atrVal = ta.atr(atrLen)

upperBand = basis + atrVal * atrMult
lowerBand = basis - atrVal * atrMult

// Usage: signals based on distance from bands
overBought = close > upperBand
overSold   = close < lowerBand
meanReversionBuy  = ta.crossunder(close, lowerBand)
meanReversionSell = ta.crossover(close, upperBand)

// Visual: bands
pUpper = plot(upperBand, "Upper Band", color.new(color.red, 40))
pLower = plot(lowerBand, "Lower Band", color.new(color.green, 40))
pBasis = plot(basis, "Basis", color.new(color.blue, 50))
fill(pUpper, pLower, color.new(color.gray, 90), title="Band Fill")
```

---

## Structural Template Reference

| Template | Best For | Key Pine Concepts |
|----------|----------|-------------------|
| MTF Pattern | HTF confirmation, trend filter | `request.security()`, `lookahead=barmerge.lookahead_off` |
| Condition-to-Signal | Any discrete signal | `var`, `bar_index`, anti-repainting guards |
| Crossover | MA crosses, level crosses | `ta.crossover()`, `ta.crossunder()` |
| Threshold | RSI, stochastic, oscillator | `hline()`, `bgcolor()`, level detection |
| Multi-Condition Fusion | Complex strategies with N-of-M rules | Scoring, `? :` ternary |
| Pipeline | Multi-step calculations | Chained operations, intermediate plots |
| State Machine | Multi-phase logic (entry/hold/exit) | `var int state`, state transitions |
| Pivot Detection | S/R levels, trendlines | `ta.pivothigh()`, `ta.pivotlow()` |
| Bar Statistics | Candlestick patterns, bar analysis | `math.abs()`, bar geometry |
| Dynamic Threshold | Volatility-adjusted levels | `ta.atr()`, `ta.stdev()`, adaptive bands |
