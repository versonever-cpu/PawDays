"""CI entry for expense categories plus the lane 15/16 fund and vet-export checks."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().with_name('test_lane_15_16_fund_export.py')), run_name='__main__')
