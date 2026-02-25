#!/usr/bin/env python3
"""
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
"""

"""
Comprehensive test suite for log-anomaly-detector
"""

import sys
from pathlib import Path
from log_anomaly_detector.config import Config, PatternConfig
from log_anomaly_detector.anomaly_detector import AnomalyDetector
from log_anomaly_detector.log_parser import LogParser
from log_anomaly_detector.reporter import Reporter
from rich.console import Console


def test_log_parser():
    """Test LogParser functionality"""
    print("\n=== Testing LogParser ===")
    
    parser = LogParser("sample.log")
    
    # Test line count
    line_count = parser.get_line_count()
    print(f"✓ Line count: {line_count}")
    assert line_count == 50, f"Expected 50 lines, got {line_count}"
    
    # Test pattern matching
    matches = parser.find_matches(r"\bERROR\b")
    print(f"✓ ERROR matches: {len(matches)}")
    assert len(matches) > 0, "Should find ERROR matches"
    
    # Test case sensitivity
    parser_case_sensitive = LogParser("sample.log", case_sensitive=True)
    matches_cs = parser_case_sensitive.find_matches(r"ERROR")
    print(f"✓ Case-sensitive matches: {len(matches_cs)}")
    
    # Test sample lines
    samples = parser.get_sample_lines(5)
    print(f"✓ Sample lines: {len(samples)}")
    assert len(samples) == 5, "Should get 5 sample lines"
    
    # Test count matches
    count = parser.count_matches(r"\bWARNING\b")
    print(f"✓ WARNING count: {count}")
    
    # Test search in range
    range_matches = parser.search_in_range(r"\bERROR\b", 1, 10)
    print(f"✓ Range search matches: {len(range_matches)}")
    
    print("✓ LogParser tests passed!\n")


def test_config():
    """Test Config functionality"""
    print("=== Testing Config ===")
    
    # Test default config
    config = Config.default()
    print(f"✓ Default patterns: {len(config.patterns)}")
    assert len(config.patterns) > 0, "Should have default patterns"
    
    # Test add pattern
    config.add_pattern("TEST", r"\bTEST\b", 10, "Test pattern")
    print(f"✓ Added pattern, total: {len(config.patterns)}")
    
    # Test get pattern by name
    pattern = config.get_pattern_by_name("ERROR")
    print(f"✓ Retrieved pattern: {pattern.name}")
    assert pattern.name == "ERROR", "Should retrieve ERROR pattern"
    
    # Test invalid pattern validation
    try:
        invalid_pattern = PatternConfig("Invalid", "[", 10)
        print("✗ Should have raised ValueError for invalid regex")
        sys.exit(1)
    except ValueError:
        print("✓ Invalid regex validation works")
    
    print("✓ Config tests passed!\n")


def test_anomaly_detector():
    """Test AnomalyDetector functionality"""
    print("=== Testing AnomalyDetector ===")
    
    config = Config.default()
    detector = AnomalyDetector(config)
    
    # Test analyze file
    results = detector.analyze_file("sample.log")
    print(f"✓ Analysis results: {len(results)}")
    assert len(results) > 0, "Should have analysis results"
    
    # Test anomalies detection
    anomalies = [r for r in results if r.is_anomaly]
    print(f"✓ Anomalies found: {len(anomalies)}")
    
    # Test analyze specific pattern
    error_result = detector.analyze_pattern("sample.log", "ERROR")
    print(f"✓ ERROR pattern: {error_result.count}/{error_result.threshold}")
    
    # Test get anomalies only
    anomalies_only = detector.get_anomalies_only("sample.log")
    print(f"✓ Anomalies only: {len(anomalies_only)}")
    
    # Test get summary
    summary = detector.get_summary("sample.log")
    print(f"✓ Summary: {summary['total_lines']} lines, {summary['anomalies_detected']} anomalies")
    assert summary['total_lines'] == 50, "Should have 50 lines"
    
    # Test compare patterns
    comparison = detector.compare_patterns("sample.log")
    print(f"✓ Pattern comparison: {len(comparison)} patterns")
    
    # Test severity calculation
    for result in results:
        if result.is_anomaly:
            print(f"  - {result.pattern_name}: {result.severity} severity, deviation: {result.deviation_percentage:.1f}%")
    
    print("✓ AnomalyDetector tests passed!\n")


def test_reporter():
    """Test Reporter functionality"""
    print("=== Testing Reporter ===")
    
    console = Console()
    reporter = Reporter(console)
    
    config = Config.default()
    detector = AnomalyDetector(config)
    summary = detector.get_summary("sample.log")
    
    # Test print methods (visual verification)
    print("Testing reporter output:")
    reporter.print_info("Test info message")
    reporter.print_warning("Test warning message")
    reporter.print_error("Test error message")
    reporter.print_success("Test success message")
    
    print("✓ Reporter tests passed!\n")


def test_edge_cases():
    """Test edge cases and error handling"""
    print("=== Testing Edge Cases ===")
    
    # Test non-existent file
    try:
        parser = LogParser("nonexistent.log")
        print("✗ Should have raised FileNotFoundError")
        sys.exit(1)
    except FileNotFoundError:
        print("✓ Non-existent file handling works")
    
    # Test empty pattern
    config = Config.default()
    detector = AnomalyDetector(config)
    
    # Test pattern not found
    try:
        pattern = config.get_pattern_by_name("NONEXISTENT")
        print("✗ Should have raised KeyError")
        sys.exit(1)
    except KeyError:
        print("✓ Pattern not found handling works")
    
    # Test zero threshold
    config_test = Config.default()
    config_test.add_pattern("ZEROTEST", r"\bZEROTEST\b", 0)
    detector_test = AnomalyDetector(config_test)
    result = detector_test.analyze_pattern("sample.log", "ZEROTEST")
    print(f"✓ Zero threshold test: {result.count}/{result.threshold}")
    
    print("✓ Edge case tests passed!\n")


def test_integration():
    """Test complete integration workflow"""
    print("=== Testing Integration ===")
    
    # Create custom config
    config = Config(
        patterns=[],
        case_sensitive=False,
        show_lines=3
    )
    
    # Add custom patterns
    config.add_pattern("ERROR", r"\bERROR\b", 10, "Error messages")
    config.add_pattern("WARNING", r"\bWARNING\b", 20, "Warning messages")
    config.add_pattern("CRITICAL", r"\bCRITICAL\b", 5, "Critical errors")
    
    # Create detector
    detector = AnomalyDetector(config)
    
    # Analyze
    results = detector.analyze_file("sample.log")
    
    # Filter anomalies
    anomalies = [r for r in results if r.is_anomaly]
    
    # Get summary
    summary = detector.get_summary("sample.log")
    
    print(f"✓ Integration test:")
    print(f"  - Total patterns: {len(results)}")
    print(f"  - Anomalies: {len(anomalies)}")
    print(f"  - Total lines: {summary['total_lines']}")
    print(f"  - Has critical: {summary['has_critical']}")
    print(f"  - Has high: {summary['has_high']}")
    
    # Display results using reporter
    console = Console()
    reporter = Reporter(console)
    reporter.print_summary(summary)
    reporter.print_results_table(results)
    
    if anomalies:
        reporter.print_anomaly_details(anomalies)
    
    print("✓ Integration tests passed!\n")


def main():
    """Run all tests"""
    print("=" * 60)
    print("Log Anomaly Detector - Comprehensive Test Suite")
    print("=" * 60)
    
    try:
        test_log_parser()
        test_config()
        test_anomaly_detector()
        test_reporter()
        test_edge_cases()
        test_integration()
        
        print("=" * 60)
        print("✓ ALL TESTS PASSED!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
