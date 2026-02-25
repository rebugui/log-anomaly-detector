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
Log Anomaly Detector - A CLI tool for detecting anomalies in log files.

This package provides functionality to analyze log files for patterns
and detect anomalies based on configurable thresholds.
"""

__version__ = "1.0.0"
__author__ = "rebugui"

from log_anomaly_detector.cli import main

__all__ = ["main"]
