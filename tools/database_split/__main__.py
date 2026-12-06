import sys

from ..paths import install

install()

from .cli import main

sys.exit(main())
