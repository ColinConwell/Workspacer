#!/usr/bin/env python
"""Run all tests for workspacer package."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def run_all_tests():
    """Run all test modules."""
    test_modules = [
        'tests.test_config',
        'tests.test_paths',
        'tests.test_validation',
        'tests.test_integration',
    ]
    
    failed = []
    passed = []
    
    print("=" * 70)
    print("Running Workspacer Tests")
    print("=" * 70)
    print()
    
    for module_name in test_modules:
        print(f"Running {module_name}...")
        print("-" * 70)
        
        try:
            module = __import__(module_name, fromlist=[''])
            
            # Run all test functions
            test_count = 0
            for name in dir(module):
                if name.startswith('test_'):
                    test_func = getattr(module, name)
                    if callable(test_func):
                        # Save current working directory
                        import os
                        saved_cwd = os.getcwd()
                        try:
                            test_func()
                            test_count += 1
                        except Exception as e:
                            import traceback
                            print(f"✗ {name} failed: {e}")
                            if '--verbose' in sys.argv:
                                traceback.print_exc()
                            failed.append(f"{module_name}.{name}")
                        finally:
                            # Restore working directory
                            try:
                                os.chdir(saved_cwd)
                            except:
                                pass
            
            print(f"✓ {module_name}: {test_count} tests passed")
            passed.append(module_name)
            
        except Exception as e:
            print(f"✗ {module_name} failed to run: {e}")
            failed.append(module_name)
        
        print()
    
    # Summary
    print("=" * 70)
    print("Test Summary")
    print("=" * 70)
    print(f"Passed: {len(passed)}")
    print(f"Failed: {len(failed)}")
    
    if failed:
        print("\nFailed tests:")
        for test in failed:
            print(f"  - {test}")
        return 1
    else:
        print("\n✓ All tests passed!")
        return 0


if __name__ == '__main__':
    sys.exit(run_all_tests())

