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
Report generation module for log anomaly detection results.

This module provides rich, color-coded output for analysis results
using the Rich library for beautiful terminal formatting.
"""

from typing import List, Dict
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box
from log_anomaly_detector.anomaly_detector import AnomalyResult


class Reporter:
    """
    Generates formatted reports for anomaly detection results.
    
    This class provides various output formats using Rich library
    for beautiful, color-coded terminal output.
    """
    
    # Color mapping for severity levels
    SEVERITY_COLORS = {
        'low': 'green',
        'medium': 'yellow',
        'high': 'orange1',
        'critical': 'red',
    }
    
    # Status icons
    STATUS_OK = '✓'
    STATUS_WARNING = '⚠'
    STATUS_ERROR = '✗'
    
    def __init__(self, console: Console = None):
        """
        Initialize the Reporter.
        
        Args:
            console: Rich Console instance (creates new one if not provided)
        """
        self.console = console or Console()
    
    def print_summary(self, summary: Dict):
        """
        Print a comprehensive summary of the log analysis.
        
        Args:
            summary: Summary dictionary from AnomalyDetector.get_summary()
        """
        self.console.print()
        
        # File header
        header = Panel(
            f"[bold cyan]Log File:[/bold cyan] {summary['file']}\n"
            f"[bold cyan]Total Lines:[/bold cyan] {summary['total_lines']:,}\n"
            f"[bold cyan]Patterns Checked:[/bold cyan] {summary['patterns_checked']}\n"
            f"[bold cyan]Anomalies Found:[/bold cyan] {summary['anomalies_detected']}",
            title="[bold]Log Analysis Summary[/bold]",
            box=box.DOUBLE,
        )
        self.console.print(header)
        
        # Alert banner if critical anomalies
        if summary['has_critical']:
            alert = Panel(
                "[bold red]⚠ CRITICAL ANOMALIES DETECTED ⚠[/bold red]\n"
                "Immediate attention required!",
                style="bold red",
                box=box.HEAVY,
            )
            self.console.print(alert)
        elif summary['has_high']:
            alert = Panel(
                "[bold yellow]⚠ HIGH SEVERITY ANOMALIES DETECTED ⚠[/bold yellow]",
                style="bold yellow",
                box=box.HEAVY,
            )
            self.console.print(alert)
        
        self.console.print()
    
    def print_results_table(self, results: List[AnomalyResult]):
        """
        Print results in a formatted table.
        
        Args:
            results: List of AnomalyResult objects
        """
        table = Table(
            title="[bold]Pattern Analysis Results[/bold]",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold magenta",
        )
        
        table.add_column("Status", style="bold", width=8)
        table.add_column("Pattern", style="cyan", width=20)
        table.add_column("Count", justify="right", width=10)
        table.add_column("Threshold", justify="right", width=10)
        table.add_column("Deviation", justify="right", width=12)
        table.add_column("Severity", width=10)
        
        for result in results:
            # Status icon
            status = self.STATUS_OK if not result.is_anomaly else self.STATUS_ERROR
            status_style = "green" if not result.is_anomaly else "red"
            
            # Deviation percentage
            if result.is_anomaly:
                deviation_text = f"+{result.deviation_percentage:.1f}%"
                deviation_style = "red"
            else:
                deviation_text = "0.0%"
                deviation_style = "green"
            
            # Severity with color
            severity_color = self.SEVERITY_COLORS.get(result.severity, 'white')
            
            table.add_row(
                f"[{status_style}]{status}[/{status_style}]",
                result.pattern_name,
                str(result.count),
                str(result.threshold),
                f"[{deviation_style}]{deviation_text}[/{deviation_style}]",
                f"[{severity_color}]{result.severity.upper()}[/{severity_color}]",
            )
        
        self.console.print(table)
        self.console.print()
    
    def print_anomaly_details(self, results: List[AnomalyResult]):
        """
        Print detailed information about detected anomalies.
        
        Args:
            results: List of AnomalyResult objects (should be anomalies only)
        """
        if not results:
            self.console.print("[green]No anomalies detected! ✓[/green]")
            return
        
        self.console.print("\n[bold red]━━━ Anomaly Details ━━━[/bold red]\n")
        
        for result in results:
            severity_color = self.SEVERITY_COLORS.get(result.severity, 'white')
            
            # Anomaly header
            header_text = Text()
            header_text.append(f"⚠ {result.pattern_name}", style=f"bold {severity_color}")
            header_text.append(f" - {result.severity.upper()} SEVERITY", style=severity_color)
            
            self.console.print(Panel(
                f"[bold]Pattern:[/bold] {result.pattern_name}\n"
                f"[bold]Occurrences:[/bold] {result.count}\n"
                f"[bold]Threshold:[/bold] {result.threshold}\n"
                f"[bold]Deviation:[/bold] +{result.deviation_percentage:.1f}%\n"
                f"[bold]Severity:[/bold] {result.severity.upper()}",
                title=header_text,
                border_style=severity_color,
                box=box.ROUNDED,
            ))
            
            # Sample lines
            if result.sample_lines:
                self.console.print(f"[bold]Sample matching lines:[/bold]")
                for log_line in result.sample_lines:
                    line_text = Text()
                    line_text.append(f"  Line {log_line.line_number}: ", style="dim")
                    line_text.append(log_line.content[:100])
                    if len(log_line.content) > 100:
                        line_text.append("...", style="dim")
                    self.console.print(line_text)
            
            self.console.print()
    
    def print_pattern_stats(self, results: List[AnomalyResult]):
        """
        Print statistics about pattern matches.
        
        Args:
            results: List of AnomalyResult objects
        """
        total_patterns = len(results)
        anomalies = sum(1 for r in results if r.is_anomaly)
        normal = total_patterns - anomalies
        
        # Calculate severity distribution
        severity_dist = {}
        for result in results:
            severity_dist[result.severity] = severity_dist.get(result.severity, 0) + 1
        
        stats_table = Table(
            title="[bold]Statistics[/bold]",
            box=box.MINIMAL,
            show_header=False,
        )
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Value", style="bold")
        
        stats_table.add_row("Total Patterns", str(total_patterns))
        stats_table.add_row("Normal", f"[green]{normal}[/green]")
        stats_table.add_row("Anomalies", f"[red]{anomalies}[/red]")
        stats_table.add_row("Critical", f"[red]{severity_dist.get('critical', 0)}[/red]")
        stats_table.add_row("High", f"[orange1]{severity_dist.get('high', 0)}[/orange1]")
        stats_table.add_row("Medium", f"[yellow]{severity_dist.get('medium', 0)}[/yellow]")
        stats_table.add_row("Low", f"[green]{severity_dist.get('low', 0)}[/green]")
        
        self.console.print(stats_table)
    
    def print_error(self, message: str):
        """
        Print an error message.
        
        Args:
            message: Error message to display
        """
        self.console.print(f"\n[bold red]Error:[/bold red] {message}\n")
    
    def print_warning(self, message: str):
        """
        Print a warning message.
        
        Args:
            message: Warning message to display
        """
        self.console.print(f"\n[bold yellow]Warning:[/bold yellow] {message}\n")
    
    def print_info(self, message: str):
        """
        Print an info message.
        
        Args:
            message: Info message to display
        """
        self.console.print(f"\n[bold cyan]Info:[/bold cyan] {message}\n")
    
    def print_success(self, message: str):
        """
        Print a success message.
        
        Args:
            message: Success message to display
        """
        self.console.print(f"\n[bold green]✓ Success:[/bold green] {message}\n")
