# -*- coding: utf-8 -*-
"""`python -m stagemde` and the `stagemde` console script."""
import sys

from .core import main


def run():
    return sys.exit(main())


if __name__ == "__main__":
    run()
