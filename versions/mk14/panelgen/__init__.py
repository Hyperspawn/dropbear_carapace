import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process

# the set this generator builds; history and frozen copies: VERSIONS.md, versions/.  tools/mk.py rewrites the default
# when it builds a version, so a frozen copy of the generator builds its own version.
VERSION = os.environ.get("CARAPACE_MK") or "Mk.14"
TAG = VERSION.lower().replace(".", "")          # "mk9", "mk10", ...: selects the design language in variants.py
