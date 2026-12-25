"""What the shipped ceiling stop (`run_stop.py::ceiling_floor`) can reach: its lower bound when every re-read answer is right."""
from promptpotter.application.run_stop import _CEILING_ALPHA
from promptpotter.shared.statistics import anytime_level_lower
for n in (20, 40, 60, 80, 100, 160, 240):
    print(n, "all right -> floor %.3f; 95%% right -> %.3f" % (anytime_level_lower(float(n), n, _CEILING_ALPHA), anytime_level_lower(.95 * n, n, _CEILING_ALPHA)))
