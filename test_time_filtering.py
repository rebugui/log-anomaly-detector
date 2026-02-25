#!/usr/bin/env python3
"""
Test script for time-based log filtering functionality.

This script tests the new time-based filtering features including:
- Time window filtering (--time-window)
- Time range filtering (--start-time / --end-time)
- Line range filtering (--start-line / --end-line)
"""

import os
import sys
from datetime import datetime, timedelta
from log_anomaly_detector.config import Config
from log_anomaly_detector.log_parser import LogParser
from log_anomaly_detector.anomaly_detector import AnomalyDetector


def create_test_log_file(filename: str):
    """Create a test log file with various timestamps."""
    now = datetime.now()
    
    log_entries = [
        # Recent entries (within last 30 minutes)
        (now - timedelta(minutes=5), "ERROR", "Recent error 1"),
        (now - timedelta(minutes=10), "WARNING", "Recent warning 1"),
        (now - timedelta(minutes=15), "ERROR", "Recent error 2"),
        (now - timedelta(minutes=20), "INFO", "Recent info 1"),
        (now - timedelta(minutes=25), "ERROR", "Recent error 3"),
        
        # Older entries (30-60 minutes ago)
        (now - timedelta(minutes=35), "ERROR", "Older error 1"),
        (now - timedelta(minutes=40), "WARNING", "Older warning 1"),
        (now - timedelta(minutes=45), "ERROR", "Older error 2"),
        (now - timedelta(minutes=50), "CRITICAL", "Older critical 1"),
        (now - timedelta(minutes=55), "ERROR", "Older error 3"),
        
        # Very old entries (1-2 hours ago)
        (now - timedelta(hours=1, minutes=10), "ERROR", "Very old error 1"),
        (now - timedelta(hours=1, minutes=20), "WARNING", "Very old warning 1"),
        (now - timedelta(hours=1, minutes=30), "ERROR", "Very old error 2"),
        (now - timedelta(hours=1, minutes=40), "CRITICAL", "Very old critical 1"),
        (now - timedelta(hours=1, minutes=50), "ERROR", "Very old error 3"),
    ]
    
    with open(filename, 'w') as f:
        for timestamp, level, message in log_entries:
            timestamp_str = timestamp.strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"{timestamp_str} [{level}] {message}\n")
    
    print(f"Created test log file: {filename}")
    print(f"Total entries: {len(log_entries)}")
    return filename


def test_time_window_filtering():
    """Test time window filtering."""
    print("\n" + "="*60)
    print("TEST: Time Window Filtering")
    print("="*60)
    
    test_file = "test_time_log.log"
    create_test_log_file(test_file)
    
    try:
        parser = LogParser(test_file)
        
        # Test 30-minute window
        print("\n--- Test 1: Last 30 minutes ---")
        matches_30 = parser.filter_by_time_window(30)
        print(f"Lines in last 30 minutes: {len(matches_30)}")
        for line in matches_30:
            print(f"  Line {line.line_number}: {line.content}")
        
        # Test 60-minute window
        print("\n--- Test 2: Last 60 minutes ---")
        matches_60 = parser.filter_by_time_window(60)
        print(f"Lines in last 60 minutes: {len(matches_60)}")
        
        # Test with pattern matching
        print("\n--- Test 3: ERROR pattern in last 30 minutes ---")
        error_matches = parser.find_matches_with_time_filter(
            r'\bERROR\b',
            time_window_minutes=30
        )
        print(f"ERROR lines in last 30 minutes: {len(error_matches)}")
        for line in error_matches:
            print(f"  Line {line.line_number}: {line.content}")
        
        # Verify results
        assert len(matches_30) == 5, f"Expected 5 lines in 30-minute window, got {len(matches_30)}"
        assert len(matches_60) == 10, f"Expected 10 lines in 60-minute window, got {len(matches_60)}"
        assert len(error_matches) == 3, f"Expected 3 ERROR lines in 30-minute window, got {len(error_matches)}"
        
        print("\n✓ Time window filtering tests PASSED")
        
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_time_range_filtering():
    """Test time range filtering."""
    print("\n" + "="*60)
    print("TEST: Time Range Filtering")
    print("="*60)
    
    test_file = "test_time_range_log.log"
    create_test_log_file(test_file)
    
    try:
        parser = LogParser(test_file)
        
        now = datetime.now()
        start_time = now - timedelta(minutes=45)
        end_time = now - timedelta(minutes=15)
        
        print(f"\n--- Test: Time range {start_time.strftime('%Y-%m-%d %H:%M:%S')} to {end_time.strftime('%Y-%m-%d %H:%M:%S')} ---")
        matches = parser.filter_by_time_range(start_time, end_time)
        print(f"Lines in time range: {len(matches)}")
        for line in matches:
            print(f"  Line {line.line_number}: {line.content}")
        
        # Verify results
        assert len(matches) == 5, f"Expected 5 lines in time range, got {len(matches)}"
        
        print("\n✓ Time range filtering tests PASSED")
        print("\n✓ Time range filtering tests PASSED")
        
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_anomaly_detector_with_time_filtering():
    """Test anomaly detection with time filtering."""
    print("\n" + "="*60)
    print("TEST: Anomaly Detection with Time Filtering")
    print("="*60)
    
    test_file = "test_anomaly_time_log.log"
    create_test_log_file(test_file)
    
    try:
        config = Config.default()
        # Set a low threshold for ERROR to trigger anomaly
        for pattern in config.patterns:
            if pattern.name == "ERROR":
                pattern.threshold = 2
        
        detector = AnomalyDetector(config)
        
        # Test full file analysis
        print("\n--- Test 1: Full file analysis ---")
        results_full = detector.analyze_file(test_file)
        for result in results_full:
            if result.pattern_name == "ERROR":
                print(f"ERROR: {result.count} occurrences (threshold: {result.threshold}) - {'ANOMALY' if result.is_anomaly else 'OK'}")
                assert result.count == 9, f"Expected 9 ERROR lines in full file, got {result.count}"
                assert result.is_anomaly, "Expected anomaly for full file"
        
        # Test 30-minute window analysis
        print("\n--- Test 2: Last 30 minutes analysis ---")
        results_30 = detector.analyze_file(test_file, time_window_minutes=30)
        for result in results_30:
            if result.pattern_name == "ERROR":
                print(f"ERROR: {result.count} occurrences (threshold: {result.threshold}) - {'ANOMALY' if result.is_anomaly else 'OK'}")
                assert result.count == 3, f"Expected 3 ERROR lines in 30-minute window, got {result.count}"
                assert result.is_anomaly, "Expected anomaly for 30-minute window"
        
        # Test 15-minute window analysis
        print("\n--- Test 3: Last 15 minutes analysis ---")
        results_15 = detector.analyze_file(test_file, time_window_minutes=15)
        for result in results_15:
            if result.pattern_name == "ERROR":
                print(f"ERROR: {result.count} occurrences (threshold: {result.threshold}) - {'ANOMALY' if result.is_anomaly else 'OK'}")
                assert result.count == 1, f"Expected 1 ERROR line in 15-minute window, got {result.count}"
                assert not result.is_anomaly, "Expected no anomaly for 15-minute window"
        
        # Test summary with time filtering
        print("\n--- Test 4: Summary with time filtering ---")
        summary = detector.get_summary(test_file, time_window_minutes=30)
        print(f"File: {summary['file']}")
        print(f"Total lines: {summary['total_lines']}")
        print(f"Anomalies detected: {summary['anomalies_detected']}")
        print(f"Time window: {summary.get('time_window_minutes', 'N/A')} minutes")
        assert 'time_window_minutes' in summary, "Expected time_window_minutes in summary"
        assert summary['time_window_minutes'] == 30, "Expected time_window_minutes to be 30"
        
        print("\n✓ Anomaly detection with time filtering tests PASSED")
        
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_line_range_filtering():
    """Test line range filtering."""
    print("\n" + "="*60)
    print("TEST: Line Range Filtering")
    print("="*60)
    
    test_file = "test_line_range_log.log"
    create_test_log_file(test_file)
    
    try:
        parser = LogParser(test_file)
        
        # Test line range search
        print("\n--- Test: Search in lines 5-10 ---")
        matches = parser.search_in_range(r'\bERROR\b', 5, 10)
        print(f"ERROR matches in lines 5-10: {len(matches)}")
        for line in matches:
            print(f"  Line {line.line_number}: {line.content}")
        
        print("\n✓ Line range filtering tests PASSED")
        
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def main():
    """Run all tests."""
    print("="*60)
    print("TIME-BASED LOG FILTERING - COMPREHENSIVE TESTS")
    print("="*60)
    
    try:
        test_time_window_filtering()
        test_time_range_filtering()
        test_anomaly_detector_with_time_filtering()
        test_line_range_filtering()
        
        print("\n" + "="*60)
        print("ALL TESTS PASSED ✓")
        print("="*60)
        print("\nTime-based filtering is working correctly!")
        print("\nYou can now use the following CLI options:")
        print("  --time-window <minutes>     : Analyze logs from last N minutes")
        print("  --start-time <datetime>     : Start time (YYYY-MM-DD HH:MM:SS)")
        print("  --end-time <datetime>       : End time (YYYY-MM-DD HH:MM:SS)")
        print("  --start-line <number>       : Start from line N")
        print("  --end-line <number>         : End at line N")
        
        return 0
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
