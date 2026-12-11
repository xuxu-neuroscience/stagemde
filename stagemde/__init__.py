# -*- coding: utf-8 -*-
"""stagemde — how large would a stage effect have had to be, and would it transfer?

Two halves of the same question:

``stagemde mde``       Given only the stage and donor labels of a design, how large
                       must a stage effect be before the design calls it significant
                       with 80% power?  (the MDE — no expression data needed)
``stagemde transfer``  Given pseudobulk expression and labels, does the label transfer
                       to unseen donors, and when the model refuses to answer, does it
                       say so?  (conformal prediction with abstention)
"""
from .core import __version__, main, design_info, mde, read_design  # noqa: F401

__all__ = ["__version__", "main", "design_info", "mde", "read_design"]
