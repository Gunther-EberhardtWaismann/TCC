import sys

from ..paths import install

install()

from .server import main

sys.exit(main())
