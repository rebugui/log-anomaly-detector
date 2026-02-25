#!/usr/bin/env python3
"""
Final verification script to ensure all fixes are working correctly.
"""
import sys
import subprocess

def run_test(description, command):
    """Run a test command and report results."""
    print(f"\n{'='*60}")
    print(f"Testing: {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print(f"✅ PASSED")
            if result.stdout:
                print(result.stdout[:200])
            return True
        else:
            print(f"❌ FAILED")
            print(f"Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def main():
    """Run all verification tests."""
    print("\n" + "="*60)
    print("FINAL VERIFICATION - Log Anomaly Detector")
    print("="*60)
    
    tests = [
        ("Python Syntax Check", "python -m py_compile log_anomaly_detector/anomaly_detector.py"),
        ("Import Test", "python -c 'from log_anomaly_detector.anomaly_detector import AnomalyDetector, AnomalyResult'"),
        ("CLI Help", "python -m log_anomaly_detector --help"),
        ("CLI Analyze Command", "python -m log_anomaly_detector analyze sample.log --anomalies-only"),
        ("Comprehensive Tests", "python test_comprehensive.py"),
        ("Example Usage", "python example_usage.py"),
    ]
    
    results = []
    for description, command in tests:
        results.append(run_test(description, command))
    
    print("\n" + "="*60)
    print("FINAL RESULTS")
    print("="*60)
    
    total = len(results)
    passed = sum(results)
    
    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    
    if all(results):
        print("\n✅ ALL TESTS PASSED - Project is fully functional!")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED - Please review errors above")
        return 1

if __name__ == "__main__":
    sys.exit(main())
