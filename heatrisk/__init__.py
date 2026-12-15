"""Heat Risk India: heat-stress levels, IMD heat-wave rules and safer outdoor hours."""
from heatrisk.core import (
                           LEVELS,
                           daily_normals,
                           hard_work_ok,
                           heat_index_c,
                           hour_level,
                           imd_flag,
                           safer_windows,
                           summarize_day,
                           wet_bulb_c,
)

__version__ = "1.0.0"
__all__ = ["LEVELS", "daily_normals", "hard_work_ok", "heat_index_c", "hour_level", "imd_flag",
           "safer_windows", "summarize_day", "wet_bulb_c"]
