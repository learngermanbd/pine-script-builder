---
name: pine-script-builder
description: "Universal Pine Script indicator builder — takes any user-described trading logic and converts it into professional TradingView code. Use when the user wants to create, review, or debug ANY custom Pine Script indicator or strategy for TradingView. Includes static analysis, repainting detection, v6 migration checks, screenshot-to-code conversion, code auditing, iterative refinement, and best-practice enforcement. The user describes WHAT they want (the indicator logic, visual style, signals), and this skill handles HOW to build it. Triggers on: 'build a pine script indicator', 'create a tradingview strategy', 'write pine script', 'make an indicator', 'debug this pine script', 'validate pine code', 'turn this image into an indicator', 'convert screenshot to script', 'recreate this indicator from a picture', 'paste this code and fix it', 'audit this pine script', 'turn this logic into a tradingview indicator', or any request involving .pine files or TradingView indicator development."
---

# Pine Script Builder — Professional Indicator Development

Build professional-grade TradingView indicators and strategies in Pine Script v5/v6 with compiler-backed validation. This skill covers the full workflow: design → write → validate → fix → deploy.

## Core Philosophy

Professional Pine Script development follows five principles:

1. **No Repainting** — The #1 cause of false backtests. Signals must be fixed at bar close and not change on subsequent bars.
2. **Clear Visual Hierarchy** — Price action first, indicator overlays second. Use opacity, color, and line width to establish visual priority.
3. **Precise Entry Logic** — Every signal must have: entry price, stop loss, take profit targets, and a clear market context filter.
4. **Performance First** — Efficient calculations, limited drawing objects, proper cleanup of unused lines/boxes/labels.
5. **User Configurability** — All key parameters exposed as `input.*()` with sensible defaults, organized into logical groups.

---

## Advanced Workflows

### Workflow A: Screenshot-to-Indicator

When the user provides a screenshot of an indicator from another platform or chart:

1. **Analyze the screenshot** — If your environment supports image analysis (vision), examine the screenshot directly to extract: indicator type (overlay/pane), visual elements (lines, zones, arrows, colors), data sources (price, volume, custom), and signal logic patterns. If vision is not available, ask the user to describe: line colors, indicator type, signal rules, and any parameter values visible in the image.
2. **Reverse-engineer the logic** — Infer the underlying calculation: moving averages, thresholds, crossovers, divergences, volatility bands, custom formulas
3. **Translate to Pine Script v6** — Convert visual patterns into proper Pine Script: `plot()` for lines, `box.new()` for zones, `plotshape()` for arrows, `label.new()` for text annotations
4. **Preserve visual fidelity** — Match colors, opacity levels, line styles, and layout as closely as possible using `color.new()`, `line.style_*`, and proper positioning
5. **Validate all signals** — Check for repainting (use `[1]` offsets), lookahead bias (use `lookahead=barmerge.lookahead_off`), and proper history references

**Example prompt flow:**
> User: "I have this screenshot of a custom VWAP indicator with deviation bands and buy/sell arrows when price crosses. Can you build it in Pine Script?"
> Agent: [Analyzes screenshot → identifies VWAP + std dev bands + cross signals → generates complete script]

---

### Workflow B: Bidirectional Code Integration

When the user pastes existing Pine Script code (from any source):

1. **Audit the code** — Run it through the static analyzer: check version, syntax, repainting, lookahead, best practices
2. **Diagnose issues** — Identify: compilation errors, runtime errors, repainting sources, performance bottlenecks, missing input parameters
3. **Restructure** — Reorganize into the standard script template: inputs → calculations → functions → state → signals → visualization → alerts
4. **Simplify** — Remove dead code, merge redundant calculations, extract reusable functions, add comments
5. **Upgrade** — Migrate from v4/v5 to v6 (fix namespace, transp, nz issues), add dynamic_requests=false, modernize plot styles
6. **Expand** — Add missing inputs (configurable parameters), alerts (alertcondition + alert()), visualization improvements (labels, tables)

**Example prompt flow:**
> User: "Here's a broken Pine Script I found online — it doesn't compile in v6"
> Agent: [Audits → migrates to v6 → fixes all errors → adds inputs and alerts → presents clean script]

---

### Workflow C: Iterative Refinement

After generating the initial indicator, refine it through conversation:

1. **Explain each choice** — When the user asks "why did you use 14-period ATR?", explain the rationale and offer alternatives
2. **Filter tightening** — User: "Too many signals" → Increase confirmation thresholds, add volume filter, add session filter, add trend filter
3. **Parameter tuning** — User: "Change the lookback to 20" → Update `input.int()` defaults, explain impact on sensitivity
4. **Multi-timeframe addition** — User: "Add HTF confirmation" → Integrate `request.security()` with proper lookahead_off
5. **Edge case handling** — User: "It breaks on low volume pairs" → Add volume minimum check, ATR minimum floor, error handling for na values
6. **Visual polish** — User: "Make the labels cleaner" → Adjust opacity, reposition, add border, reduce text, change to icons

**Each refinement must:**
- Explain what changed and why
- Show the before/after code diff using clearly labeled code blocks (e.g., `// BEFORE` / `// AFTER` sections, not raw git-style diffs)
- Re-validate for repainting after every change
- Save each iteration's script in a separate code block so the user can follow the progression

---

### Workflow D: Multi-Asset Validation

After building an indicator, validate it across market types to ensure robustness:

1. **Test on 3+ asset classes**:
   - **Forex**: EUR/USD, GBP/USD — 24h markets, session-based volatility
   - **Crypto**: BTC/USDT, ETH/USDT — 24/7 markets, high gaps, extreme volatility
   - **Indices**: SPY, QQQ — regular session hours, lower volatility
2. **Test on 3+ timeframes**: Lower (e.g., 15m), medium (1h), higher (4h/D)
3. **Verify across market conditions**:
   - Trending market (strong directional move)
   - Ranging market (consolidation)
   - Volatile market (high ATR, news events)
4. **Check for asset-specific issues**:
   - Crypto weekend gaps → repainting on session breaks
   - Forex low-liquidity periods → false signals during Asian session
   - Index opening gaps → gap-fill behavior
5. **Adjust parameters per asset** if needed (ATR-based parameters are self-adjusting)

---

## Core Workflow

### Phase 1: Design the Indicator

Before writing a single line of code, define:

- **Purpose**: What trading logic does this implement? (Define the rules clearly in plain English)
- **Type**: `indicator()` (study) or `strategy()` (backtestable)
- **Inputs**: All user-configurable parameters with defaults
- **Signals**: Buy/sell logic with entry, stop, and target levels
- **Visuals**: Plots, fills, boxes, lines, labels, tables
- **Alerts**: What events trigger TradingView alerts?

#### Indicator Decision Matrix

| Type | Use Case | Key Attributes |
|------|----------|----------------|
| `indicator()` | Analysis/visual tools | No backtesting, can't use `strategy.*` |
| `strategy()` | Backtestable systems | Uses `strategy.*` functions, can report metrics |
| `library()` | Reusable functions | No plots, can be imported via `import` |

### Phase 2: Write the Pine Script

Reference the patterns and templates below.

#### How This Skill Works

This is a **universal indicator builder**. You describe WHAT you want — the indicator logic, visual style, signals, and behavior — and this skill handles HOW to build it in Pine Script.

The user must provide:
1. **The logic** — What conditions generate signals? (e.g., "buy when fast MA crosses above slow MA", "sell when RSI exceeds 70")
2. **The visuals** — What should the user see? (e.g., lines, arrows, background colors, info table)
3. **The inputs** — What should be configurable? (e.g., lookback periods, thresholds, colors)
4. **The alerts** — What events should trigger TradingView alerts?

The skill then:
- Selects the right approach (`indicator()`, `strategy()`, or `library()`)
- Writes the code following professional patterns
- Validates with the static analyzer
- Presents the complete copy-pasteable script

#### Library Scripts (Reusable Code)

For reusable function libraries that can be imported across multiple indicators:

```pinescript
//@version=6
library("my_library")

// Exported function — available to importing scripts
export myCustomFunction(param1, param2) =>
    // ... your logic here

// Private function — NOT available to importing scripts
_internalHelper(value) =>
    // ... internal use only
```

**Library rules:**
- Use `library()` instead of `indicator()` or `strategy()`
- Functions must be marked with `export` to be visible to importers
- Libraries cannot plot, draw objects, or generate alerts
- Import with: `import TradingViewUser/my_library/1`
- Private functions (no `export` prefix) are for internal use only

### Phase 3: Validate with Static Analyzer

> **⚠️ Prerequisite:** Python 3.8+ required for the analysis scripts.
> The scripts are self-contained Python with no external dependencies.
> If Python is not available, skip to Phase 5 and paste directly into TradingView's
> Pine Editor — TradingView's own compiler will catch syntax errors.

```bash
# Run static analysis (checks v6 migration, repainting, best practices)
python .agents/skills/pine-script-builder/scripts/pine_validator.py path/to/indicator.pine

# Run syntax check (brackets, indentation, basic patterns)
python .agents/skills/pine-script-builder/scripts/pine_syntax_checker.py path/to/indicator.pine

# JSON output (for programmatic consumption)
python .agents/skills/pine-script-builder/scripts/pine_validator.py --json path/to/indicator.pine

# Windows PowerShell alternative:
python3 .agents\skills\pine-script-builder\scripts\pine_validator.py path\to\indicator.pine
# Or if using Python launcher: py -3 .agents\skills\pine-script-builder\scripts\pine_validator.py path\to\indicator.pine
```

> **⚠️ Important:** These tools perform **static analysis only** using pattern matching
> and regex. They are NOT a replacement for TradingView's actual Pine Script compiler.
> TradingView's compiler runs on their proprietary infrastructure and is not available
> as a local tool. Always paste the final script into TradingView's Pine Editor to
> get real compilation results before using on live charts.

#### On Windows Systems Without Python

If Python is not available (the `python` command redirects to the Microsoft Store):
1. Install Python from [python.org](https://python.org) or install via:
   ```
   winget install Python.Python.3.12
   ```
2. Or skip local validation entirely and go straight to Phase 5 (paste into TradingView)
   - TradingView's editor provides real-time syntax highlighting and error detection

### Phase 4: Fix All Issues

The validators report issues with line numbers. Fix each category in order:

1. 🚨 **Errors** — Must fix (syntax, v6 migration, repainting)
2. ⚠️ **Warnings** — Should fix (best practices, performance)
3. ℹ️ **Info** — Consider fixing (style, organization)

### Phase 5: Deploy to TradingView

1. Open TradingView Pine Editor
2. Copy the final `.pine` code
3. Click "Add to Chart"
4. Verify no compiler errors in TradingView
5. Test on multiple symbols and timeframes
6. Run strategy backtest (if `strategy()` type)

---

## Pine Script v6 Fundamentals

### Version Directives

```pinescript
//@version=6                                  // v6 is current (as of 2025+)
//@version=5                                  // Still supported, missing v6 features
indicator("My Indicator", overlay=true)       // Study mode
strategy("My Strategy", overlay=true)         // Strategy mode (backtestable)
```

### v6 Critical Changes (from v5)

| Change | v5 Pattern | v6 Pattern |
|--------|-----------|-----------|
| `dynamic_requests` | Default `true` | **Must be explicit**: `dynamic_requests=false` |
| `nz()` on booleans | Allowed | **Removed** — use history reference `myBool[1]` instead |
| `na()` on booleans | Allowed | **Removed** — bools return `false` pre-series |
| `transp` parameter | Used everywhere | **Removed** — use `color.new(color.red, 50)` syntax |
| `= na` on unique types | Common pattern | **Removed** — color/line/box/label types can't be `na` |
| `plot()` style | `style=area` etc. | `style=plot.style_area` |
| Function names | `sma()`, `ema()`, `stdev()` | `ta.sma()`, `ta.ema()`, `ta.stdev()` |
| `security()` | v4/v5 syntax | `request.security()` in v6 |

### Data Types

```pinescript
// Primitive types
int     myInt      = 10                       // Integer
float   myFloat    = 10.5                     // Floating point
bool    myBool     = close > open             // Boolean
string  myString   = "Hello"                  // String
color   myColor    = color.red                // Color
line    myLine     = na                        // Line object (initialize as na, assign with :=)
label   myLabel    = na                        // Label object
box     myBox      = na                        // Box object
table   myTable    = table.new(...)            // Table object

// Special initializers for unique types (v6)
var color trendColor = color.new(color.blue, 80)     // Use color.new() instead of = na
var line hLine = na                                    // Line/Box/Label initialize as na

// Series — every variable in Pine is a time series
// Access previous values: close[1], high[2], myVar[1]
// Series type is implicit — you don't declare it
```

### Input System Design

```pinescript
// Well-organized inputs use group and inline parameters
// Always use descriptive titles with group organization

// ── Input Organization Rules ──
// 1. Group related inputs together
// 2. Use descriptive titles (not just "Length")
// 3. Provide sensible defaults from backtesting
// 4. Set min/max/step for numerical inputs
// 5. Use tooltip-style titles: "Description\nActual Label"

// Cross-strategy group
atrLength = input.int(14, "ATR Period", group="General")
showSignals = input.bool(true, "Show Visual Signals", group="General")

// Strategy-specific groups with clear section headers
lookbackBars = input.int(20, "── Lookback ──\nDetection Period (bars)", 5, 100, group="Strategy")
threshold   = input.float(0.5, "Threshold (× ATR)", 0.1, 3.0, 0.1, group="Strategy")
```

### Functions

```pinescript
// Function definition with => syntax
myFunction(param1, param2) =>
    result = param1 + param2
    result    // Last expression is the return value

// Returning multiple values via array or tuple
multiReturn() =>
    val1 = close
    val2 = high
    [val1, val2]    // Returns array — destructure on call

[result1, result2] = multiReturn()

// Using var for persistent/state variables
var float lastSignalPrice = na
var int   signalBar        = 0
var int   tradeCount       = 0

// State machine pattern
var int state = 0
if state == 0 and condition
    state := 1
if state == 1 and otherCondition
    state := 2
```

---

## Professional Indicator Patterns

### Template: Basic Indicator with Signals

```pinescript
//@version=6
indicator("Template Indicator", overlay=true, max_labels_count=50, max_lines_count=50, max_boxes_count=50,
  dynamic_requests=false)

// ═══════════════════════════════════════════════
// INPUTS
// ═══════════════════════════════════════════════

atrLength = input.int(14, "ATR Period", group="General")
lookback  = input.int(10, "Lookback (bars)", 5, 50, group="Strategy")
showSignals = input.bool(true, "Show Signals", group="Display")

// ═══════════════════════════════════════════════
// CALCULATIONS
// ═══════════════════════════════════════════════

atr = ta.atr(atrLength)

// ═══════════════════════════════════════════════
// SIGNAL LOGIC
// ═══════════════════════════════════════════════

// Use history references [1] to avoid repainting
buyCondition  = close > ta.highest(high, lookback)[1]
sellCondition = close < ta.lowest(low, lookback)[1]

// Anti-repainting: capture signals at bar close only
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

// Reset signals after N bars
signalResetBars = 5
if buySignal and bar_index - buyBar > signalResetBars
    buySignal := false
if sellSignal and bar_index - sellBar > signalResetBars
    sellSignal := false

// ═══════════════════════════════════════════════
// VISUALIZATION
// ═══════════════════════════════════════════════

// Anti-duplication guards — only draw one label per bar
var bool buyLabelDrawn  = false
var bool sellLabelDrawn = false

// Reset label guards when on a new bar
if bar_index != buyBar
    buyLabelDrawn := false
if bar_index != sellBar
    sellLabelDrawn := false

// Plotshape for arrows (always visible)
plotshape(buySignal and bar_index == buyBar, "BUY", shape.labelup, location.belowbar,
  color.new(color.green, 0), size=size.normal, text="BUY")
plotshape(sellSignal and bar_index == sellBar, "SELL", shape.labeldown, location.abovebar,
  color.new(color.red, 0), size=size.normal, text="SELL")

// Labels with detailed info (use guards to prevent duplicates)
if buySignal and bar_index == buyBar and not buyLabelDrawn
    label.new(bar_index, low, "▲ BUY\nE: " + str.tostring(close),
      style=label.style_label_up, color=color.new(color.green, 30), textcolor=color.green, size=size.normal)
    buyLabelDrawn := true

if sellSignal and bar_index == sellBar and not sellLabelDrawn
    label.new(bar_index, high, "▼ SELL\nE: " + str.tostring(close),
      style=label.style_label_down, color=color.new(color.red, 30), textcolor=color.red, size=size.normal)
    sellLabelDrawn := true

// ═══════════════════════════════════════════════
// ALERTS
// ═══════════════════════════════════════════════

alertcondition(buyCondition, "BUY Signal", "🟢 BUY: {{ticker}} at {{close}}")
alertcondition(sellCondition, "SELL Signal", "🔻 SELL: {{ticker}} at {{close}}")
```

### How to Convert Any Logic to Pine Script

Indicators are built on three fundamental building blocks. The same patterns apply regardless of what the indicator does:

**1. Conditions → Signals**
```pinescript
// Define your detection conditions as boolean expressions
// User describes: "buy when X happens"
// You translate: condition = (math/logic that represents X)

buyCondition  = close > ta.sma(close, 20) and volume > ta.sma(volume, 20)
sellCondition = close < ta.sma(close, 50) and rsi > 70

// Always use [1] history offsets to avoid repainting
// Always capture conditions at bar close using var
```

**2. Calculations → Values**
```pinescript
// Extract the math from the user's description
// Each calculation feeds into conditions or visualizations

atrVal  = ta.atr(atrLength)           // Volatility context
smaFast = ta.sma(close, fastLen)      // Trend direction
smaSlow = ta.sma(close, slowLen)      // Trend filter
rsiVal  = ta.rsi(close, rsiLen)       // Momentum
```

**3. Step-by-step translation process:**
```
User says:                    You produce:
"Detect when RSI crosses     →  rsiVal = ta.rsi(close, 14)
 above 70 and price is       →  overbought = ta.crossover(rsiVal, 70)
 above the 200 SMA"          →  above200 = close > ta.sma(close, 200)
                              →  signal = overbought and above200
```

---

## Visual Design Best Practices

### Color Palette Guidelines

```pinescript
// Use opacity (alpha) to establish visual hierarchy
// Lower alpha = less important

// Background fills: alpha 80-90 (very subtle)
// Zone boxes: alpha 10-20 (barely visible)
// Key zones: alpha 40-60 (visible but not dominant)
// Signal labels: alpha 0-30 (bright for attention)
// Lines: alpha 0-40 (solid to subtle)

// Professional defaults:
color.buy      = color.new(color.green, 0)     // Solid green for buy arrows
color.sell     = color.new(color.red, 0)       // Solid red for sell arrows
color.zone     = color.new(color.blue, 85)     // Very transparent for zones
color.line     = color.new(color.gray, 50)     // Subtle reference lines

// Define in a section at the top of your script — name them by purpose, not hardcoded logic:
var color COLOR_BULLISH = color.new(color.green, 30)
var color COLOR_BEARISH = color.new(color.red, 30)
var color COLOR_NEUTRAL = color.new(color.gray, 50)
var color COLOR_ZONE    = color.new(color.blue, 85)
```

### Drawing Object Management

```pinescript
// CRITICAL: Pine Script has limits on drawing objects
// Default: 50 lines, 50 labels, 50 boxes

// Always clean up old objects:
var line myLine   = na
var box  myBox    = na
var label myLabel = na

// Delete strategy: always reuse existing objects
if condition and not na(myLine)
    line.delete(myLine)
    myLine := line.new(bar_index, price, bar_index + lookahead, price,
      color=color.new(color.red, 40), style=line.style_solid, width=1)

// Box cleanup pattern
if condition
    if not na(myBox)
        box.delete(myBox)
    myBox := box.new(bar_index, top, bar_index + lookahead, bottom,
      bgcolor=color.new(color.blue, 85), border_color=color.new(color.blue, 40))

// Label cleanup with guards against duplicates
var bool labelDrawn = false
// Reset on new bar
if bar_index != signalBar
    labelDrawn := false

if condition and not labelDrawn
    label.new(...)
    labelDrawn := true
```

### Plot Styles Reference

```pinescript
// Line styles
plot(series, "Title", color, width, plot.style_line)          // Solid line (default)
plot(series, "Title", color, width, plot.style_linebr)        // Line with breaks at na
plot(series, "Title", color, width, plot.style_circles)       // Dots
plot(series, "Title", color, width, plot.style_cross)         // Crosses
plot(series, "Title", color, width, plot.style_area)          // Filled area to zero
plot(series, "Title", color, width, plot.style_stepline)      // Stair-step
plot(series, "Title", color, width, plot.style_stepline_diamond) // Stepped with diamonds
plot(series, "Title", color, width, plot.style_columns)       // Histogram bars
plot(series, "Title", color, width, plot.style_histogram)     // Thin bars from zero

// Fill between two plots
p1 = plot(series1, ...)
p2 = plot(series2, ...)
fill(p1, p2, color=color.new(color.blue, 80))

// Hline for horizontal reference
hline(price, "Level", color=color.gray, linestyle=hline.style_dashed)

// Plotshape for markers
plotshape(condition, "Title", shape.labelup, location.belowbar, color, size=size.normal, text="BUY")
plotshape(condition, "Title", shape.labeldown, location.abovebar, color, size=size.normal, text="SELL")
plotshape(condition, "Title", shape.diamond, location.belowbar, color)
plotshape(condition, "Title", shape.xcross, location.abovebar, color)

// Plotchar for small symbols (lighter weight than plotshape)
plotchar(condition, "Title", "▲", location.belowbar, color)
```

### Info Table Pattern

```pinescript
// Display indicator info on the chart
var infoTable = table.new(position.top_right, 2, 4,
  frame_width=1, frame_color=color.new(color.gray, 80), border_color=color.new(color.gray, 60),
  bgcolor=color.new(color.black, 70))

if barstate.islast
    // Header row spanning 2 columns
    table.cell(infoTable, 0, 0, "📊 INDICATOR NAME",
      text_color=color.blue, text_size=size.small, text_halign=text.align_center, bgcolor=color.new(color.blue, 85))
    table.cell(infoTable, 1, 0, "", bgcolor=color.new(color.blue, 85))

    // Data rows
    table.cell(infoTable, 0, 1, "Signal:", text_color=color.gray, text_size=size.small)
    table.cell(infoTable, 1, 1, buySignal ? "BUY" : sellSignal ? "SELL" : "NEUTRAL",
      text_color=buySignal ? color.green : sellSignal ? color.red : color.gray, text_size=size.small)

    table.cell(infoTable, 0, 2, "Conf:", text_color=color.gray, text_size=size.small)
    table.cell(infoTable, 1, 2, str.tostring(math.round(confidence, 2)),
      text_color=color.white, text_size=size.small)

    table.cell(infoTable, 0, 3, "Trades:", text_color=color.gray, text_size=size.small)
    table.cell(infoTable, 1, 3, str.tostring(dailyTradeCount),
      text_color=color.white, text_size=size.small)
```

---

## Repainting Prevention Checklist

**Repainting** is when a signal changes after the bar has closed. It invalidates backtest results and misleads live trading.

### ✅ Safe Patterns (No Repainting)

```pinescript
// Pattern 1: Use confirmed close values only
buySignal = close > ta.highest(high, 20)[1]     // [1] ensures we use PREVIOUS bar's high

// Pattern 2: Capture signal at bar close
if close > ta.highest(high, 20)[1]
    var bool signal = false
    signal := true                               // Fixed at current bar, can't change

// Pattern 3: Use barstate.isconfirmed for live bars
if barstate.isconfirmed and condition
    signal := true                               // Only fires after bar fully closes

// Pattern 4: request.security() with lookahead=off
htfValue = request.security(syminfo.tickerid, "D", high[1], lookahead=barmerge.lookahead_off)
```

### ❌ Unsafe Patterns (Repainting Risk)

```pinescript
// NEVER use these patterns — they cause repainting:

// Using close without history reference in intra-bar conditions
if close > ta.highest(high, 20)    // Uses current bar's close — REPAINTS

// Using request.security() without [1] offset
htfValue = request.security(syminfo.tickerid, "D", high)    // REPAINTS on current bar

// Using timenow in signal logic
if close > timenow                  // timenow is real-time — REPAINTS

// Using varip incorrectly
varip int count = 0                // varip can cause mismatch between live and historical
```

---

## Alert System Pattern

```pinescript
// ═══════════════════════════════════════════════
// ALERTS
// ═══════════════════════════════════════════════

enableAlerts = input.bool(true, "Enable Alerts", group="Alerts")

// Method 1: alertcondition() — creates selectable alerts in TradingView
alertcondition(enableAlerts and buyCondition, "BUY Signal", "🟢 BUY {{ticker}} at {{close}}")
alertcondition(enableAlerts and sellCondition, "SELL Signal", "🔻 SELL {{ticker}} at {{close}}")

// Method 2: alert() — fires directly (more dynamic, supports variables)
if enableAlerts and buyCondition
    alert("🟢 BUY " + syminfo.ticker + " at " + str.tostring(close), alert.freq_once_per_bar)

if enableAlerts and sellCondition
    alert("🔻 SELL " + syminfo.ticker + " at " + str.tostring(close), alert.freq_once_per_bar)

// Alert message best practices:
// Include: direction, ticker, entry price, stop loss, take profit
// Format: "🟢/🔻 STRATEGY_NAME: BUY/SELL at {price} | SL {sl} | TP {tp}"
```

---

## Complex Visuals: Generic Approach

When the user wants a dense indicator with many visual elements, build it generically from these reusable patterns:

**Pattern 1: Multi-Layer Visuals**
```pinescript
// Generic layering — adjust per the user's requirements
// Layer 1: Background fills / zones (alpha 85-95)
// Layer 2: Reference lines / S/R levels (alpha 40-70)
// Layer 3: Core data display (lines, indicators, alpha 20-50)
// Layer 4: Actionable signals (arrows, labels, alpha 0-30)
// Layer 5: Current state / active levels (alpha 0-10)
```

**Pattern 2: Multi-Table Dashboard**
```pinescript
// Create N tables for N sections of info
var table section1 = table.new(position.top_right, 2, 4,
  frame_color=color.new(color.blue, 60), bgcolor=color.new(color.black, 80))
var table section2 = table.new(position.middle_right, 2, 4,
  frame_color=color.new(color.gray, 40), bgcolor=color.new(color.black, 70))

// Populate on last bar
if barstate.islast
    // table.cell() for each row in section 1
    // table.cell() for each row in section 2
```

**Pattern 3: High Object Limits**
```pinescript
// Set based on the user's visual requirements
indicator("Complex Indicator", overlay=true,
  max_lines_count=200, max_labels_count=200, max_boxes_count=100, dynamic_requests=false)

// Always delete old objects before creating new ones
var line refLine = na
if condition
    if not na(refLine)
        line.delete(refLine)
    refLine := line.new(bar_index, price, bar_index + lookahead, price,
      color=color.new(color.gray, 40))
```

### Visual Layering Strategy

When building indicators with many visual elements, apply this layering priority to establish visual hierarchy:

| Layer | Element | Alpha Range | Purpose |
|-------|---------|-------------|---------|
| 1 (background) | Zone boxes, fills | 85-95 | Context — barely visible |
| 2 | Reference lines, levels | 40-70 | Framework |
| 3 | Moving data (MAs, bands) | 20-50 | Core display |
| 4 | Signal markers (arrows, labels) | 0-30 | Actionable signals |
| 5 (foreground) | Current price, active SL/TP | 0-10 | Immediate attention |

This ensures the most important information has the highest visual priority, regardless of what the indicator does.

---

## Performance Optimization

### Drawing Object Limits

```pinescript
// Set explicit limits in indicator()/strategy() declaration
indicator("My Indicator", overlay=true,
  max_labels_count=50,       // Default: 50. Increase only if needed.
  max_lines_count=50,        // Default: 50
  max_boxes_count=50,        // Default: 50
  dynamic_requests=false)    // v6: always set explicitly — saves memory
```

### Efficient Calculation Patterns

```pinescript
// BAD: Recalculating expensive values multiple times
if condition1
    val = ta.sma(close, 50)
if condition2
    val = ta.sma(close, 50)

// GOOD: Calculate once, reference everywhere
sma50 = ta.sma(close, 50)
if condition1
    // use sma50
if condition2
    // use sma50

// BAD: Multiple ATR calculations
stop1 = ta.atr(14) * 1.5
stop2 = ta.atr(14) * 2.0

// GOOD: Single ATR calculation
atr = ta.atr(14)
stop1 = atr * 1.5
stop2 = atr * 2.0

// Use var for state that shouldn't recalculate every bar
var float accumulatedValue = 0.0
accumulatedValue += close    // Persists across bars
```

### Lookahead Prevention

```pinescript
// request.security() lookahead rules:
// 1. Always offset by [1] to use the confirmed previous bar
// 2. Use lookahead=barmerge.lookahead_off

// SAFE:
htfHigh = request.security(syminfo.tickerid, "D", high[1], lookahead=barmerge.lookahead_off)

// DANGEROUS (lookahead bias):
htfHigh = request.security(syminfo.tickerid, "D", high)    // Could see future
```

---

## Script Structure Template

```pinescript
//@version=6
indicator("Professional Indicator", overlay=true,
  max_labels_count=50, max_lines_count=50, max_boxes_count=50, dynamic_requests=false)

// ═══════════════════════════════════════════════════════════════════════════
// 1. INPUTS
// ═══════════════════════════════════════════════════════════════════════════
// ... input.*() declarations organized by group

// ═══════════════════════════════════════════════════════════════════════════
// 2. COMMON CALCULATIONS
// ═══════════════════════════════════════════════════════════════════════════
// ... atr, moving averages, etc.

// ═══════════════════════════════════════════════════════════════════════════
// 3. HELPER FUNCTIONS
// ═══════════════════════════════════════════════════════════════════════════
// ... user-defined helper functions

// ═══════════════════════════════════════════════════════════════════════════
// 4. STATE VARIABLES (var declarations)
// ═══════════════════════════════════════════════════════════════════════════
// ... var signal states, line/box/label references, counters

// ═══════════════════════════════════════════════════════════════════════════
// 5. SIGNAL LOGIC
// ═══════════════════════════════════════════════════════════════════════════
// ... state machines, condition checks, signal generation

// ═══════════════════════════════════════════════════════════════════════════
// 6. VISUALIZATION
// ═══════════════════════════════════════════════════════════════════════════
// ... plots, fills, boxes, lines, labels, tables

// ═══════════════════════════════════════════════════════════════════════════
// 7. ALERTS
// ═══════════════════════════════════════════════════════════════════════════
// ... alertcondition(), alert()

// ═══════════════════════════════════════════════════════════════════════════
// 8. INFO TABLE
// ═══════════════════════════════════════════════════════════════════════════
// ... table.cell() on barstate.islast
```

---

## The Validation Loop

Every Pine Script you build MUST go through this loop:

```mermaid
graph LR
    A[Write Code] --> B[Static Analysis]
    B --> C{Issues Found?}
    C -->|Yes| D[Fix Issues]
    D --> B
    C -->|No| E[Copy to TradingView]
    E --> F[Verify Compilation]
    F --> G{Compiler Errors?}
    G -->|Yes| H[Debug & Fix]
    H --> E
    G -->|No| I[Test on Charts]
```

### Step-by-step:

1. **Write** the Pine Script code
2. **Validate** with `python .agents/skills/pine-script-builder/scripts/pine_validator.py script.pine`
3. **Fix** all errors (🚨), then warnings (⚠️), then info items (ℹ️)
4. **Re-validate** until no errors remain
5. **Copy** to TradingView Pine Editor
6. **Verify** TradingView shows no compilation errors
7. **Test** on 3+ symbols across multiple timeframes
8. **Check** for visual correctness (labels, lines, boxes display properly)

---

## Common Errors & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `Undeclared identifier 'sma'` | Using v5 names in v6 | Use `ta.sma()` instead |
| `Cannot use 'nz' with argument of type 'bool'` | v6 removed nz(bool) | Use `myBool[1]` instead |
| `line' cannot be used with 'na'` | v6 removed `= na` for unique types | Use `color.new(color.red, 50)` for colors |
| `'transp' is not a valid parameter` | v6 removed transp | Use `color.new(color.red, 50)` |
| `Script execution time exceeded` | Too many drawing objects | Reduce limits or clean up objects |
| `Cannot call 'request.security' with lookahead` | v6 syntax change | Use `request.security(ticker, tf, expr, lookahead=barmerge.lookahead_off)` |
| `Inconsistent function return types` | Multiple return paths with different types | Ensure all return paths produce the same type |
| `Mismatched input '=' expecting ':='` | Trying to reassign without `:=` | Use `:=` for variable reassignment |

---

## Output Format

Always present Pine Script code in a complete, copy-pasteable format with:

1. Full script (not just snippets) for indicators under 200 lines
2. Key sections with clear section headers
3. Comments explaining non-obvious logic
4. The validation results and any fixes applied

## Reference Files

- `references/indicator-patterns.md` — Additional indicator templates and examples
- `references/common-errors.md` — Extended error reference
- `references/universal-concepts.md` — Universal trading concepts and calculations

## Scripts

- `scripts/pine_validator.py` — Python static analyzer for Pine Script v6
- `scripts/pine_syntax_checker.py` — Syntax checker (brackets, indentation, colons)

## Evals

- `evals/evals.json` — Test cases for skill validation
