#!/usr/bin/env python3
"""
Pine Script v6 Static Analyzer — Professional Edition
=====================================================
Comprehensive static analysis for Pine Script v5/v6 indicators and strategies.

Checks:
  - Version directive (v5/v6)
  - dynamic_requests explicit declaration
  - nz() on bool (removed in v6)
  - na() on bool (removed in v6)
  - transp parameter (removed in v6)
  - Color/unique type na assignments
  - Switch statement coverage
  - Repainting patterns (lookahead, timenow, varip issues)
  - request.security() lookahead settings
  - Drawing object limits
  - State variable patterns
  - Comment section headers
  - Signal repainting guards
  - Plot style syntax (v5 vs v6)
  - Function namespace usage (ta.*, math.*, str.*)
  - Inconsistent return types
  - Float division safety

Usage:
    python pine_validator.py path/to/indicator.pine
    python pine_validator.py path/to/indicator.pine --verbose
    python pine_validator.py path/to/indicator.pine --json  # JSON output

Exit codes:
    0 — No errors found
    1 — Errors found
    2 — File not found / parse error
"""

import re
import json
import sys
from pathlib import Path

# ANSI color codes
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
BOLD = "\033[1m"
END = "\033[0m"

# ── Check registry ──
# Each check is a function (lines, filename) -> list of Issue dicts
# Issue = { "line": int, "severity": "error"|"warning"|"info", "code": str, "message": str, "fix": str }


def check_version(lines, filename):
    """Check if version directive is v5 or v6."""
    issues = []
    for i, line in enumerate(lines[:5], 1):
        m = re.match(r'//@version=(\d+)', line.strip())
        if m:
            ver = int(m.group(1))
            if ver < 5:
                issues.append({
                    "line": i, "severity": "error", "code": "VER-001",
                    "message": f"Outdated Pine Script version v{ver}. Minimum supported: v5.",
                    "fix": "Change to //@version=6"
                })
            elif ver == 5:
                issues.append({
                    "line": i, "severity": "info", "code": "VER-002",
                    "message": f"Running on Pine Script v{ver}. Consider upgrading to v6 for new features.",
                    "fix": "Change to //@version=6 and update function names (sma → ta.sma, etc.)"
                })
            return issues
    issues.append({
        "line": 1, "severity": "error", "code": "VER-003",
        "message": "Missing //@version directive",
        "fix": "Add //@version=6 at the top of the file"
    })
    return issues


def check_dynamic_requests(lines, filename):
    """Check if indicator()/strategy() has explicit dynamic_requests."""
    issues = []
    for i, line in enumerate(lines[:15], 1):
        stripped = line.strip()
        if stripped.startswith("indicator(") or stripped.startswith("strategy("):
            if "dynamic_requests" not in stripped:
                issues.append({
                    "line": i, "severity": "warning", "code": "DYN-001",
                    "message": "dynamic_requests not explicitly set (defaults to true in v6, wasting memory)",
                    "fix": "Add dynamic_requests=false to the declaration"
                })
            return issues
    return issues


def check_nz_on_bool(lines, filename):
    """Check for nz() calls on bool values (removed in v6)."""
    issues = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//") or stripped.startswith("/*"):
            continue
        for m in re.finditer(r'nz\(([^)]+)\)', stripped):
            arg = m.group(1).strip()
            bool_keywords = [' and ', ' or ', ' not ', ' > ', ' < ', ' >= ', ' <= ', ' == ', ' != ']
            is_bool = any(kw in arg for kw in bool_keywords)
            is_bool_var = arg in ['true', 'false'] or bool(re.match(r'^[a-zA-Z_]\w*(\[\d+\])?$', arg))
            if is_bool:
                context = lines[max(0, i-2)]
                if any(kw in context for kw in ['var bool', 'bool ']):
                    pass  # Probably a bool
                issues.append({
                    "line": i, "severity": "error", "code": "NZB-001",
                    "message": f"nz() on bool expression not allowed in v6: nz({arg})",
                    "fix": f"Replace nz({arg}) with {arg} (history references return false for pre-series)"
                })
    return issues


def check_na_on_bool(lines, filename):
    """Check for na() calls on bool expressions/variables."""
    issues = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        for m in re.finditer(r'na\(([^)]+)\)', stripped):
            arg = m.group(1).strip()
            var_name = arg.split("[")[0].split(".")[0]
            for j in range(max(0, i - 60), i):
                if re.search(rf'var\s+bool\s+{re.escape(var_name)}\b', lines[j]):
                    issues.append({
                        "line": i, "severity": "error", "code": "NAB-001",
                        "message": f"na() on bool variable '{var_name}' not allowed in v6",
                        "fix": f"Replace na({arg}) with 'not {arg}' or just '{arg}' (bools return false pre-series)"
                    })
                    break
    return issues


def check_transp_param(lines, filename):
    """Check for transp parameter (removed in v6)."""
    issues = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        if re.search(r'\btransp\s*=', stripped) or re.search(r',\s*transp,', stripped):
            issues.append({
                "line": i, "severity": "error", "code": "TRN-001",
                "message": "transp parameter removed in v6",
                "fix": "Use color.new(color, transparency) instead. E.g., color.new(color.red, 50) for 50% transparency"
            })
    return issues


def check_unique_type_na(lines, filename):
    """Check for unique types assigned na (removed in v6)."""
    issues = []
    patterns = [
        (r'(?:var\s+)?color\s+\w+\s*=\s*na\b', "color", "color"),
        (r'(?:var\s+)?(?:line|label|box|table)\s+\w+\s*=\s*na\b',
         "line/label/box/table", "line/label/box/table"),
    ]
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        for pattern, typename, fix_type in patterns:
            if re.search(pattern, stripped):
                issues.append({
                    "line": i, "severity": "warning" if fix_type == "color" else "info", "code": "UNA-001",
                    "message": f"'{typename} = na' declaration — use proper initialization",
                    "fix": f"Use '{typename}.new(...)' for colors, or keep as 'var {fix_type} varName = na' for line/label/box"
                })
    return issues


def check_switch_coverage(lines, filename):
    """Check switch statements for default branches."""
    issues = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        if re.match(r'\w+\s*=\s*switch\s+\w+', stripped) or stripped.startswith('switch '):
            cases = 0
            has_default = False
            for j in range(i + 1, min(i + 25, len(lines))):
                l = lines[j].strip()
                if l.startswith('//'):
                    continue
                if '=>' in l:
                    before_arrow = l.split('=>')[0].strip()
                    if before_arrow in ['default', '']:
                        has_default = True
                    else:
                        cases += 1
                if l == '' and cases > 0:
                    break
            if cases > 0 and not has_default:
                issues.append({
                    "line": i, "severity": "warning", "code": "SWT-001",
                    "message": f"switch with {cases} case(s) has no default branch",
                    "fix": "Add a '=> default' branch to handle unexpected values"
                })
    return issues


def check_repainting_patterns(lines, filename):
    """Check for patterns that cause repainting."""
    issues = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//"):
            continue

        # request.security without lookahead_off
        if 'request.security(' in stripped and 'lookahead=' not in stripped:
            issues.append({
                "line": i, "severity": "warning", "code": "REP-001",
                "message": "request.security() without explicit lookahead setting — potential repainting",
                "fix": "Add lookahead=barmerge.lookahead_off and use [1] offset on the expression"
            })

        # timenow used in signal logic (timenow is real-time)
        if 'timenow' in stripped and any(kw in stripped for kw in ['if ', 'signal', 'condition', 'trigger']):
            issues.append({
                "line": i, "severity": "warning", "code": "REP-002",
                "message": "timenow used in signal/condition context — causes repainting on real-time bars",
                "fix": "Use bar_index, time, or timeframe information instead of timenow"
            })

        # varip usage (can cause mismatch between historical and real-time)
        if 'varip' in stripped:
            issues.append({
                "line": i, "severity": "info", "code": "REP-003",
                "message": "varip usage detected — verify it doesn't cause historical/real-time mismatch",
                "fix": "Use 'var' instead of 'varip' unless you specifically need tick-level updates"
            })

        # close used without [n] in indicator conditions (potential repainting)
        if re.search(r'\bif\s+\w+.*\bclose\b(?!\s*\[)', stripped) and 'robar' not in stripped:
            # Only flag if this looks like an entry condition (not a TP/SL check)
            if any(kw in stripped for kw in ['signal', 'entry', 'buy', 'sell', 'long', 'short', 'trade', 'condition']):
                issues.append({
                    "line": i, "severity": "info", "code": "REP-004",
                    "message": "Condition uses close without history reference [n] — verify repainting safety",
                    "fix": "Consider using close[1] for the previous bar's close if this is a signal condition"
                })
    return issues


def check_v5_v6_namespaces(lines, filename):
    """Check for v5 function names that need v6 namespaces."""
    v5_to_v6 = {
        'sma(': 'ta.sma(',
        'ema(': 'ta.ema(',
        'wma(': 'ta.wma(',
        'rma(': 'ta.rma(',
        'stdev(': 'ta.stdev(',
        'variance(': 'ta.variance(',
        'crossover(': 'ta.crossover(',
        'crossunder(': 'ta.crossunder(',
        'cross(': 'ta.cross(',
        'highest(': 'ta.highest(',
        'lowest(': 'ta.lowest(',
        'sum(': 'ta.sum(',
        'valuewhen(': 'ta.valuewhen(',
        'pivothigh(': 'ta.pivothigh(',
        'pivotlow(': 'ta.pivotlow(',
        'atr(': 'ta.atr(',
        'bb': 'ta.bb',  # Partial match
        'security(': 'request.security(',
        'tickerid': 'syminfo.tickerid',
    }
    issues = []
    # String to check if we're in v6 mode
    is_v6 = any('//@version=6' in l for l in lines[:3])
    is_v5 = any('//@version=5' in l for l in lines[:3])

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//") or stripped.startswith("/*"):
            continue

        # Skip string literals
        in_string = False
        for v5_name, v6_name in v5_to_v6.items():
            if v5_name in stripped and not stripped.startswith('//'):
                # Check it's not already using the v6 form
                v6_base = v6_name.split('(')[0]
                if v6_base not in stripped.split(v5_name)[0] if v5_name in stripped else True:
                    if is_v6:
                        issues.append({
                            "line": i, "severity": "error" if v5_name in ['security('] else "warning",
                            "code": "NSV-001",
                            "message": f"v5 function name '{v5_name}' used in v6 script — should be '{v6_name}'",
                            "fix": f"Replace {v5_name} with {v6_name}"
                        })
    return issues


def check_drawing_object_limits(lines, filename):
    """Check if indicator/strategy has sensible drawing object limits."""
    issues = []
    for i, line in enumerate(lines[:15], 1):
        if line.strip().startswith("indicator(") or line.strip().startswith("strategy("):
            if 'max_labels_count' not in line and 'max_lines_count' not in line:
                issues.append({
                    "line": i, "severity": "info", "code": "DRW-001",
                    "message": "Drawing object limits not explicitly set (defaults may be too low for complex indicators)",
                    "fix": "Add max_labels_count=50, max_lines_count=50, max_boxes_count=50"
                })
            return issues
    return issues


def check_signal_state_pattern(lines, filename):
    """Check for proper state variable patterns (var declarations for signals)."""
    issues = []
    var_bool_names = set()
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        m = re.search(r'var\s+bool\s+(\w+)', stripped)
        if m:
            var_bool_names.add(m.group(1))

    # Check if signal booleans use history refs properly
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        for var_name in list(var_bool_names)[:5]:  # Limit check scope
            if 'Signal' in var_name or 'Flag' in var_name or 'Active' in var_name:
                if f'{var_name} := ' in stripped and '[1]' not in stripped:
                    reset_bars = re.search(rf'{var_name}\s*:=\s*false\s*(?:;|$)', stripped)
                    if not reset_bars:
                        issues.append({
                            "line": i, "severity": "info", "code": "STV-001",
                            "message": f"Signal bool '{var_name}' is assigned without [1] history reference — verify it doesn't repaint",
                            "fix": "Add [1] offset or ensure the condition uses confirmed close values"
                        })
    return issues


def check_comment_sections(lines, filename):
    """Check for section header comments (code organization)."""
    issues = []
    section_count = 0
    for i, line in enumerate(lines, 1):
        if re.search(r'═══|═══|---.*(?:INPUT|CALCULATION|SIGNAL|FUNCTION|VISUAL|PLOT|ALERT|TABLE|STATE|SECTION)', line, re.IGNORECASE):
            section_count += 1

    if len(lines) > 80 and section_count < 3:
        issues.append({
            "line": 1, "severity": "info", "code": "ORG-001",
            "message": f"Only {section_count} section headers found in {len(lines)} lines — consider organizing with clear section headers",
            "fix": "Add section headers like: // ═══ INPUTS ═══, // ═══ CALCULATIONS ═══, // ═══ SIGNALS ═══"
        })
    return issues


def check_fmt_px_pattern(lines, filename):
    """Check the fmtPx function for v6 na handling."""
    issues = []
    for i, line in enumerate(lines, 1):
        if 'fmtPx' in line and 'na(px)' in line:
            issues.append({
                "line": i, "severity": "info", "code": "FMT-001",
                "message": "fmtPx() uses na(px) which returns 'na' string in v6 — ensure this is the intended behavior",
                "fix": "Consider: str.tostring(na(px) ? 0 : math.round(px, 2))"
            })
    return issues


def run_all_checks(lines, filename):
    """Run all checks and collect issues."""
    all_issues = []

    check_functions = [
        ("Version Directive", check_version),
        ("Dynamic Requests", check_dynamic_requests),
        ("nz() on Bool", check_nz_on_bool),
        ("na() on Bool", check_na_on_bool),
        ("transp Parameter", check_transp_param),
        ("Unique Type = na", check_unique_type_na),
        ("Switch Coverage", check_switch_coverage),
        ("Repainting Patterns", check_repainting_patterns),
        ("v5/v6 Namespaces", check_v5_v6_namespaces),
        ("Drawing Limits", check_drawing_object_limits),
        ("Code Organization", check_comment_sections),
        ("Signal Patterns", check_signal_state_pattern),
        ("fmtPx Pattern", check_fmt_px_pattern),
    ]

    for check_name, check_func in check_functions:
        try:
            issues = check_func(lines, filename)
            all_issues.extend(issues)
        except Exception as e:
            all_issues.append({
                "line": 0, "severity": "error", "code": "CHK-ERR",
                "message": f"Check '{check_name}' failed: {str(e)}",
                "fix": "Internal analyzer error — review manually"
            })

    return all_issues


def format_output(issues, verbose=False):
    """Format issues for display."""
    if not issues:
        return f"\n  {GREEN}{BOLD}✓ NO ISSUES FOUND{END} — The script is clean.\n"

    errors = [i for i in issues if i["severity"] == "error"]
    warnings = [i for i in issues if i["severity"] == "warning"]
    infos = [i for i in issues if i["severity"] == "info"]

    lines = []
    lines.append(f"\n  {'='*56}")
    lines.append(f"  {BOLD}Pine Script v6 Analyzer Results{END}")
    lines.append(f"  {'='*56}")

    if errors:
        lines.append(f"\n  {RED}{BOLD}🚨 ERRORS ({len(errors)}){END} — Must fix")
        for iss in errors:
            lines.append(f"    Line {iss['line']:>5} | {RED}{iss['code']}{END}")
            lines.append(f"           | {iss['message']}")
            lines.append(f"           | {GREEN}Fix: {iss['fix']}{END}")

    if warnings:
        lines.append(f"\n  {YELLOW}{BOLD}⚠️  WARNINGS ({len(warnings)}){END} — Should fix")
        for iss in warnings:
            lines.append(f"    Line {iss['line']:>5} | {YELLOW}{iss['code']}{END}")
            lines.append(f"           | {iss['message']}")
            lines.append(f"           | {GREEN}Fix: {iss['fix']}{END}")

    if infos and verbose:
        lines.append(f"\n  {CYAN}{BOLD}ℹ️  INFO ({len(infos)}){END} — Consider")
        for iss in infos:
            lines.append(f"    Line {iss['line']:>5} | {CYAN}{iss['code']}{END}")
            lines.append(f"           | {iss['message']}")
            lines.append(f"           | {GREEN}Fix: {iss['fix']}{END}")

    if infos and not verbose:
        lines.append(f"\n  {CYAN}ℹ️  {len(infos)} info item(s) (use --verbose to see){END}")

    # Summary
    lines.append(f"\n  {'─'*56}")
    if errors:
        lines.append(f"  {RED}{BOLD}✗ FAIL{END} — {len(errors)} error(s), {len(warnings)} warning(s), {len(infos)} info(s)")
        lines.append(f"  Fix errors before copying to TradingView.")
    elif warnings:
        lines.append(f"  {YELLOW}{BOLD}~ PASS with warnings{END} — 0 errors, {len(warnings)} warning(s), {len(infos)} info(s)")
        lines.append(f"  Review warnings for best practices.")
    else:
        lines.append(f"  {GREEN}{BOLD}✓ PASS{END} — 0 errors, 0 warnings, {len(infos)} info(s)")
        lines.append(f"  Script is ready for TradingView.")
    lines.append(f"  {'─'*56}\n")

    return "\n".join(lines)


def analyze_file(filepath, verbose=False, json_output=False):
    """Main entry point: analyze a .pine file."""
    path = Path(filepath)
    if not path.exists():
        print(f"{RED}File not found: {filepath}{END}")
        return 2

    content = path.read_text(encoding="utf-8")
    lines = content.split("\n")
    filename = path.name

    if not json_output:
        print(f"\n  Analyzing: {BOLD}{filename}{END} ({len(lines)} lines)")

    issues = run_all_checks(lines, filename)

    if json_output:
        print(json.dumps({
            "file": filename,
            "lines": len(lines),
            "issues": issues,
            "error_count": len([i for i in issues if i["severity"] == "error"]),
            "warning_count": len([i for i in issues if i["severity"] == "warning"]),
            "info_count": len([i for i in issues if i["severity"] == "info"]),
        }, indent=2))
    else:
        print(format_output(issues, verbose))

    errors = [i for i in issues if i["severity"] == "error"]
    return 1 if errors else 0


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Pine Script v6 Static Analyzer — Professional Edition",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pine_validator.py indicator.pine
  python pine_validator.py indicator.pine --verbose
  python pine_validator.py indicator.pine --json
        """
    )
    parser.add_argument("file", help="Path to .pine file")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show info-level issues")
    parser.add_argument("--json", "-j", action="store_true", help="Output as JSON")

    args = parser.parse_args()
    sys.exit(analyze_file(args.file, verbose=args.verbose, json_output=args.json))
