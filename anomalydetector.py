class AnomalyDetector:
    """
    Detects anomalies in log files based on pattern frequency.
    
    This class analyzes log files against configured patterns and
    identifies when pattern occurrences exceed defined thresholds.
    """
    
    def __init__(self, config: Config):
        """
        Initialize the AnomalyDetector.
        
        Args:
            config: Configuration object with patterns and settings
        """
        self.config = config
    
    def analyze_file(
        self, 
        log_file: str,
        time_window_minutes: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[AnomalyResult]:
        """
        Analyze a log file for all configured patterns.
        
        Args:
            log_file: Path to the log file
            time_window_minutes: Optional time window in minutes from now
            start_time: Optional start datetime for range filtering
            end_time: Optional end datetime for range filtering
            
        Returns:
            List of AnomalyResult objects for each pattern
            
        Raises:
            FileNotFoundError: If log file doesn't exist
            IOError: If file cannot be read
        """
        # Use config defaults if not specified
        if time_window_minutes is None and self.config.time_window_minutes > 0:
            time_window_minutes = self.config.time_window_minutes
        
        parser = LogParser(log_file, case_sensitive=self.config.case_sensitive)
        results = []
        
        for pattern_config in self.config.patterns:
            result = self._check_pattern(
                parser, 
                pattern_config, 
                time_window_minutes=time_window_minutes,
                start_time=start_time,
                end_time=end_time
            )
            results.append(result)
        
        return results
    
    def _check_pattern(
        self,
        parser: LogParser,
        pattern_config: PatternConfig,
        time_window_minutes: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> AnomalyResult:
        """
        Check a single pattern against the log file.
        
        Args:
            parser: LogParser instance
            pattern_config: Pattern configuration to check
            time_window_minutes: Optional time window in minutes from now
            start_time: Optional start datetime for range filtering
            end_time: Optional end datetime for range filtering
            
        Returns:
            AnomalyResult with detection details
        """
        # Use time-filtered search if time parameters are provided
        if time_window_minutes or start_time or end_time:
            matches = parser.find_matches_with_time_filter(
                pattern_config.regex,
                time_window_minutes=time_window_minutes,
                start_time=start_time,
                end_time=end_time
            )
        else:
            matches = parser.find_matches(pattern_config.regex)
        
        count = len(matches)
        
        # Determine severity based on threshold deviation
        severity = self._calculate_severity(count, pattern_config.threshold)
        
        # Get sample lines (limited by config)
        sample_lines = matches[:self.config.show_lines]
        
        return AnomalyResult(
            pattern_name=pattern_config.name,
            count=count,
            threshold=pattern_config.threshold,
            is_anomaly=count > pattern_config.threshold,
            sample_lines=sample_lines,
            severity=severity
        )
    
    def _calculate_severity(self, count: int, threshold: int) -> str:
        """
        Calculate severity level based on threshold deviation.
        
        Args:
            count: Actual count
            threshold: Configured threshold
            
        Returns:
            Severity level: 'low', 'medium', 'high', or 'critical'
        """
        if count <= threshold:
            return 'low'
        
        deviation = ((count - threshold) / threshold) * 100
        
        if deviation >= 200:
            return 'critical'
        elif deviation >= 100:
            return 'high'
        elif deviation >= 50:
            return 'medium'
        else:
            return 'low'
    
    def analyze_pattern(
        self, 
        log_file: str, 
        pattern_name: str,
        time_window_minutes: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> AnomalyResult:
        """
        Analyze a specific pattern in a log file.
        
        Args:
            log_file: Path to the log file
            pattern_name: Name of the pattern to check
            time_window_minutes: Optional time window in minutes from now
            start_time: Optional start datetime for range filtering
            end_time: Optional end datetime for range filtering
            
        Returns:
            AnomalyResult for the specified pattern
            
        Raises:
            KeyError: If pattern name not found in configuration
        """
        pattern_config = self.config.get_pattern_by_name(pattern_name)
        parser = LogParser(log_file, case_sensitive=self.config.case_sensitive)
        
        return self._check_pattern(
            parser,
            pattern_config,
            time_window_minutes=time_window_minutes,
            start_time=start_time,
            end_time=end_time
        )
    
    def get_anomalies_only(
        self, 
        log_file: str,
        time_window_minutes: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[AnomalyResult]:
        """
        Get only the anomalies detected in the log file.
        
        Args:
            log_file: Path to the log file
            time_window_minutes: Optional time window in minutes from now
            start_time: Optional start datetime for range filtering
            end_time: Optional end datetime for range filtering
            
        Returns:
            List of AnomalyResult objects that are anomalies
        """
        all_results = self.analyze_file(
            log_file,
            time_window_minutes=time_window_minutes,
            start_time=start_time,
            end_time=end_time
        )
        
        return [r for r in all_results if r.is_anomaly]
    
    def get_summary(
        self, 
        log_file: str,
        time_window_minutes: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict:
        """
        Get a summary of the log analysis.
        
        Args:
            log_file: Path to the log file
            time_window_minutes: Optional time window in minutes from now
            start_time: Optional start datetime for range filtering
            end_time: Optional end datetime for range filtering
            
        Returns:
            Dictionary with summary statistics
        """
        results = self.analyze_file(
            log_file,
            time_window_minutes=time_window_minutes,
            start_time=start_time,
            end_time=end_time
        )
        parser = LogParser(log_file)
        total_lines = parser.get_line_count()
        
        anomalies = [r for r in results if r.is_anomaly]
        
        summary = {
            'file': log_file,
            'total_lines': total_lines,
            'patterns_checked': len(results),
            'anomalies_detected': len(anomalies),
            'results': results,
            'has_critical': any(r.severity == 'critical' for r in results),
            'has_high': any(r.severity == 'high' for r in results),
        }
        
        # Add time filtering info to summary
        if time_window_minutes:
            summary['time_window_minutes'] = time_window_minutes
        if start_time:
            summary['start_time'] = start_time.isoformat()
        if end_time:
            summary['end_time'] = end_time.isoformat()
        
        return summary
    
    def compare_patterns(self, log_file: str) -> List[Tuple[str, int, int, bool]]:
        """
        Compare all patterns and return sorted results.
        
        Args:
            log_file: Path to the log file
            
        Returns:
            List of tuples (pattern_name, count, threshold, is_anomaly)
            sorted by deviation from threshold
        """
        results = self.analyze_file(log_file)
        
        # Sort by deviation (anomalies first, then by count)
        sorted_results = sorted(
            results,
            key=lambda r: (not r.is_anomaly, -r.deviation_percentage),
        )
        
        return [
            (r.pattern_name, r.count, r.threshold, r.is_anomaly)
            for r in sorted_results
        ]