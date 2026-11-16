import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")   # numpy otherwise reserves about 1.5 GB of thread buffers per process

VERSION = "Mk.6"            # the set this generator builds; history and frozen copies: VERSIONS.md, versions/
