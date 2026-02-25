# Log Anomaly Detector - User Manual

**Version:** 1.0.0  
**Author:** rebugui  
**License:** GNU Affero General Public License v3.0

---

## 📚 Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Main Functions](#main-functions)
5. [Command Reference](#command-reference)
6. [Usage Examples](#usage-examples)
7. [Advanced Features](#advanced-features)
8. [Troubleshooting](#troubleshooting)
9. [Best Practices](#best-practices)
10. [FAQ](#faq)

---

## 1. Introduction

### What is Log Anomaly Detector?

Log Anomaly Detector is a powerful command-line interface (CLI) tool designed to analyze log files and detect anomalies based on pattern frequency and configurable thresholds. It helps DevOps engineers, system administrators, and developers identify unusual patterns in their log files by:

- **Analyzing log files** for specific patterns using regular expressions
- **Counting pattern occurrences** and comparing against thresholds
- **Providing color-coded, intuitive output** for easy identification of issues
- **Supporting custom patterns** and thresholds for flexible monitoring
- **Filtering by time or line ranges** for targeted analysis

### Key Features

✅ **Regex Pattern Matching** - Flexible pattern detection using regular expressions  
✅ **Threshold-based Detection** - Configurable thresholds for each pattern  
✅ **Rich Output** - Beautiful, color-coded terminal output with severity levels  
✅ **Custom Patterns** - Add your own patterns via command-line  
✅ **Multiple Commands** - Analyze, search, and inspect log files  
✅ **Anomaly Severity** - Automatic severity classification (low, medium, high, critical)  
✅ **Time-based Filtering** - Analyze logs within specific time windows or ranges  
✅ **Line-based Filtering** - Analyze logs within specific line ranges  
✅ **Export Results** - Save analysis results to files  

### Use Cases

- **Production Monitoring**: Detect spikes in error rates
- **Log Analysis**: Identify patterns and anomalies in large log files
- **Performance Investigation**: Find timeout and failed operations
- **Security Auditing**: Monitor for critical errors and exceptions
- **DevOps Automation**: Integrate into CI/CD pipelines for log validation

---

## 2. Installation

### Prerequisites

- **Python**: Version 3.10 or higher
- **pip** or **uv** package manager

### Dependencies

The tool requires the following Python libraries:
- `click>=8.3.1` - For command-line interface
- `rich>=14.3.3` - For rich terminal output

### Installation Methods

#### Method 1: Using uv (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd log-anomaly-detector

# Install dependencies using uv
uv sync
```

#### Method 2: Using pip

```bash
# Clone the repository
git clone <repository-url>
cd log-anomaly-detector

# Install dependencies
pip install click rich
```

#### Method 3: Install from requirements.txt

```bash
# Clone the repository
git clone <repository-url>
cd log-anomaly-detector

# Install dependencies
pip install -r requirements.txt
```

### Verification

Verify the installation by running:

```bash
python -m log_anomaly_detector --version
```

Expected output:
```
log-anomaly-detector, version 1.0.0
```

---

## 3. Quick Start

### Your First Analysis

Analyze a log file with default patterns:

```bash
python -m log_anomaly_detector analyze sample.log
```

This will:
1. Scan the log file for predefined patterns (ERROR, WARNING, CRITICAL, etc.)
2. Count occurrences of each pattern
3. Compare against default thresholds
4. Display a color-coded summary with anomalies highlighted

### Understanding the Output

The tool provides three main sections:

1. **Summary Box**: Overview of the analysis
   - Log file name
   - Total lines analyzed
   - Number of patterns checked
   - Anomalies found

2. **Results Table**: Detailed pattern analysis
   - Status (✓ for normal, ✗ for anomaly)
   - Pattern name
   - Count of occurrences
   - Threshold value
   - Deviation percentage

3. **Anomaly Details**: Sample lines for each detected anomaly

---

## 4. Main Functions

### Core Commands

The tool provides four main commands:

| Command | Description |
|---------|-------------|
| `analyze` | Analyze a log file for anomalies |
| `search` | Search for a specific pattern in a log file |
| `info` | Display information about a log file |
| `patterns` | List all default detection patterns |

### Default Detection Patterns

The tool comes with sensible default patterns:

| Pattern | Regex | Threshold | Description |
|---------|-------|-----------|-------------|
| ERROR | `\bERROR\b` | 10 | General error messages |
| CRITICAL | `\bCRITICAL\b` | 5 | Critical system errors |
| WARNING | `\bWARNING\b\|\bWARN\b` | 20 | Warning messages |
| Exception | `\bException\b\|\bTraceback\b` | 3 | Exception occurrences |
| Failed | `\b[Ff]ailed\b\|\bFAILURE\b` | 10 | Failed operations |
| Timeout | `\b[Tt]imeout\b\|\bTIMEOUT\b` | 5 | Timeout errors |

### Anomaly Severity Levels

The tool automatically classifies anomalies into severity levels based on threshold deviation:

- **Low**: 0-25% above threshold
- **Medium**: 25-50% above threshold
- **High**: 50-100% above threshold
- **Critical**: >100% above threshold

---

## 5. Command Reference

### 5.1 analyze

Analyze a log file for anomalies.

**Syntax:**
```bash
python -m log_anomaly_detector analyze LOG_FILE [OPTIONS]
```

**Arguments:**
- `LOG_FILE` - Path to the log file to analyze (required)

**Options:**

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--pattern` | `-p` | text | None | Custom pattern (format: `name:regex:threshold`) |
| `--threshold` | `-t` | int | None | Override default threshold for all patterns |
| `--case-sensitive` | - | flag | False | Enable case-sensitive pattern matching |
| `--show-lines` | `-n` | int | 5 | Number of sample lines to show for each anomaly |
| `--anomalies-only` | - | flag | False | Show only anomalies (not all pattern results) |
| `--output` | `-o` | path | None | Save results to file |
| `--time-window` | - | int | None | Analyze only recent logs within time window (minutes) |
| `--start-time` | - | str | None | Start time for analysis (YYYY-MM-DD HH:MM:SS) |
| `--end-time` | - | str | None | End time for analysis (YYYY-MM-DD HH:MM:SS) |
| `--start-line` | - | int | None | Start analyzing from line N |
| `--end-line` | - | int | None | Stop analyzing at line N |

**Examples:**

```bash
# Basic analysis
python -m log_anomaly_detector analyze /var/log/app.log

# With custom patterns
python -m log_anomaly_detector analyze app.log \
  --pattern "ERROR:\bERROR\b:5" \
  --pattern "CRITICAL:\bCRITICAL\b:2"

# Override all thresholds to 15
python -m log_anomaly_detector analyze app.log --threshold 15

# Show only anomalies
python -m log_anomaly_detector analyze app.log --anomalies-only

# Analyze last 60 minutes
python -m log_anomaly_detector analyze app.log --time-window 60

# Analyze specific time range
python -m log_anomaly_detector analyze app.log \
  --start-time "2024-01-15 10:00:00" \
  --end-time "2024-01-15 12:00:00"

# Analyze specific line range
python -m log_anomaly_detector analyze app.log \
  --start-line 100 --end-line 500

# Save results to file
python -m log_anomaly_detector analyze app.log --output results.txt
```

### 5.2 search

Search for a specific pattern in a log file.

**Syntax:**
```bash
python -m log_anomaly_detector search LOG_FILE --pattern PATTERN [OPTIONS]
```

**Arguments:**
- `LOG_FILE` - Path to the log file to search (required)

**Options:**

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--pattern` | `-p` | text | - | Regex pattern to search for (required) |
| `--case-sensitive` | - | flag | False | Enable case-sensitive search |
| `--count-only` | - | flag | False | Show only the count of matches |
| `--time-window` | - | int | None | Search only recent logs within time window (minutes) |
| `--start-time` | - | str | None | Start time for search (YYYY-MM-DD HH:MM:SS) |
| `--end-time` | - | str | None | End time for search (YYYY-MM-DD HH:MM:SS) |
| `--start-line` | - | int | None | Start searching from line N |
| `--end-line` | - | int | None | Stop searching at line N |

**Examples:**

```bash
# Basic search
python -m log_anomaly_detector search app.log --pattern "ERROR"

# Search with regex
python -m log_anomaly_detector search app.log -p "\bException\b"

# Count only
python -m log_anomaly_detector search app.log -p "ERROR" --count-only

# Search in time window
python -m log_anomaly_detector search app.log -p "ERROR" --time-window 60

# Search in time range
python -m log_anomaly_detector search app.log -p "ERROR" \
  --start-time "2024-01-15 10:00:00" \
  --end-time "2024-01-15 12:00:00"

# Search in line range
python -m log_anomaly_detector search app.log -p "ERROR" \
  --start-line 100 --end-line 500
```

### 5.3 info

Display information about a log file.

**Syntax:**
```bash
python -m log_anomaly_detector info LOG_FILE
```

**Arguments:**
- `LOG_FILE` - Path to the log file (required)

**Examples:**

```bash
python -m log_anomaly_detector info /var/log/app.log
```

This displays:
- File path
- File size
- Total lines
- First and last timestamps (if available)
- Sample lines from the file

### 5.4 patterns

List all default detection patterns.

**Syntax:**
```bash
python -m log_anomaly_detector patterns
```

**Examples:**

```bash
python -m log_anomaly_detector patterns
```

This displays a table with all default patterns, their regex, thresholds, and descriptions.

---

## 6. Usage Examples

### Example 1: Basic Production Monitoring

Monitor a production log file for errors:

```bash
python -m log_anomaly_detector analyze /var/log/production.log --anomalies-only
```

### Example 2: Custom Pattern for Database Errors

Add a custom pattern to detect database connection errors:

```bash
python -m log_anomaly_detector analyze app.log \
  --pattern "DB_ERROR:Connection refused|database unavailable:3"
```

### Example 3: Time-based Analysis

Analyze logs from the last hour:

```bash
python -m log_anomaly_detector analyze /var/log/app.log --time-window 60
```

### Example 4: Specific Time Range Analysis

Analyze logs during a specific incident window:

```bash
python -m log_anomaly_detector analyze /var/log/app.log \
  --start-time "2024-01-15 14:00:00" \
  --end-time "2024-01-15 16:00:00"
```

### Example 5: Line Range Analysis

Analyze a specific section of a large log file:

```bash
python -m log_anomaly_detector analyze /var/log/large.log \
  --start-line 1000 --end-line 2000
```

### Example 6: Strict Threshold Analysis

Set strict thresholds for critical systems:

```bash
python -m log_anomaly_detector analyze app.log \
  --threshold 3 \
  --pattern "CRITICAL:\bCRITICAL\b:1"
```

### Example 7: Export Results for Reporting

Save analysis results to a file:

```bash
python -m log_anomaly_detector analyze app.log \
  --output report_$(date +%Y%m%d_%H%M%S).txt
```

### Example 8: Case-Sensitive Search

Search for exact case match:

```bash
python -m log_anomaly_detector search app.log \
  --pattern "ERROR" \
  --case-sensitive
```

### Example 9: Quick Error Count

Get a quick count of errors without detailed output:

```bash
python -m log_anomaly_detector search app.log \
  --pattern "ERROR" \
  --count-only
```

### Example 10: Comprehensive Analysis

Combine multiple options for comprehensive analysis:

```bash
python -m log_anomaly_detector analyze /var/log/app.log \
  --pattern "DB_ERROR:database|connection refused:5" \
  --pattern "API_TIMEOUT:timeout|timed out:10" \
  --threshold 10 \
  --show-lines 10 \
  --anomalies-only \
  --output analysis_report.txt
```

---

## 7. Advanced Features

### 7.1 Time-based Filtering

The tool supports two types of time-based filtering:

#### Time Window
Analyzes logs from the last N minutes:
```bash
python -m log_anomaly_detector analyze app.log --time-window 60
```

#### Time Range
Analyzes logs within a specific time range:
```bash
python -m log_anomaly_detector analyze app.log \
  --start-time "2024-01-15 10:00:00" \
  --end-time "2024-01-15 12:00:00"
```

**Note:** You cannot use `--time-window` together with `--start-time` or `--end-time`.

### 7.2 Line-based Filtering

For very large files, you can analyze specific line ranges:

```bash
python -m log_anomaly_detector analyze app.log \
  --start-line 1000 \
  --end-line 5000
```

### 7.3 Custom Pattern Format

Custom patterns follow this format:
```
name:regex:threshold
```

**Components:**
- `name`: Human-readable name for the pattern
- `regex`: Regular expression pattern (escape backslashes in shell)
- `threshold`: Maximum allowed occurrences

**Examples:**
```bash
# Simple pattern
--pattern "ERROR:\bERROR\b:10"

# Complex pattern with alternatives
--pattern "DB_ISSUE:database error|connection refused|timeout:5"

# Pattern with character classes
--pattern "FAILED:\b[Ff]ailed\b|\bFAILURE\b:8"
```

### 7.4 Case Sensitivity

By default, pattern matching is case-insensitive. Enable case-sensitive matching:

```bash
python -m log_anomaly_detector analyze app.log --case-sensitive
```

### 7.5 Using as a Python Library

You can use the tool programmatically in your Python scripts:

```python
from log_anomaly_detector.config import Config, PatternConfig
from log_anomaly_detector.anomaly_detector import AnomalyDetector
from log_anomaly_detector.log_parser import LogParser
from log_anomaly_detector.reporter import Reporter
from rich.console import Console

# Create custom configuration
config = Config.default()

# Add custom pattern
config.add_pattern(
    name="CustomError",
    regex=r"\bCustomError\b",
    threshold=5,
    description="Custom application errors"
)

# Create detector
detector = AnomalyDetector(config)

# Analyze log file
summary = detector.get_summary("app.log")

# Access results programmatically
for result in summary['results']:
    if result.is_anomaly:
        print(f"Anomaly detected: {result.pattern_name}")
        print(f"  Count: {result.count}")
        print(f"  Threshold: {result.threshold}")
        print(f"  Deviation: {result.deviation_percentage:.1f}%")
```

---

## 8. Troubleshooting

### Common Issues

#### Issue 1: "File not found" error

**Problem:**
```
Error: File not found: /path/to/logfile.log
```

**Solution:**
- Verify the file path is correct
- Use absolute paths for better reliability
- Check file permissions

#### Issue 2: "Invalid regex pattern" error

**Problem:**
```
Error: Invalid regex pattern
```

**Solution:**
- Validate your regex pattern using a regex tester
- Remember to escape backslashes in shell commands (use `\\b` instead of `\b`)
- Test simple patterns first

**Example:**
```bash
# Incorrect
--pattern "ERROR:\bERROR\b:10"

# Correct (in shell)
--pattern "ERROR:\\bERROR\\b:10"
```

#### Issue 3: "Invalid time format" error

**Problem:**
```
Error: Invalid start_time format
```

**Solution:**
- Use the exact format: `YYYY-MM-DD HH:MM:SS`
- Include quotes around the timestamp
- Ensure the timestamp is valid

**Example:**
```bash
--start-time "2024-01-15 10:00:00"
```

#### Issue 4: No anomalies detected when expected

**Problem:**
Analysis shows no anomalies but you expect issues.

**Solution:**
- Lower the threshold: `--threshold 5`
- Check if patterns are matching: use `search` command first
- Verify case sensitivity settings
- Use `--show-lines` to see what's being matched

#### Issue 5: "Cannot use --time-window together with --start-time"

**Problem:**
```
Error: Cannot use --time-window together with --start-time/--end-time
```

**Solution:**
- Use either `--time-window` OR `--start-time`/`--end-time`, not both
- For recent logs: use `--time-window`
- For specific ranges: use `--start-time` and `--end-time`

### Debug Tips

1. **Start with `info` command** to understand your log file:
   ```bash
   python -m log_anomaly_detector info app.log
   ```

2. **Use `search` to verify patterns** before full analysis:
   ```bash
   python -m log_anomaly_detector search app.log --pattern "ERROR"
   ```

3. **Test with small samples** using line ranges:
   ```bash
   python -m log_anomaly_detector analyze app.log --start-line 1 --end-line 100
   ```

4. **Check default patterns** to understand built-in rules:
   ```bash
   python -m log_anomaly_detector patterns
   ```

---

## 9. Best Practices

### 1. Pattern Design

✅ **Do:**
- Use word boundaries (`\b`) to avoid partial matches
- Combine related patterns with alternation (`|`)
- Set thresholds based on historical data
- Test patterns with the `search` command first

❌ **Don't:**
- Use overly broad patterns that match too much
- Set thresholds too low (false positives) or too high (missed anomalies)
- Ignore case sensitivity requirements

### 2. Threshold Configuration

- **Start with defaults** and adjust based on your environment
- **Monitor trends** over time to find optimal thresholds
- **Consider time of day** - different thresholds for peak vs. off-peak hours
- **Document your thresholds** for team consistency

### 3. Performance

For large log files (>100MB):

- Use line-based filtering: `--start-line` and `--end-line`
- Use time-based filtering: `--time-window` or `--start-time`/`--end-time`
- Limit sample lines: `--show-lines 3`
- Use `--anomalies-only` to reduce output

### 4. Automation

Integrate into your workflow:

```bash
# Cron job for hourly monitoring
0 * * * * python -m log_anomaly_detector analyze /var/log/app.log --anomalies-only --output /tmp/hourly_report.txt

# CI/CD pipeline check
python -m log_anomaly_detector analyze test_output.log --threshold 0 --anomalies-only
```

### 5. Reporting

- Use `--output` to save reports
- Include timestamps in output filenames
- Archive historical reports for trend analysis
- Share reports with team for collaborative debugging

---

## 10. FAQ

### Q1: What file formats are supported?

**A:** The tool works with any plain text log file. It doesn't require a specific format but works best with:
- Standard log formats (Apache, Nginx, application logs)
- Text files with one log entry per line
- Files with timestamps (for time-based filtering)

### Q2: Can I analyze multiple files at once?

**A:** Currently, the tool analyzes one file at a time. For multiple files:
- Use shell scripting to loop through files
- Concatate files: `cat *.log > combined.log`
- Run the tool multiple times with different files

### Q3: How accurate is the anomaly detection?

**A:** Accuracy depends on:
- Quality of your regex patterns
- Appropriateness of thresholds
- Nature of your log data

The tool uses threshold-based detection, which is reliable but requires proper configuration for your specific use case.

### Q4: Can I use this in production?

**A:** Yes! The tool is designed for production use:
- Lightweight and fast
- No external dependencies beyond click and rich
- Read-only access to log files
- Can be integrated into monitoring systems

### Q5: What's the performance impact?

**A:** The tool is efficient:
- Streams large files without loading everything into memory
- Regex matching is optimized
- Typical analysis: 10,000 lines per second (varies by hardware and pattern complexity)

### Q6: Can I customize the output format?

**A:** Currently, output is formatted for terminal display with Rich. For custom formats:
- Use `--output` to save results
- Process the output file with other tools
- Use the tool as a Python library for custom formatting

### Q7: How do I handle rotated log files?

**A:** For rotated logs:
```bash
# Analyze the most recent file
python -m log_anomaly_detector analyze /var/log/app.log

# Analyze rotated files
python -m log_anomaly_detector analyze /var/log/app.log.1
python -m log_anomaly_detector analyze /var/log/app.log.2
```

### Q8: Can I ignore certain patterns?

**A:** The tool doesn't have an ignore feature, but you can:
- Use `search` to find patterns you want to exclude
- Create custom patterns that exclude unwanted matches
- Post-process the output to filter results

### Q9: What's the difference between `search` and `analyze`?

**A:**
- **search**: Finds all occurrences of a single pattern, no threshold checking
- **analyze**: Checks multiple patterns against thresholds, detects anomalies

### Q10: How do I contribute or report issues?

**A:** 
- Report issues via the repository issue tracker
- Submit pull requests for improvements
- Follow the contributing guidelines in the repository

---

## License

Copyright (C) 2026 rebugui

This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License along with this program. If not, see <https://www.gnu.org/licenses/>.

---

## Support

For additional help:
- Check the README.md file
- Review example_usage.py for code examples
- Run `python -m log_anomaly_detector COMMAND --help` for command-specific help
- Create an issue in the repository

---

**Thank you for using Log Anomaly Detector!** 🎉
