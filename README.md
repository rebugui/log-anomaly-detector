# Log Anomaly Detector

A powerful CLI tool for analyzing log files and detecting anomalies based on pattern frequency and configurable thresholds.

## 📋 Overview

Log Anomaly Detector helps you identify unusual patterns in your log files by:
- Analyzing log files for specific patterns using regular expressions
- Counting pattern occurrences and comparing against thresholds
- Providing color-coded, intuitive output for easy identification of issues
- Supporting custom patterns and thresholds for flexible monitoring

## ✨ Features

- **Regex Pattern Matching**: Flexible pattern detection using regular expressions
- **Threshold-based Detection**: Configurable thresholds for each pattern
- **Rich Output**: Beautiful, color-coded terminal output with severity levels
- **Custom Patterns**: Add your own patterns via command-line
- **Multiple Commands**: Analyze, search, and inspect log files
- **Anomaly Severity**: Automatic severity classification (low, medium, high, critical)

## 🚀 Installation

```bash
# Clone the repository
git clone <repository-url>
cd log-anomaly-detector

# Install dependencies using uv
uv sync

# Or using pip
pip install click rich
```

## 📖 Usage

### Basic Analysis

Analyze a log file with default patterns:

```bash
python -m log_anomaly_detector analyze sample.log
```

### Custom Patterns

Add custom patterns with the format `name:regex:threshold`:

```bash
python -m log_anomaly_detector analyze app.log \
  --pattern "ERROR:\bERROR\b:5" \
  --pattern "CRITICAL:\bCRITICAL\b:2"
```

### Override Thresholds

Override all default thresholds:

```bash
python -m log_anomaly_detector analyze app.log --threshold 15
```

### Show Only Anomalies

Display only patterns that exceed thresholds:

```bash
python -m log_anomaly_detector analyze app.log --anomalies-only
```

### Search for Patterns

Search for a specific pattern in a log file:

```bash
python -m log_anomaly_detector search app.log --pattern "Exception"
```

### Get File Information

Display information about a log file:

```bash
python -m log_anomaly_detector info app.log
```

### List Default Patterns

View all default detection patterns:

```bash
python -m log_anomaly_detector patterns
```

## 🎯 Default Patterns

The tool comes with sensible default patterns:

| Pattern | Regex | Threshold | Description |
|---------|-------|-----------|-------------|
| ERROR | `\bERROR\b` | 10 | General error messages |
| CRITICAL | `\bCRITICAL\b` | 5 | Critical system errors |
| WARNING | `\bWARNING\b|\bWARN\b` | 20 | Warning messages |
| Exception | `\bException\b|\bTraceback\b` | 3 | Exception occurrences |
| Failed | `\b[Ff]ailed\b|\bFAILURE\b` | 10 | Failed operations |
| Timeout | `\b[Tt]imeout\b|\bTIMEOUT\b` | 5 | Timeout errors |

## 📊 Example Output

```
╔══════════════════════════════════════════════════════════════════╗
║                   Log Analysis Summary                          ║
╠══════════════════════════════════════════════════════════════════╣
║ Log File: sample.log                                            ║
║ Total Lines: 50                                                 ║
║ Patterns Checked: 6                                             ║
║ Anomalies Found: 3                                              ║
╚══════════════════════════════════════════════════════════════════╝

╭──────────────────────────────────────────────────────────────────╮
│                   Pattern Analysis Results                       │
├──────────┬──────────────────┬──────────┬───────────┬─────────────┤
│ Status   │ Pattern          │   Count  │ Threshold │ Deviation   │
├──────────┼──────────────────┼──────────┼───────────┼─────────────┤
│ ✗        │ ERROR            │       25 │        10 │ +150.0%     │
│ ✗        │ CRITICAL         │        3 │         5 │ +0.0%       │
│ ✓        │ WARNING          │        5 │        20 │ 0.0%        │
╰──────────┴──────────────────┴──────────┴───────────┴─────────────╯
```

## 🔧 Command Reference

### `analyze`

Analyze a log file for anomalies.

**Arguments:**
- `LOG_FILE` - Path to the log file

**Options:**
- `--pattern, -p` - Add custom pattern (format: name:regex:threshold)
- `--threshold, -t` - Override default threshold for all patterns
- `--case-sensitive` - Enable case-sensitive matching
- `--show-lines, -n` - Number of sample lines to show (default: 5)
- `--anomalies-only` - Show only anomalies
- `--output, -o` - Save results to file

### `search`

Search for a specific pattern in a log file.

**Arguments:**
- `LOG_FILE` - Path to the log file

**Options:**
- `--pattern, -p` - Regex pattern to search (required)
- `--case-sensitive` - Enable case-sensitive search
- `--count-only` - Show only count of matches

### `info`

Display information about a log file.

**Arguments:**
- `LOG_FILE` - Path to the log file

### `patterns`

List all default detection patterns.

## 🏗️ Architecture

```
log_anomaly_detector/
├── __init__.py           # Package initialization
├── __main__.py           # Module entry point
├── cli.py                # CLI commands (Click)
├── config.py             # Configuration management
├── log_parser.py         # Log file parsing and regex matching
├── anomaly_detector.py   # Anomaly detection logic
└── reporter.py           # Output formatting (Rich)
```

## 📝 License

Copyright (C) 2026 rebugui

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published
by the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📮 Support

For issues and feature requests, please create an issue in the repository.
