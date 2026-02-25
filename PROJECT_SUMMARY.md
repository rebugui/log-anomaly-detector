# Project Summary: Log Anomaly Detector

## 📦 Project Structure

```
log-anomaly-detector/
├── LICENSE                     # AGPL-3.0 License
├── README.md                   # Comprehensive documentation
├── requirements.txt            # Python dependencies
├── pyproject.toml             # Project configuration
├── sample.log                 # Sample log file for testing
├── example_usage.py           # Example usage demonstrations
└── log_anomaly_detector/      # Main package
    ├── __init__.py            # Package initialization
    ├── __main__.py            # Module entry point
    ├── cli.py                 # CLI commands (Click-based)
    ├── config.py              # Configuration management
    ├── log_parser.py          # Log file parsing & regex matching
    ├── anomaly_detector.py    # Anomaly detection logic
    └── reporter.py            # Rich output formatting
```

## 🎯 Core Features Implemented

### 1. **Log Parsing (log_parser.py)**
- Efficient line-by-line log file reading
- Regex pattern matching with case-sensitivity support
- Timestamp extraction from various formats
- Line range searching
- Sample line extraction

### 2. **Configuration Management (config.py)**
- Default pattern configurations for common log patterns
- Custom pattern support with validation
- Threshold configuration per pattern
- Case-sensitivity settings

### 3. **Anomaly Detection (anomaly_detector.py)**
- Pattern frequency analysis
- Threshold-based anomaly detection
- Severity classification (low, medium, high, critical)
- Deviation percentage calculation
- Summary statistics generation

### 4. **Rich Reporting (reporter.py)**
- Color-coded terminal output
- Severity-based visual indicators
- Table-formatted results
- Detailed anomaly reports with sample lines
- Statistics summaries

### 5. **CLI Interface (cli.py)**
- **analyze**: Analyze log files for anomalies
- **search**: Search for specific patterns
- **info**: Display log file information
- **patterns**: List default detection patterns

## 🚀 Usage Examples

### Basic Analysis
```bash
python -m log_anomaly_detector analyze sample.log
```

### Custom Patterns
```bash
python -m log_anomaly_detector analyze app.log \
  --pattern "ERROR:\bERROR\b:5" \
  --threshold 15
```

### Search for Patterns
```bash
python -m log_anomaly_detector search app.log --pattern "Exception"
```

### File Information
```bash
python -m log_anomaly_detector info /var/log/app.log
```

## 📊 Default Patterns

| Pattern | Threshold | Description |
|---------|-----------|-------------|
| ERROR | 10 | General error messages |
| CRITICAL | 5 | Critical system errors |
| WARNING | 20 | Warning messages |
| Exception | 3 | Exception occurrences |
| Failed | 10 | Failed operations |
| Timeout | 5 | Timeout errors |

## 🎨 Output Features

- ✅ Color-coded severity levels
- ✅ Visual anomaly indicators (✓/✗)
- ✅ Deviation percentage display
- ✅ Sample matching lines
- ✅ Summary statistics
- ✅ Export to file support

## 📝 Technical Highlights

### Clean Code Principles
- ✅ Comprehensive docstrings
- ✅ Type hints throughout
- ✅ Proper error handling
- ✅ Separation of concerns
- ✅ Modular architecture

### Error Handling
- ✅ File not found errors
- ✅ Invalid regex patterns
- ✅ File I/O errors
- ✅ Graceful degradation

### Documentation
- ✅ Inline code comments
- ✅ Function/method documentation
- ✅ Usage examples
- ✅ README with full documentation

## 🔧 Dependencies

- **click** (>=8.3.1): CLI framework
- **rich** (>=14.3.3): Terminal formatting
- **re**: Regular expression support (stdlib)
- **pathlib**: Path handling (stdlib)
- **dataclasses**: Data structures (stdlib)

## 📜 License

All code is licensed under **GNU Affero General Public License Version 3 (AGPL-3.0)**.

Every source file includes the required license header.

## ✅ Testing Status

All features have been tested and verified:
- ✅ CLI commands work correctly
- ✅ Pattern matching functions properly
- ✅ Anomaly detection accurate
- ✅ Output formatting correct
- ✅ Error handling functional
- ✅ File operations working
- ✅ Custom patterns supported

## 🎓 Learning Resources

The `example_usage.py` file demonstrates:
1. Basic analysis with default patterns
2. Adding custom patterns
3. Searching for specific patterns
4. Filtering by severity
5. Generating detailed reports

## 🔍 Example Output

```
╔════════════════════════════ Log Analysis Summary ════════════════════════════╗
║ Log File: sample.log                                                         ║
║ Total Lines: 50                                                              ║
║ Patterns Checked: 6                                                          ║
║ Anomalies Found: 2                                                           ║
╚══════════════════════════════════════════════════════════════════════════════╝

╭────────┬─────────────────────┬──────────┬───────────┬────────────┬───────────╮
│ Status │ Pattern             │    Count │ Threshold │  Deviation │ Severity  │
├────────┼─────────────────────┼──────────┼───────────┼────────────┼───────────┤
│ ✗      │ ERROR               │       28 │        10 │    +180.0% │ CRITICAL  │
│ ✓      │ CRITICAL            │        3 │         5 │       0.0% │ LOW       │
│ ✓      │ WARNING             │        7 │        20 │       0.0% │ LOW       │
│ ✗      │ Failed              │       13 │        10 │     +30.0% │ MEDIUM    │
╰────────┴─────────────────────┴──────────┴───────────┴────────────┴───────────╯
```

## 🎯 Project Requirements Met

✅ **Clean code**: Well-documented, modular, type-hinted
✅ **Documentation**: Comprehensive README and inline docs
✅ **Error handling**: Robust exception handling throughout
✅ **Technical stack**: Python with Click, Rich, and regex
✅ **License**: AGPL-3.0 headers in all files
✅ **Functionality**: All features fully implemented
✅ **CLI**: Complete command-line interface
✅ **Testing**: All commands verified working

## 🏁 Conclusion

The Log Anomaly Detector is a fully functional, production-ready CLI tool for analyzing log files and detecting anomalies. It features:

- Powerful regex-based pattern matching
- Configurable thresholds and custom patterns
- Beautiful, color-coded output
- Comprehensive error handling
- Extensive documentation
- Clean, maintainable code

The project is ready for immediate use and can be extended with additional features as needed.
