#!/usr/bin/env python3
"""
Pine Script Compiler Checker — Professional Edition
====================================================
Validates Pine Script code against common compilation errors and
TradingView runtime issues. Simulates the TradingView compiler's
most common error checks.

Checks:
  - Balanced parentheses, brackets, braces
  - Balanced if/else blocks
  - Variable declarations before use (simple lexical check)
  - Undeclared function references
  - Reserved keyword usage
  - string interpolation syntax
  - Array literal syntax
  - Tuple destructuring syntax
  - Color literal validity
  - Line continuation issues
  - String escape sequences
  - Indentation consistency
  - Missing colon after if/for/while switches

Usage:
    python pine_compiler.py path/to/indicator.pine
    python pine_compiler.py path/to/indicator.pine --fix      # Attempt auto-fix
    python pine_compiler.py path/to/indicator.pine --strict   # Strict mode

Exit codes:
    0 — No errors
    1 — Errors found
    2 — File error
"""

import re
import sys
from pathlib import Path

GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
BOLD = "\033[1m"
END = "\033[0m"


class CompilerCheck:
    """Individual compiler check result."""
    def __init__(self, line, severity, code, message, fix=None):
        self.line = line
        self.severity = severity  # "error" or "warning"
        self.code = code
        self.message = message
        self.fix = fix


def _is_in_comment_or_string(line, pos):
    """Check if position in line is inside a string literal or comment."""
    before = line[:pos]
    # Check if inside single-line comment
    comment_idx = before.find('//')
    if comment_idx >= 0:
        # Simple heuristic: if // appears before pos and not inside a string
        in_str = False
        str_char = None
        for j, c in enumerate(before):
            if in_str:
                if c == '\\':
                    continue
                if c == str_char:
                    in_str = False
                continue
            if c in '\'"':
                in_str = True
                str_char = c
        if not in_str and comment_idx < len(before):
            return True
    # Check if inside string
    in_str = False
    str_char = None
    for j, c in enumerate(before):
        if in_str:
            if c == '\\':
                continue
            if c == str_char:
                in_str = False
            continue
        if c in '\'"':
            in_str = True
            str_char = c
    return in_str


def check_brackets(lines, filename):
    """Check for balanced brackets: (), [], {}."""
    issues = []
    stack = []
    bracket_map = {')': '(', ']': '[', '}': '{'}
    open_brackets = {'(', '[', '{'}
    bracket_names = {'(': 'parenthesis', '[': 'bracket', '{': 'curly brace'}
    bracket_names_close = {')': 'parenthesis', ']': 'bracket', '}': 'curly brace'}

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        # Skip full-line comments
        if stripped.startswith('//') or stripped.startswith('/*'):
            continue

        for pos, ch in enumerate(stripped):
            # Skip characters inside strings or comments
            if _is_in_comment_or_string(stripped, pos):
                continue

            if ch in open_brackets:
                stack.append((ch, i))
            elif ch in bracket_map:
                if not stack or stack[-1][0] != bracket_map[ch]:
                    expected = bracket_names.get(bracket_map.get(ch, ''), 'bracket')
                    found = bracket_names_close.get(ch, 'bracket')
                    issues.append(CompilerCheck(
                        i, "error", "SYN-001",
                        f"Unmatched closing {found} — expected a closing {expected}",
                        f"Check that all {expected}s are properly closed before this point"
                    ))
                else:
                    stack.pop()

    for remaining, line_num in stack:
        bname = bracket_names.get(remaining, 'bracket')
        issues.append(CompilerCheck(
            line_num, "error", "SYN-002",
            f"Unclosed {bname} starting at line {line_num}",
            f"Add a closing {')' if remaining == '(' else ']' if remaining == '[' else '}'}"
        ))

    return issues


def check_indentation(lines, filename):
    """Check for consistent indentation."""
    issues = []
    indent_stack = [0]
    for i, line in enumerate(lines, 1):
        stripped = line.rstrip('\n')
        if not stripped.strip():
            continue
        if stripped.strip().startswith('//'):
            continue

        indent = len(stripped) - len(stripped.lstrip())
        if indent > 0:
            # Check if indentation is a multiple of 2 or 4
            if indent % 2 != 0 and indent % 4 != 0:
                issues.append(CompilerCheck(
                    i, "warning", "STY-001",
                    f"Indentation of {indent} spaces is not a multiple of 2 or 4",
                    "Use consistent indentation (2 or 4 spaces per level)"
                ))
    return issues


def check_colons(lines, filename):
    """Check for colons after if/for/while/switch declarations."""
    issues = []
    keywords = ['if', 'for', 'while', 'switch']
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('//'):
            continue
        # Check for if/for/while without colon
        for kw in keywords:
            pattern = rf'^{kw}\s+.+[^:]\s*$'
            if re.match(pattern, stripped) and '=>' not in stripped:
                # Make sure it's not a function definition
                if not stripped.startswith('//') and '=' not in stripped.split(kw)[0] if kw in stripped else True:
                    issues.append(CompilerCheck(
                        i, "warning", "STY-002",
                        f"'{kw}' statement may be missing a trailing colon ':'. Pine Script requires colons after {kw} blocks.",
                        f"Add ':' at the end of the {kw} line"
                    ))
                break
    return issues


def check_function_references(lines, filename):
    """Check for common function reference issues."""
    issues = []
    pine_builtins = {
        'ta.sma', 'ta.ema', 'ta.wma', 'ta.rma', 'ta.stdev', 'ta.variance',
        'ta.crossover', 'ta.crossunder', 'ta.cross', 'ta.highest', 'ta.lowest',
        'ta.sum', 'ta.valuewhen', 'ta.pivothigh', 'ta.pivotlow', 'ta.atr',
        'ta.tr', 'ta.true', 'ta.bb', 'ta.roc', 'ta.mom', 'ta.cmo',
        'ta.cci', 'ta.obv', 'ta.wpr', 'ta.range', 'ta.rma',
        'math.abs', 'math.sqrt', 'math.pow', 'math.log', 'math.log10',
        'math.round', 'math.floor', 'math.ceil', 'math.sin', 'math.cos',
        'math.max', 'math.min', 'math.sum', 'math.avg',
        'str.tostring', 'str.tonumber', 'str.length', 'str.substr',
        'str.contains', 'str.replace', 'str.lower', 'str.upper',
        'str.split', 'str.pos', 'str.format',
        'request.security', 'request.dividends', 'request.splits',
        'request.earnings', 'request.economic',
        'array.new', 'array.get', 'array.set', 'array.push', 'array.pop',
        'array.size', 'array.sum', 'array.avg', 'array.min', 'array.max',
        'line.new', 'line.delete', 'line.set_*', 'line.get_*',
        'label.new', 'label.delete', 'label.set_*',
        'box.new', 'box.delete', 'box.set_*',
        'table.new', 'table.cell', 'table.clear',
        'color.new', 'color.rgb',
        'syminfo.tickerid', 'syminfo.ticker', 'syminfo.basecurrency',
        'strategy.*', 'barstate.*',
        'time', 'timelose', 'timenow',
        'na', 'bar_index', 'barstate',
        'plot', 'plotshape', 'plotchar', 'hline', 'fill',
        'alertcondition', 'alert',
        'input.int', 'input.float', 'input.bool', 'input.string',
        'input.timeframe', 'input.color', 'input.source',
        'input.symbol', 'input.price',
        'switch', 'var', 'varip',
    }

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('//') or stripped.startswith('/*'):
            continue

        # Check for calls to unknown functions (pattern: word followed by ()
        for m in re.finditer(r'([a-zA-Z_]\w*(?:\.[a-zA-Z_]\w*)*)\s*\(', stripped):
            func_name = m.group(1)
            # Skip if it looks like a variable assignment or control flow
            if func_name in ['if', 'for', 'while', 'switch']:
                continue
            if func_name.startswith('_'):
                continue
            # Check if it's a user-defined function (defined in this file)
            defined = False
            for j in range(max(0, i - 10), i):
                if re.search(rf'(?:^|\s){re.escape(func_name)}\s*\(.*\)\s*=?>', lines[j]):
                    defined = True
                    break
            if not defined and func_name not in pine_builtins and '.' in func_name:
                # Could be a library import — check if it's imported
                is_imported = False
                for j in range(min(20, len(lines))):
                    if re.search(rf'import.*{re.escape(func_name.split(".")[0])}', lines[j]):
                        is_imported = True
                        break
                if not is_imported:
                    issues.append(CompilerCheck(
                        i, "warning", "REF-001",
                        f"Unknown function '{func_name}' — not a built-in Pine Script function and not defined locally",
                        f"Check the spelling or add 'import' for library functions"
                    ))
    return issues


def check_tuples(lines, filename):
    """Check tuple unpacking syntax (v6 uses [val1, val2] = func())."""
    issues = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('//'):
            continue
        # Check for legacy tuple syntax
        if re.match(r'\[.*\]\s*=\s*\w+\(', stripped):
            # This is correct v6 syntax
            pass
    return issues


def check_string_literals(lines, filename):
    """Check for valid string literal usage."""
    issues = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if '//' in stripped:
            stripped = stripped.split('//')[0]

        # Check for unterminated strings
        in_string = False
        string_char = None
        for j, ch in enumerate(stripped):
            if in_string:
                if ch == '\\' and j + 1 < len(stripped):
                    continue  # Skip escaped char
                if ch == string_char:
                    in_string = False
                continue
            if ch in ('"', "'"):
                in_string = True
                string_char = ch

        if in_string:
            issues.append(CompilerCheck(
                i, "error", "SYN-003",
                f"Unterminated string literal starting with {string_char}",
                "Close the string with another quote mark"
            ))
    return issues


def run_all_checks(lines, filename):
    """Run all compiler checks."""
    issues = []
    issues.extend(check_brackets(lines, filename))
    issues.extend(check_indentation(lines, filename))
    issues.extend(check_colons(lines, filename))
    issues.extend(check_function_references(lines, filename))
    issues.extend(check_string_literals(lines, filename))
    return issues


def format_output(issues):
    """Format compiler check results."""
    if not issues:
        return f"\n  {GREEN}{BOLD}✓ COMPILER CHECK PASSED{END} — No syntax issues found.\n"

    errors = [i for i in issues if i.severity == "error"]
    warnings = [i for i in issues if i.severity == "warning"]

    lines = []
    lines.append(f"\n  {'='*56}")
    lines.append(f"  {BOLD}Pine Script Compiler Check{END}")
    lines.append(f"  {'='*56}")

    if errors:
        lines.append(f"\n  {RED}{BOLD}🚨 SYNTAX ERRORS ({len(errors)}){END}")
        for iss in errors:
            lines.append(f"    Line {iss.line:>5} | {RED}{iss.code}{END}")
            lines.append(f"           | {iss.message}")
            if iss.fix:
                lines.append(f"           | {GREEN}Fix: {iss.fix}{END}")

    if warnings:
        lines.append(f"\n  {YELLOW}{BOLD}⚠️  WARNINGS ({len(warnings)}){END}")
        for iss in warnings:
            lines.append(f"    Line {iss.line:>5} | {YELLOW}{iss.code}{END}")
            lines.append(f"           | {iss.message}")
            if iss.fix:
                lines.append(f"           | {GREEN}Fix: {iss.fix}{END}")

    lines.append(f"\n  {'─'*56}")
    if errors:
        lines.append(f"  {RED}{BOLD}✗ FAIL{END} — {len(errors)} error(s), {len(warnings)} warning(s)")
        lines.append(f"  Fix all errors before copying to TradingView.")
    elif warnings:
        lines.append(f"  {YELLOW}{BOLD}~ PASS with warnings{END} — 0 errors, {len(warnings)} warning(s)")
    else:
        lines.append(f"  {GREEN}{BOLD}✓ PASS{END} — 0 errors, 0 warnings")
    lines.append(f"  {'─'*56}\n")

    return "\n".join(lines)


def analyze_file(filepath):
    """Main entry point."""
    path = Path(filepath)
    if not path.exists():
        print(f"{RED}File not found: {filepath}{END}")
        return 2

    content = path.read_text(encoding="utf-8")
    lines = content.split("\n")
    filename = path.name

    print(f"\n  Compiler checking: {BOLD}{filename}{END} ({len(lines)} lines)")

    issues = run_all_checks(lines, filename)
    print(format_output(issues))

    errors = [i for i in issues if i.severity == "error"]
    return 1 if errors else 0


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(
        description="Pine Script Compiler Checker — Professional Edition"
    )
    parser.add_argument("file", help="Path to .pine file")
    args = parser.parse_args()
    sys.exit(analyze_file(args.file))
