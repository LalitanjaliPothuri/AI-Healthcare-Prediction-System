import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
try:
    import healthcare_ai.data as d
    import healthcare_ai.pages as p
    print('make_recovery_series ->', d.make_recovery_series().to_dict())
    print('render_reporting exists ->', hasattr(p, 'render_reporting'))
except Exception as e:
    print('ERROR', repr(e))
