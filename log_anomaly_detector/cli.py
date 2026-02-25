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
Command-line interface for log anomaly detector.

This module provides the main CLI entry point using Click library
for parsing command-line arguments and executing analysis.
"""

import click
from pathlib import Path
from typing import Optional
from datetime import datetime
from rich.console import Console
from rich.text import Text
from rich.table import Table
from rich import box as rich_box

from log_anomaly_detector.config import Config, PatternConfig
from log_anomaly_detector.anomaly_detector import AnomalyDetector
from log_anomaly_detector.reporter import Reporter
from log_anomaly_detector.log_parser import LogParser


console = Console()
reporter = Reporter(console)


@click.group()
@click.version_option(version='1.0.0', prog_name='log-anomaly-detector')
def cli():
    """Log Anomaly Detector - Analyze log files for anomalies.
    
    A powerful CLI tool for detecting unusual patterns and threshold
    violations in log files using regular expressions.
    """
    pass


@cli.command()
@click.argument('log_file', type=click.Path(exists=True))
@click.option('--pattern', '-p', multiple=True, help='Custom pattern to check (format: name:regex:threshold)')
@click.option('--threshold', '-t', type=int, default=None, help='Override default threshold for all patterns')
@click.option('--case-sensitive', is_flag=True, help='Enable case-sensitive pattern matching')
@click.option('--show-lines', '-n', type=int, default=5, help='Number of sample lines to show for each anomaly')
@click.option('--anomalies-only', is_flag=True, help='Show only anomalies (not all pattern results)')
@click.option('--output', '-o', type=click.Path(), help='Save results to file')
@click.option('--time-window', type=int, default=None, help='Analyze only recent logs within time window (minutes)')
@click.option('--start-time', type=str, default=None, help='Start time for analysis (YYYY-MM-DD HH:MM:SS)')
@click.option('--end-time', type=str, default=None, help='End time for analysis (YYYY-MM-DD HH:MM:SS)')
@click.option('--start-line', type=int, default=None, help='Start analyzing from line N')
@click.option('--end-line', type=int, default=None, help='Stop analyzing at line N')
def analyze(
    log_file: str,
    pattern: tuple,
    threshold: Optional[int],
    case_sensitive: bool,
    show_lines: int,
    anomalies_only: bool,
    output: Optional[str],
    time_window: Optional[int],
    start_time: Optional[str],
    end_time: Optional[str],
    start_line: Optional[int],
    end_line: Optional[int]
):
    """
    Analyze a log file for anomalies.
    
    LOG_FILE is the path to the log file to analyze.
    
    Time-based filtering options:
    --time-window: Analyze logs from the last N minutes
    --start-time / --end-time: Analyze logs within a specific time range
    
    Line-based filtering options:
    --start-line / --end-line: Analyze logs within a specific line range
    
    Examples:
        log-anomaly-detector analyze /var/log/app.log
        log-anomaly-detector analyze app.log --pattern "ERROR:\\\\bERROR\\\\b:5"
        log-anomaly-detector analyze app.log --threshold 10 --anomalies-only
        log-anomaly-detector analyze app.log --time-window 60
        log-anomaly-detector analyze app.log --start-time "2024-01-15 10:00:00" --end-time "2024-01-15 12:00:00"
        log-anomaly-detector analyze app.log --start-line 100 --end-line 500
    """
    try:
        # Parse time parameters
        parsed_start_time = None
        parsed_end_time = None
        
        if start_time:
            try:
                parsed_start_time = datetime.strptime(start_time, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                reporter.print_error(
                    f"Invalid start_time format: {start_time}. "
                    "Expected format: YYYY-MM-DD HH:MM:SS"
                )
                raise click.Abort()
        
        if end_time:
            try:
                parsed_end_time = datetime.strptime(end_time, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                reporter.print_error(
                    f"Invalid end_time format: {end_time}. "
                    "Expected format: YYYY-MM-DD HH:MM:SS"
                )
                raise click.Abort()
        
        # Validate time parameters
        if time_window and (start_time or end_time):
            reporter.print_error(
                "Cannot use --time-window together with --start-time/--end-time. "
                "Please use either time window OR time range."
            )
            raise click.Abort()
        
        if parsed_start_time and parsed_end_time and parsed_start_time > parsed_end_time:
            reporter.print_error(
                f"Start time ({start_time}) must be before end time ({end_time})"
            )
            raise click.Abort()
        
        # Validate line parameters
        if start_line and end_line and start_line > end_line:
            reporter.print_error(
                f"Start line ({start_line}) must be less than end line ({end_line})"
            )
            raise click.Abort()
        
        # Create configuration
        config = Config.default()
        config.case_sensitive = case_sensitive
        config.show_lines = show_lines
        
        # Set time window in config if specified
        if time_window:
            config.time_window_minutes = time_window
        
        # Override thresholds if specified
        if threshold is not None:
            for p in config.patterns:
                p.threshold = threshold
        
        # Add custom patterns
        for custom_pattern in pattern:
            try:
                parts = custom_pattern.split(':', 2)
                if len(parts) == 3:
                    name, regex, thresh = parts
                    config.add_pattern(name, regex, int(thresh))
                else:
                    reporter.print_error(
                        f"Invalid pattern format: {custom_pattern}. "
                        "Expected format: name:regex:threshold"
                    )
                    return
            except Exception as e:
                reporter.print_error(f"Error adding pattern '{custom_pattern}': {e}")
                return
        
        # Run analysis
        reporter.print_info(f"Analyzing log file: {log_file}")
        
        # Show time/line filtering info
        if time_window:
            reporter.print_info(f"Time window: last {time_window} minutes")
        if start_time or end_time:
            time_range_msg = "Time range: "
            if start_time:
                time_range_msg += f"from {start_time} "
            if end_time:
                time_range_msg += f"to {end_time}"
            reporter.print_info(time_range_msg)
        if start_line or end_line:
            line_range_msg = "Line range: "
            if start_line:
                line_range_msg += f"from line {start_line} "
            else:
                line_range_msg += "from start "
            if end_line:
                line_range_msg += f"to line {end_line}"
            else:
                line_range_msg += "to end"
            reporter.print_info(line_range_msg)
        
        detector = AnomalyDetector(config)
        
        # Check if we're using line-based filtering
        if start_line or end_line:
            # Use line-based filtering
            summary = _analyze_with_line_filter(
                detector, log_file, start_line, end_line, 
                parsed_start_time, parsed_end_time
            )
        else:
            # Use time-based filtering or full file analysis
            summary = detector.get_summary(
                log_file,
                time_window_minutes=time_window,
                start_time=parsed_start_time,
                end_time=parsed_end_time
            )
        
        # Print summary
        reporter.print_summary(summary)
        
        # Print results
        if anomalies_only:
            results = [r for r in summary['results'] if r.is_anomaly]
            if results:
                reporter.print_results_table(results)
                reporter.print_anomaly_details(results)
            else:
                reporter.print_success("No anomalies detected!")
        else:
            reporter.print_results_table(summary['results'])
            
            # Show details for anomalies
            anomalies = [r for r in summary['results'] if r.is_anomaly]
            if anomalies:
                reporter.print_anomaly_details(anomalies)
        
        # Print statistics
        reporter.print_pattern_stats(summary['results'])
        
        # Save to file if requested
        if output:
            _save_results(output, summary)
            reporter.print_success(f"Results saved to {output}")
        
    except FileNotFoundError as e:
        reporter.print_error(f"File not found: {e}")
        raise click.Abort()
    except Exception as e:
        reporter.print_error(f"Analysis failed: {e}")
        raise click.Abort()


@cli.command()
@click.argument('log_file', type=click.Path(exists=True))
@click.option('--pattern', '-p', required=True, help='Regex pattern to search for')
@click.option('--case-sensitive', is_flag=True, help='Enable case-sensitive search')
@click.option('--count-only', is_flag=True, help='Show only the count of matches')
@click.option('--time-window', type=int, default=None, help='Search only recent logs within time window (minutes)')
@click.option('--start-time', type=str, default=None, help='Start time for search (YYYY-MM-DD HH:MM:SS)')
@click.option('--end-time', type=str, default=None, help='End time for search (YYYY-MM-DD HH:MM:SS)')
@click.option('--start-line', type=int, default=None, help='Start searching from line N')
@click.option('--end-line', type=int, default=None, help='Stop searching at line N')
def search(
    log_file: str, 
    pattern: str, 
    case_sensitive: bool, 
    count_only: bool,
    time_window: Optional[int],
    start_time: Optional[str],
    end_time: Optional[str],
    start_line: Optional[int],
    end_line: Optional[int]
):
    """
    Search for a specific pattern in a log file.
    
    LOG_FILE is the path to the log file to search.
    
    Time-based filtering options:
    --time-window: Search logs from the last N minutes
    --start-time / --end-time: Search logs within a specific time range
    
    Line-based filtering options:
    --start-line / --end-line: Search logs within a specific line range
    
    Examples:
        log-anomaly-detector search app.log --pattern "ERROR"
        log-anomaly-detector search app.log -p "\\bException\\b" --count-only
        log-anomaly-detector search app.log -p "ERROR" --time-window 60
        log-anomaly-detector search app.log -p "ERROR" --start-time "2024-01-15 10:00:00"
        log-anomaly-detector search app.log -p "ERROR" --start-line 100 --end-line 500
    """
    try:
        # Parse time parameters
        parsed_start_time = None
        parsed_end_time = None
        
        if start_time:
            try:
                parsed_start_time = datetime.strptime(start_time, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                reporter.print_error(
                    f"Invalid start_time format: {start_time}. "
                    "Expected format: YYYY-MM-DD HH:MM:SS"
                )
                raise click.Abort()
        
        if end_time:
            try:
                parsed_end_time = datetime.strptime(end_time, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                reporter.print_error(
                    f"Invalid end_time format: {end_time}. "
                    "Expected format: YYYY-MM-DD HH:MM:SS"
                )
                raise click.Abort()
        
        # Validate time parameters
        if time_window and (start_time or end_time):
            reporter.print_error(
                "Cannot use --time-window together with --start-time/--end-time. "
                "Please use either time window OR time range."
            )
            raise click.Abort()
        
        parser = LogParser(log_file, case_sensitive=case_sensitive)
        
        # Determine which search method to use
        if start_line or end_line:
            # Use line-based search
            if start_line is None:
                start_line = 1
            if end_line is None:
                end_line = parser.get_line_count()
            
            matches = parser.search_in_range(pattern, start_line, end_line)
            
            # Apply time filtering if specified
            if start_time or end_time:
                filtered_matches = []
                for match in matches:
                    if match.timestamp is None:
                        continue
                    if parsed_start_time and match.timestamp < parsed_start_time:
                        continue
                    if parsed_end_time and match.timestamp > parsed_end_time:
                        continue
                    filtered_matches.append(match)
                matches = filtered_matches
        elif time_window or start_time or end_time:
            # Use time-based search
            matches = parser.find_matches_with_time_filter(
                pattern,
                time_window_minutes=time_window,
                start_time=parsed_start_time,
                end_time=parsed_end_time
            )
        else:
            # Use standard search
            matches = parser.find_matches(pattern)
        
        if count_only:
            console.print(f"\n[bold]Matches found:[/bold] {len(matches)}\n")
        else:
            console.print(f"\n[bold]Found {len(matches)} matching lines:[/bold]\n")
            
            # Show filtering info
            if time_window:
                console.print(f"[dim]Time window: last {time_window} minutes[/dim]")
            if start_time or end_time:
                time_info = "[dim]Time range: "
                if start_time:
                    time_info += f"from {start_time} "
                if end_time:
                    time_info += f"to {end_time}"
                time_info += "[/dim]"
                console.print(time_info)
            if start_line or end_line:
                line_info = "[dim]Line range: "
                if start_line:
                    line_info += f"from line {start_line} "
                else:
                    line_info += "from start "
                if end_line:
                    line_info += f"to line {end_line}"
                else:
                    line_info += "to end"
                line_info += "[/dim]"
                console.print(line_info)
            
            console.print("")
            
            for log_line in matches[:20]:  # Limit to 20 lines
                line_text = Text()
                line_text.append(f"Line {log_line.line_number}: ", style="dim cyan")
                if log_line.timestamp:
                    line_text.append(f"[{log_line.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] ", style="dim green")
                line_text.append(log_line.content[:150])
                if len(log_line.content) > 150:
                    line_text.append("...", style="dim")
                console.print(line_text)
            
            if len(matches) > 20:
                console.print(f"\n[dim]... and {len(matches) - 20} more matches[/dim]")
        
    except Exception as e:
        reporter.print_error(f"Search failed: {e}")
        raise click.Abort()


@cli.command()
@click.argument('log_file', type=click.Path(exists=True))
def info(log_file: str):
    """
    Show information about a log file.
    
    LOG_FILE is the path to the log file.
    
    Examples:
        log-anomaly-detector info /var/log/app.log
    """
    try:
        parser = LogParser(log_file)
        
        # Get file info
        file_path = Path(log_file)
        file_size = file_path.stat().st_size
        total_lines = parser.get_line_count()
        
        # Get sample lines
        samples = parser.get_sample_lines(5)
        
        # Display info
        info_table = Table(title="[bold]File Information[/bold]", box=rich_box.ROUNDED)
        info_table.add_column("Property", style="cyan")
        info_table.add_column("Value", style="bold")
        
        info_table.add_row("Path", str(file_path.absolute()))
        info_table.add_row("Size", f"{file_size:,} bytes ({file_size / 1024:.2f} KB)")
        info_table.add_row("Total Lines", f"{total_lines:,}")
        
        console.print(info_table)
        
        # Display sample
        if samples:
            console.print("\n[bold]Sample Lines:[/bold]\n")
            for log_line in samples:
                console.print(f"[dim]{log_line.line_number:4d}[/dim] | {log_line.content}")
        
    except Exception as e:
        reporter.print_error(f"Failed to read file info: {e}")
        raise click.Abort()


@cli.command()
def patterns():
    """
    List all default patterns used for analysis.
    
    Examples:
        log-anomaly-detector patterns
    """
    config = Config.default()
    
    patterns_table = Table(
        title="[bold]Default Detection Patterns[/bold]",
        box=rich_box.ROUNDED,
        show_header=True,
        header_style="bold magenta"
    )
    patterns_table.add_column("Name", style="cyan", width=15)
    patterns_table.add_column("Regex Pattern", width=40)
    patterns_table.add_column("Threshold", justify="right", width=10)
    patterns_table.add_column("Description", width=30)
    
    for pattern in config.patterns:
        patterns_table.add_row(
            pattern.name,
            pattern.regex,
            str(pattern.threshold),
            pattern.description
        )
    
    console.print(patterns_table)
    console.print("\n[dim]You can add custom patterns using: --pattern \"name:regex:threshold\"[/dim]\n")


def _analyze_with_line_filter(
    detector: AnomalyDetector,
    log_file: str,
    start_line: Optional[int],
    end_line: Optional[int],
    start_time: Optional[datetime],
    end_time: Optional[datetime]
) -> dict:
    """
    Analyze log file with line-based filtering.
    
    Args:
        detector: AnomalyDetector instance
        log_file: Path to log file
        start_line: Starting line number (1-based, None for start)
        end_line: Ending line number (None for end)
        start_time: Optional start time filter
        end_time: Optional end time filter
        
    Returns:
        Summary dictionary
    """
    parser = LogParser(log_file, case_sensitive=detector.config.case_sensitive)
    
    # Get all lines in range
    if start_line is None:
        start_line = 1
    if end_line is None:
        end_line = parser.get_line_count()
    
    # Build results by checking each pattern
    results = []
    for pattern_config in detector.config.patterns:
        matches = parser.search_in_range(
            pattern_config.regex,
            start_line,
            end_line
        )
        
        # Apply time filtering if specified
        if start_time or end_time:
            filtered_matches = []
            for match in matches:
                if match.timestamp is None:
                    continue
                if start_time and match.timestamp < start_time:
                    continue
                if end_time and match.timestamp > end_time:
                    continue
                filtered_matches.append(match)
            matches = filtered_matches
        
        count = len(matches)
        severity = detector._calculate_severity(count, pattern_config.threshold)
        sample_lines = matches[:detector.config.show_lines]
        
        from log_anomaly_detector.anomaly_detector import AnomalyResult
        result = AnomalyResult(
            pattern_name=pattern_config.name,
            count=count,
            threshold=pattern_config.threshold,
            is_anomaly=count > pattern_config.threshold,
            sample_lines=sample_lines,
            severity=severity
        )
        results.append(result)
    
    total_lines = end_line - start_line + 1
    anomalies = [r for r in results if r.is_anomaly]
    
    summary = {
        'file': log_file,
        'total_lines': total_lines,
        'patterns_checked': len(results),
        'anomalies_detected': len(anomalies),
        'results': results,
        'has_critical': any(r.severity == 'critical' for r in results),
        'has_high': any(r.severity == 'high' for r in results),
        'line_range': f"{start_line}-{end_line}",
    }
    
    if start_time:
        summary['start_time'] = start_time.isoformat()
    if end_time:
        summary['end_time'] = end_time.isoformat()
    
    return summary


def _save_results(output_path: str, summary: dict):
    """
    Save analysis results to a file.
    
    Args:
        output_path: Path to output file
        summary: Summary dictionary from analyzer
    """
    with open(output_path, 'w') as f:
        f.write(f"Log Analysis Report\n")
        f.write(f"{'=' * 60}\n\n")
        f.write(f"File: {summary['file']}\n")
        f.write(f"Total Lines: {summary['total_lines']}\n")
        
        # Include time/line filtering info if present
        if 'time_window_minutes' in summary:
            f.write(f"Time Window: {summary['time_window_minutes']} minutes\n")
        if 'start_time' in summary:
            f.write(f"Start Time: {summary['start_time']}\n")
        if 'end_time' in summary:
            f.write(f"End Time: {summary['end_time']}\n")
        if 'line_range' in summary:
            f.write(f"Line Range: {summary['line_range']}\n")
        
        f.write(f"Patterns Checked: {summary['patterns_checked']}\n")
        f.write(f"Anomalies Detected: {summary['anomalies_detected']}\n\n")
        f.write(f"Results:\n")
        f.write(f"{'-' * 60}\n")
        
        for result in summary['results']:
            status = "ANOMALY" if result.is_anomaly else "OK"
            f.write(f"{result.pattern_name}: {result.count}/{result.threshold} [{status}]\n")


def main():
    """Main entry point for the CLI."""
    cli()


if __name__ == '__main__':
    main()
