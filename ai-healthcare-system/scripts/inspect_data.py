import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import importlib
try:
    d = importlib.import_module('healthcare_ai.data')
    print('module file:', getattr(d, '__file__', None))
    print('has make_recovery_series:', hasattr(d, 'make_recovery_series'))
    if hasattr(d, 'make_recovery_series'):
        print(d.make_recovery_series())
except Exception as e:
    print('ERROR', repr(e))
