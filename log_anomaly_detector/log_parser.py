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
Log file parsing module.

This module handles reading log files and extracting matching patterns
using regular expressions.
"""

import re
from typing import List, Tuple, Iterator, Optional
from pathlib import Path
from datetime import datetime


class LogLine:
    """
    Represents a single log line with metadata.
    
    Attributes:
        line_number: Line number in the file
        content: The actual log line content
        timestamp: Extracted timestamp (if available)
    """
    
    def __init__(self, line_number: int, content: str, timestamp: Optional[datetime] = None):
        """
        Initialize a LogLine object.
        
        Args:
            line_number: Line number in the source file
            content: The log line text
            timestamp: Optional parsed timestamp
        """
        self.line_number = line_number
        self.content = content
        self.timestamp = timestamp
    
    def __repr__(self) -> str:
        return f"LogLine({self.line_number}, {self.content[:50]}...)"


class LogParser:
    """
    Parses log files and extracts lines matching specific patterns.
    
    This class provides efficient log file reading with support for
    large files through streaming and pattern matching.
    """
    
    # Common timestamp patterns
    TIMESTAMP_PATTERNS = [
        r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}',  # ISO format
        r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}',   # Common format
        r'\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2}',   # US format
        r'\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\]',  # Bracketed format
    ]
    
    def __init__(self, file_path: str, case_sensitive: bool = False):
        """
        Initialize the LogParser.
        
        Args:
            file_path: Path to the log file
            case_sensitive: Whether pattern matching should be case-sensitive
            
        Raises:
            FileNotFoundError: If the log file does not exist
            IOError: If the file cannot be read
        """
        self.file_path = Path(file_path)
        self.case_sensitive = case_sensitive
        
        if not self.file_path.exists():
            raise FileNotFoundError(f"Log file not found: {file_path}")
        
        if not self.file_path.is_file():
            raise IOError(f"Path is not a file: {file_path}")
    
    def _get_regex_flags(self) -> int:
        """Get regex flags based on case sensitivity setting."""
        return 0 if self.case_sensitive else re.IGNORECASE
    
    def read_lines(self) -> Iterator[LogLine]:
        """
        Read log file line by line.
        
        Yields:
            LogLine objects for each line in the file
            
        Raises:
            IOError: If file cannot be read
        """
        try:
            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line_number, content in enumerate(f, start=1):
                    content = content.rstrip('\n\r')
                    timestamp = self._extract_timestamp(content)
                    yield LogLine(line_number, content, timestamp)
        except Exception as e:
            raise IOError(f"Error reading log file: {e}")
    
    def _extract_timestamp(self, line: str) -> Optional[datetime]:
        """
        Extract timestamp from a log line.
        
        Args:
            line: Log line content
            
        Returns:
            datetime object if timestamp found, None otherwise
        """
        for pattern in self.TIMESTAMP_PATTERNS:
            match = re.search(pattern, line)
            if match:
                try:
                    timestamp_str = match.group()
                    # Try different parsing formats
                    for fmt in ['%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S', '%m/%d/%Y %H:%M:%S']:
                        try:
                            clean_str = timestamp_str.strip('[]')
                            return datetime.strptime(clean_str, fmt)
                        except ValueError:
                            continue
                except Exception:
                    pass
        return None
    
    def find_matches(self, pattern: str) -> List[LogLine]:
        """
        Find all lines matching a regex pattern.
        
        Args:
            pattern: Regular expression pattern to match
            
        Returns:
            List of LogLine objects that match the pattern
            
        Raises:
            re.error: If the pattern is invalid
        """
        flags = self._get_regex_flags()
        compiled_pattern = re.compile(pattern, flags)
        matches = []
        
        for log_line in self.read_lines():
            if compiled_pattern.search(log_line.content):
                matches.append(log_line)
        
        return matches
    
    def count_matches(self, pattern: str) -> int:
        """
        Count the number of lines matching a pattern.
        
        Args:
            pattern: Regular expression pattern
            
        Returns:
            Number of matching lines
        """
        return len(self.find_matches(pattern))
    
    def get_line_count(self) -> int:
        """
        Get total number of lines in the log file.
        
        Returns:
            Total line count
        """
        count = 0
        for _ in self.read_lines():
            count += 1
        return count
    
    def get_sample_lines(self, n: int = 10) -> List[LogLine]:
        """
        Get a sample of lines from the log file.
        
        Args:
            n: Number of sample lines to retrieve
            
        Returns:
            List of sample LogLine objects
        """
        samples = []
        for i, log_line in enumerate(self.read_lines()):
            if i >= n:
                break
            samples.append(log_line)
        return samples
    
    def search_in_range(self, pattern: str, start_line: int, end_line: int) -> List[LogLine]:
        """
        Search for pattern within a specific line range.
        
        Args:
            pattern: Regular expression pattern
            start_line: Starting line number (1-based)
            end_line: Ending line number (inclusive)
            
        Returns:
            List of matching LogLine objects within the range
        """
        flags = self._get_regex_flags()
        compiled_pattern = re.compile(pattern, flags)
        matches = []
        
        for log_line in self.read_lines():
            if log_line.line_number > end_line:
                break
            if log_line.line_number >= start_line:
                if compiled_pattern.search(log_line.content):
                    matches.append(log_line)
        
        return matches
    
    def filter_by_time_window(self, time_window_minutes: int) -> List[LogLine]:
        """
        Filter log lines to only include those within a time window from now.
        
        Args:
            time_window_minutes: Number of minutes to look back from now
            
        Returns:
            List of LogLine objects within the time window
        """
        from datetime import datetime, timedelta
        
        cutoff_time = datetime.now() - timedelta(minutes=time_window_minutes)
        filtered_lines = []
        
        for log_line in self.read_lines():
            if log_line.timestamp and log_line.timestamp >= cutoff_time:
                filtered_lines.append(log_line)
        
        return filtered_lines
    
    def filter_by_time_range(
        self, 
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[LogLine]:
        """
        Filter log lines to only include those within a time range.
        
        Args:
            start_time: Start datetime (inclusive, None for no lower bound)
            end_time: End datetime (inclusive, None for no upper bound)
            
        Returns:
            List of LogLine objects within the time range
        """
        filtered_lines = []
        
        for log_line in self.read_lines():
            # Skip lines without timestamps if time filtering is requested
            if log_line.timestamp is None:
                continue
            
            # Check start time
            if start_time and log_line.timestamp < start_time:
                continue
            
            # Check end time
            if end_time and log_line.timestamp > end_time:
                continue
            
            filtered_lines.append(log_line)
        
        return filtered_lines
    
    def find_matches_with_time_filter(
        self,
        pattern: str,
        time_window_minutes: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[LogLine]:
        """
        Find lines matching a pattern with optional time filtering.
        
        Args:
            pattern: Regular expression pattern to match
            time_window_minutes: Optional time window in minutes from now
            start_time: Optional start datetime for range filtering
            end_time: Optional end datetime for range filtering
            
        Returns:
            List of matching LogLine objects within the time constraints
            
        Raises:
            re.error: If the pattern is invalid
        """
        flags = self._get_regex_flags()
        compiled_pattern = re.compile(pattern, flags)
        matches = []
        
        # Determine which lines to search
        if time_window_minutes and time_window_minutes > 0:
            # Use time window filtering
            lines_to_search = self.filter_by_time_window(time_window_minutes)
        elif start_time or end_time:
            # Use time range filtering
            lines_to_search = self.filter_by_time_range(start_time, end_time)
        else:
            # Search all lines
            lines_to_search = list(self.read_lines())
        
        # Apply pattern matching
        for log_line in lines_to_search:
            if compiled_pattern.search(log_line.content):
                matches.append(log_line)
        
        return matches
