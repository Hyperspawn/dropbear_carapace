import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process

# the set this generator builds; history and frozen copies: VERSIONS.md, versions/.  tools/mk.py rewrites the default
# when it builds a version, so a frozen copy of the generator builds its own version.
VERSION = os.environ.get("CARAPACE_MK") or "Mk.16"
TAG = VERSION.lower().replace(".", "")          # "mk9", "mk10", ...: selects the design language in variants.py
# Mk.14 is built on the final actuators, so a plain toolsuild.py of it reads that hardware set too
if TAG in ("mk14", "mk15", "mk16"):
    os.environ.setdefault("CARAPACE_ROBOT_DATA", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data",
                                                              "robot_final" if TAG == "mk14" else "robot_final2"))
