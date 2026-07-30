# Common Pine Script Errors & Fixes

## TradingView Compiler Errors

### "Undeclared identifier 'sma'"
**Cause:** Using v5 function names in v6. Functions must use namespace prefixes.
**Fix:** `sma(close, 14)` → `ta.sma(close, 14)`

### "Cannot use 'nz' with argument of type 'bool'"
**Cause:** v6 removed `nz()` for boolean arguments.
**Fix:** `nz(myBool, false)` → `myBool[1]` (history reference returns false pre-series)

### "line cannot be used with 'na'"
**Cause:** v6 requires proper initialization for unique types.
**Fix:** `var color c = na` → `var color c = color.new(color.blue, 50)`

### "Mismatched input '=' expecting ':='"
**Cause:** Trying to reassign a variable without using the reassignment operator.
**Fix:** `myVar = newValue` → `myVar := newValue`

### "'transp' is not a valid parameter"
**Cause:** The `transp` parameter was removed in v6.
**Fix:** `plot(x, "y", color.red, transp=50)` → `plot(x, "y", color.new(color.red, 50))`

### "Cannot modify global variable in function"
**Cause:** Functions cannot modify var-declared variables defined at script scope.
**Fix:** Move the function inline, or use a library that supports mutable state.

### "Cannot call 'request.security' with argument 'lookahead'"
**Cause:** Invalid lookahead parameter syntax.
**Fix:** `request.security(ticker, tf, expr, lookahead=barmerge.lookahead_off)`

### "Script execution time exceeded"
**Cause:** Too many calculations, too many drawing objects, or an infinite loop.
**Fix:** Reduce drawing object limits, optimize calculations, check for `while` loop termination.

### "Out of depth: too many nested calls"
**Cause:** Excessive function nesting or recursion.
**Fix:** Flatten nested functions, avoid recursion, inline simple calculations.

### "The function 'x' was called with arguments that cannot be cast to any of its overloads"
**Cause:** Wrong argument type.
**Fix:** Check the function signature. E.g., `ta.sma()` takes a series and an integer length.

### "Inconsistent return types"
**Cause:** Function returns different types on different code paths.
**Fix:** Ensure all return paths return the same type:

```pipescript
// BAD
myFunc(x) =>
    if x > 0
        close      // returns float
    else
        false      // returns bool — inconsistent!

// GOOD
myFunc(x) =>
    if x > 0
        close
    else
        0.0        // also returns float
```

### "Variable 'x' was declared but never used"
**Cause:** Unused variable.
**Fix:** Remove it, or use it in your plots/computations.

### "The 'for' statement may be slow due to a large number of iterations"
**Cause:** `for` loops with many iterations.
**Fix:** Reduce loop iterations, use vectorized operations, consider if a loop is really needed.

## Runtime Errors

### "Study does not render anything on the chart"
**Cause:** All plots are `na` or display is `display.none`.
**Fix:** Ensure at least one plot has a valid value and `display=display.all`.

### "Buy/Sell signals not appearing"
**Cause:** Signal conditions might never be true, or labels are beyond the `max_labels_count` limit.
**Fix:** Check signal conditions with `plot()` for debugging. Verify object limits in `indicator()`.

### "Line/Box/Label not showing on chart"
**Cause:** Object limit reached, or the object was deleted unexpectedly.
**Fix:** Check `max_lines_count` / `max_boxes_count` in declaration. Ensure proper `line.delete()` patterns.

## v5 → v6 Migration Errors

| v5 Code | v6 Code |
|---------|---------|
| `sma(close, 14)` | `ta.sma(close, 14)` |
| `ema(close, 14)` | `ta.ema(close, 14)` |
| `stdev(close, 14)` | `ta.stdev(close, 14)` |
| `highest(high, 10)` | `ta.highest(high, 10)` |
| `lowest(low, 10)` | `ta.lowest(low, 10)` |
| `security(ticker, tf, expr)` | `request.security(ticker, tf, expr)` |
| `crossover(a, b)` | `ta.crossover(a, b)` |
| `crossunder(a, b)` | `ta.crossunder(a, b)` |
| `pivothigh(high, 5, 5)` | `ta.pivothigh(high, 5, 5)` |
| `pivotlow(low, 5, 5)` | `ta.pivotlow(low, 5, 5)` |
| `valuewhen(cond, src, 0)` | `ta.valuewhen(cond, src, 0)` |
| `plot(x, color.red, style=area)` | `plot(x, color.red, style=plot.style_area)` |
| `nz(boolVal)` | `boolVal[1]` |
| `transp=50` | `color.new(color, 50)` |
| `color = na` | `color.new(color.blue, 80)` |
| `dynamic_requests=true` (default) | Set `dynamic_requests=false` explicitly |

## Syntax Reference Quick-Checks

### Variable Assignment

```pipescript
// First declaration (use =)
myVar = 10

// Reassignment (must use :=)
myVar := myVar + 1

// VAR declaration (persists across bars)
var float persistentVar = 0.0
```

### If/Else Blocks

```pipescript
// v6-style if/else (requires colon)
if condition:
    doThing()
else if otherCondition:
    doOther()
else:
    doDefault()
```

### Switch Statement

```pipescript
// Switch with default (always include default!)
result = switch value
    "A" => 10
    "B" => 20
    => -1   // default — required for full coverage
```

### Function Definition

```pipescript
// Function using => syntax
addValues(a, b) =>
    a + b    // Last expression is the return value

// Multiple returns via tuple
multiReturn(a, b) =>
    [a + b, a - b]   // Return array
```

### Tuples (Returning Multiple Values)

```pipescript
// Destructure multiple return values
[sum, diff] = multiReturn(10, 5)
```

### Timeframe Constants

```pipescript
time("D")     // Daily
time("W")     // Weekly
time("M")     // Monthly
time("60")    // 60 minutes
time("240")   // 4 hours
```

## Common Logic Errors

### 1. Misplaced History References

```pipescript
// BAD: Uses current bar's close in condition
buySignal = close > ta.sma(close, 20)

// GOOD: Uses previous bar's sma for confirmation
buySignal = close > ta.sma(close, 20)[1]
```

### 2. Integer Division

```pipescript
// BAD: Integer division (Pine handles this but be careful)
ratio = 3 / 2   // 1.5 in Pine Script

// GOOD: Explicit float
ratio = 3.0 / 2.0   // 1.5
```

### 3. Comparing With na

```pipescript
// BAD: Direct comparison
if myVar == na

// GOOD: Use na() function
if na(myVar)
```

### 4. String Concatenation

```pipescript
// BAD: Using + for strings (works but str.tostring needed for numbers)
labelText = "Price: " + close

// GOOD: Use str.tostring() for numbers
labelText = "Price: " + str.tostring(close)
```

### 5. Color Transparency

```pipescript
// BAD: Using deprecated transp parameter
plot(x, color=color.red, transp=50)

// GOOD: Using color.new()
plot(x, color=color.new(color.red, 50))
```
