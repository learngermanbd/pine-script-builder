# Pine Script Builder — AI Skill for TradingView Indicator Development

> **Build, validate, and deploy professional TradingView indicators in Pine Script v5/v6 with AI-powered assistance.**

[![Skill Version](https://img.shields.io/badge/version-1.0.0-blue)](https://skills.sh)
[![Agent Compatibility](https://img.shields.io/badge/agents-Claude_Code%20%7C%20Cursor%20%7C%20Codex-brightgreen)](https://skills.sh)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

---

## Overview

This skill transforms any AI coding agent into a professional Pine Script developer. It covers the complete development lifecycle:

```
Design → Write → Validate → Fix → Deploy
```

### What You Can Build

- **Any Custom Indicator** — Moving averages, oscillators, volume analysis, divergence detectors, breakout scanners — whatever logic you describe
- **Multi-Strategy Systems** — Mode selectors, state machines, session-based trading systems
- **Strategy Scripts** — Backtestable strategies with entry/exit logic, SL/TP, and position sizing
- **Library Scripts** — Reusable function libraries with `export` keyword support
- **Complex Dashboards** — Multi-section info tables, leveled visual layers, multi-timeframe level maps

### What's Included

| Component | Description |
|-----------|-------------|
| **SKILL.md** | Complete workflow: design → write → validate → fix → deploy |
| **Pine Script v6 Reference** | Version directives, data types, input design, functions, state machines |
| **Universal Structural Templates** | 10 templates: MTF, crossover, threshold, fusion, pipeline, state machine, pivot, bar stats, dynamic threshold, condition-to-signal |
| **Static Validator** | `pine_validator.py` — 11 checks for v6 migration, repainting, best practices |
| **Syntax Checker** | `pine_syntax_checker.py` — bracket balance, indentation, colons, function references |
| **Error Reference** | 30+ Pine Script errors with causes and fixes |
| **Universal Concepts Library** | Trend, momentum, volatility, S/R, volume, position sizing, risk-reward, divergence, confluence — all as pure building blocks |
| **10 Structural Templates** | Reusable code structures for any indicator logic |

---

## Publishing to GitHub

Before users can install with `npx skills add`, push this skill to a public GitHub repository.

### Step 1: Create a GitHub Repository

1. Go to [github.com/new](https://github.com/new)
2. Name it `pine-script-builder`
3. Keep it **Public**
4. Do NOT initialize with README, .gitignore, or license
5. Click **Create repository**

### Step 2: Push the Skill

```bash
# Clone the empty repo (or use it as a remote)
git clone https://github.com/YOUR_USERNAME/pine-script-builder.git
cd pine-script-builder

# Copy the skill files into the repo
cp -r /path/to/.agents/skills/pine-script-builder/* .

# Commit and push
git add .
git commit -m "feat: add Pine Script Builder skill"
git push origin main
```

### Step 3: Share with the Community

Once pushed, anyone can install with:

```bash
npx skills add YOUR_USERNAME/pine-script-builder
```

Your skill will also become discoverable on [skills.sh](https://skills.sh/) automatically.

---

## Installation

### Prerequisites

- An AI coding agent that supports skills (Claude Code, Cursor, Codex, OpenCode, etc.)
- Python 3.8+ (for the validator scripts — **optional**, TradingView's compiler works standalone)
- [Node.js](https://nodejs.org/) (for the skills CLI)

### Quick Install

```bash
# Install from GitHub
npx skills add YOUR_USERNAME/pine-script-builder

# Install globally (available across all projects)
npx skills add YOUR_USERNAME/pine-script-builder -g

# See what's available before installing
npx skills add YOUR_USERNAME/pine-script-builder --list
```

### Manual Install

1. Clone or download this repository
2. Copy the `pine-script-builder` folder to your agent's skills directory:
   ```bash
   # Claude Code (project-level)
   cp -r pine-script-builder .claude/skills/

   # Claude Code (global)
   cp -r pine-script-builder ~/.claude/skills/

   # Cursor
   cp -r pine-script-builder ~/.cursor/skills/
   ```
3. The skill activates automatically when you ask to build Pine Script indicators

---

## Usage

### Building an Indicator

Simply describe what you want to your AI agent. The skill activates automatically:

> *"Build a Pine Script v6 indicator that detects when price breaks above a 20-period high with above-average volume. Show breakout arrows and add alerts."*

The agent will:
1. Extract your logic and design the indicator structure
2. Write the code using professional patterns
3. Validate it with the static analyzer
4. Present the complete copy-pasteable script

### Validating Existing Scripts

```bash
# Static analysis (v6 migration, repainting, best practices)
python pine-script-builder/scripts/pine_validator.py my_indicator.pine

# Syntax check (brackets, indentation, colons)
python pine-script-builder/scripts/pine_syntax_checker.py my_indicator.pine

# JSON output for programmatic consumption
python pine-script-builder/scripts/pine_validator.py --json my_indicator.pine
```

---

## Scripts Reference

### `pine_validator.py` — 11 Static Analysis Checks

| Check | Code | Severity | What It Detects |
|-------|------|----------|-----------------|
| Version directive | `VER-*` | Error | Missing or outdated `//@version` |
| Dynamic requests | `DYN-*` | Warning | Missing `dynamic_requests=false` |
| nz() on bool | `NZB-*` | Error | `nz(bool)` removed in v6 |
| na() on bool | `NAB-*` | Error | `na(bool)` removed in v6 |
| transp param | `TRN-*` | Error | `transp=` removed in v6 |
| Unique type = na | `UNA-*` | Warning | `color/line = na` removed in v6 |
| Switch coverage | `SWT-*` | Warning | Missing `default` branch |
| Repainting | `REP-*` | Warning | Lookahead, timenow, varip issues |
| v5→v6 namespaces | `NSV-*` | Warning | `sma()`→`ta.sma()`, etc. |
| Drawing limits | `DRW-*` | Info | Missing `max_labels_count` etc. |
| Signal state | `STV-*` | Info | Signal bool without history ref |

### `pine_syntax_checker.py` — 5 Syntax Checks

| Check | Code | What It Detects |
|-------|------|-----------------|
| Bracket balance | `SYN-*` | Unmatched `()`, `[]`, `{}` |
| Indentation | `STY-*` | Inconsistent spacing |
| Colons | `STY-*` | Missing `:` after `if`/`for`/`switch` |
| Function refs | `REF-*` | Unknown function names |
| String literals | `SYN-*` | Unterminated strings |

---

## File Structure

```
pine-script-builder/
├── SKILL.md                          # Main skill instructions
├── README.md                         # This file
├── LICENSE                           # MIT license
├── .gitignore                        # Ignore patterns
├── .skills.json                      # Skills CLI manifest
├── scripts/
│   ├── pine_validator.py             # Static analysis (11 checks)
│   └── pine_syntax_checker.py        # Syntax validation (5 checks)
├── references/
│   ├── common-errors.md              # 30+ error entries
│   ├── indicator-patterns.md         # 10 universal structural templates
│   └── universal-concepts.md         # Universal trading building blocks
└── evals/
    └── evals.json                    # 5 test cases, 40 assertions
```

---

## Requirements

- **AI Agent**: Any coding agent that supports the Agent Skills specification
- **Python**: 3.8+ (optional — only needed for local validation scripts)
- **TradingView account**: Required to paste and compile Pine Script on charts

---

## License

MIT — See [LICENSE](LICENSE) for details.

---

## Contributing

Contributions are welcome! Please open an issue or PR on GitHub.

1. Fork the repository
2. Create a feature branch
3. Add your structural pattern or fix
4. Submit a pull request

---

*Built for traders, by traders. This skill is not affiliated with TradingView.*
