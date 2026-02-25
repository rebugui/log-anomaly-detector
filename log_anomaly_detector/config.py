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
Configuration management for log anomaly detector.

This module handles default configurations and pattern definitions
for log analysis.
"""

from dataclasses import dataclass, field
from typing import Dict, List
import re


@dataclass
class PatternConfig:
    """
    Configuration for a single log pattern to detect.
    
    Attributes:
        name: Human-readable name for the pattern
        regex: Regular expression pattern to match in logs
        threshold: Maximum allowed occurrences before flagging as anomaly
        description: Brief description of what this pattern detects
    """
    name: str
    regex: str
    threshold: int
    description: str = ""
    
    def __post_init__(self):
        """Validate regex pattern after initialization."""
        try:
            re.compile(self.regex)
        except re.error as e:
            raise ValueError(f"Invalid regex pattern '{self.regex}': {e}")


@dataclass
class Config:
    """
    Main configuration for the log anomaly detector.
    
    Attributes:
        patterns: List of pattern configurations to check
        time_window_minutes: Time window for frequency analysis (0 for entire file)
        case_sensitive: Whether pattern matching should be case-sensitive
        show_lines: Number of matching lines to display in output
    """
    patterns: List[PatternConfig] = field(default_factory=list)
    time_window_minutes: int = 0
    case_sensitive: bool = False
    show_lines: int = 5
    
    @classmethod
    def default(cls) -> 'Config':
        """
        Create a configuration with sensible default patterns.
        
        Returns:
            Config object with default patterns for common log anomalies
        """
        default_patterns = [
            PatternConfig(
                name="ERROR",
                regex=r"\bERROR\b",
                threshold=10,
                description="General error messages"
            ),
            PatternConfig(
                name="CRITICAL",
                regex=r"\bCRITICAL\b",
                threshold=5,
                description="Critical system errors"
            ),
            PatternConfig(
                name="WARNING",
                regex=r"\bWARNING\b|\bWARN\b",
                threshold=20,
                description="Warning messages"
            ),
            PatternConfig(
                name="Exception",
                regex=r"\bException\b|\bTraceback\b",
                threshold=3,
                description="Exception occurrences"
            ),
            PatternConfig(
                name="Failed",
                regex=r"\b[Ff]ailed\b|\bFAILURE\b",
                threshold=10,
                description="Failed operations"
            ),
            PatternConfig(
                name="Timeout",
                regex=r"\b[Tt]imeout\b|\bTIMEOUT\b",
                threshold=5,
                description="Timeout errors"
            ),
        ]
        return cls(patterns=default_patterns)
    
    def add_pattern(self, name: str, regex: str, threshold: int, description: str = ""):
        """
        Add a new pattern configuration.
        
        Args:
            name: Pattern name
            regex: Regular expression pattern
            threshold: Maximum allowed occurrences
            description: Pattern description
        """
        pattern = PatternConfig(name, regex, threshold, description)
        self.patterns.append(pattern)
    
    def get_pattern_by_name(self, name: str) -> PatternConfig:
        """
        Retrieve a pattern configuration by name.
        
        Args:
            name: Name of the pattern to retrieve
            
        Returns:
            PatternConfig object
            
        Raises:
            KeyError: If pattern not found
        """
        for pattern in self.patterns:
            if pattern.name == name:
                return pattern
        raise KeyError(f"Pattern '{name}' not found in configuration")
