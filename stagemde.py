#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Backward-compatible entry point.

The implementation lives in the ``stagemde`` package (``stagemde/core.py``).  This
file exists so that every command in the paper's methods section, written as
``python stagemde.py ...``, keeps working.  New code should use the console script
``stagemde ...`` or ``python -m stagemde ...``.
"""
import sys

from stagemde.core import main

if __name__ == "__main__":
    sys.exit(main())
