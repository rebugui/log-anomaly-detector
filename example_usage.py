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
Example script demonstrating how to use log-anomaly-detector as a library.

This shows how to programmatically analyze log files and work with the results.
"""

from log_anomaly_detector.config import Config, PatternConfig
from log_anomaly_detector.anomaly_detector import AnomalyDetector
from log_anomaly_detector.log_parser import LogParser
from log_anomaly_detector.reporter import Reporter


def example_basic_analysis():
    """Basic example: Analyze a log file with default patterns."""
    print("=" * 60)
    print("Example 1: Basic Analysis with Default Patterns")
    print("=" * 60)
    
    # Create detector with default configuration
    config = Config.default()
    detector = AnomalyDetector(config)
    
    # Analyze log file
    log_file = "sample.log"
    results = detector.analyze_file(log_file)
    
    # Display results
    for result in results:
        status = "ANOMALY!" if result.is_anomaly else "OK"
        print(f"{result.pattern_name}: {result.count}/{result.threshold} [{status}]")
    
    print()


def example_custom_patterns():
    """Example: Add custom patterns to the configuration."""
    print("=" * 60)
    print("Example 2: Analysis with Custom Patterns")
    print("=" * 60)
    
    # Create configuration
    config = Config.default()
    
    # Add custom patterns
    config.add_pattern(
        name="NullPointerException",
        regex=r"\bNullPointerException\b",
        threshold=0,
        description="Java null pointer exceptions"
    )
    
    config.add_pattern(
        name="Database",
        regex=r"\b[Dd]atabase\b|\bDB\b",
        threshold=5,
        description="Database-related messages"
    )
    
    # Analyze
    detector = AnomalyDetector(config)
    results = detector.analyze_file("sample.log")
    
    # Show only anomalies
    anomalies = [r for r in results if r.is_anomaly]
    
    if anomalies:
        print(f"\nDetected {len(anomalies)} anomalies:\n")
        for anomaly in anomalies:
            print(f"  ⚠ {anomaly.pattern_name}: {anomaly.count}/{anomaly.threshold} "
                  f"(+{anomaly.deviation_percentage:.1f}%)")
    else:
        print("\n✓ No anomalies detected!")
    
    print()


def example_search_patterns():
    """Example: Search for specific patterns in logs."""
    print("=" * 60)
    print("Example 3: Searching for Specific Patterns")
    print("=" * 60)
    
    # Create parser
    parser = LogParser("sample.log", case_sensitive=False)
    
    # Search for different patterns
    patterns = [
        ("ERROR", r"\bERROR\b"),
        ("CRITICAL", r"\bCRITICAL\b"),
        ("Exceptions", r"\bException\b|\bTraceback\b"),
    ]
    
    print(f"\nSearching for patterns in sample.log:\n")
    
    for name, pattern in patterns:
        matches = parser.find_matches(pattern)
        print(f"{name}: {len(matches)} matches")
        
        # Show first 3 matches
        for i, match in enumerate(matches[:3]):
            print(f"  Line {match.line_number}: {match.content[:60]}...")
        
        if len(matches) > 3:
            print(f"  ... and {len(matches) - 3} more")
        print()
    
    print()


def example_detailed_report():
    """Example: Generate detailed report with sample lines."""
    print("=" * 60)
    print("Example 4: Detailed Report with Sample Lines")
    print("=" * 60)
    
    # Create detector
    config = Config.default()
    config.show_lines = 3  # Show only 3 sample lines
    
    detector = AnomalyDetector(config)
    reporter = Reporter()
    
    # Get summary
    summary = detector.get_summary("sample.log")
    
    # Print summary using reporter
    reporter.print_summary(summary)
    
    # Get anomalies only
    anomalies = detector.get_anomalies_only("sample.log")
    
    if anomalies:
        print("Anomaly Details:")
        for anomaly in anomalies:
            print(f"\n  Pattern: {anomaly.pattern_name}")
            print(f"  Count: {anomaly.count} (threshold: {anomaly.threshold})")
            print(f"  Severity: {anomaly.severity.upper()}")
            print(f"  Deviation: +{anomaly.deviation_percentage:.1f}%")
            
            if anomaly.sample_lines:
                print(f"  Sample lines:")
                for line in anomaly.sample_lines:
                    print(f"    - Line {line.line_number}: {line.content[:60]}...")
    
    print()


def example_filter_by_severity():
    """Example: Filter results by severity level."""
    print("=" * 60)
    print("Example 5: Filter by Severity")
    print("=" * 60)
    
    # Analyze
    config = Config.default()
    detector = AnomalyDetector(config)
    results = detector.analyze_file("sample.log")
    
    # Filter by severity
    critical = [r for r in results if r.severity == "critical"]
    high = [r for r in results if r.severity == "high"]
    medium = [r for r in results if r.severity == "medium"]
    
    print(f"\nCritical severity: {len(critical)}")
    for r in critical:
        print(f"  - {r.pattern_name}: {r.count}/{r.threshold}")
    
    print(f"\nHigh severity: {len(high)}")
    for r in high:
        print(f"  - {r.pattern_name}: {r.count}/{r.threshold}")
    
    print(f"\nMedium severity: {len(medium)}")
    for r in medium:
        print(f"  - {r.pattern_name}: {r.count}/{r.threshold}")
    
    print()


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("Log Anomaly Detector - Usage Examples")
    print("=" * 60 + "\n")
    
    example_basic_analysis()
    example_custom_patterns()
    example_search_patterns()
    example_filter_by_severity()
    
    # Uncomment to see detailed report:
    # example_detailed_report()
    
    print("=" * 60)
    print("Examples completed!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
