"""Shared print typography and mark colors for the KDD result figures."""

import matplotlib as mpl

INK = "#171717"
# Dark blue and dark red from Paul Tol's medium-contrast scheme.
VIRTUAL = "#004488"
SECONDARY = "#994455"
MUTED = "#373737"
RULE = "#666666"
ZERO = "#505050"
FIGURE_WIDTH = 7.0
HEADING = 11
SUBHEADING = 9.6
LABEL = 9


def apply_style():
    """Use a portable Matplotlib font. The typeset paper uses Biolinum."""
    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": LABEL,
            "axes.titlesize": HEADING,
            "axes.titleweight": "bold",
            "axes.labelsize": LABEL,
            "xtick.labelsize": LABEL,
            "ytick.labelsize": LABEL,
            "legend.fontsize": LABEL,
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.edgecolor": RULE,
            "axes.linewidth": 0.75,
            "axes.grid": False,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "figure.dpi": 120,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "pdf.use14corefonts": False,
            "svg.fonttype": "none",
            "axes.unicode_minus": True,
        }
    )
