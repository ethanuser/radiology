"""One place for the version every document shows, and the release whose predictions are archived.

VERSION changes with any release of the model or its documents. PREDICTIONS_RELEASE names the archive in
outputs/predictions/ and changes only when the main simulation's results change (a new archive is then written once and
never edited); a documentation or sensitivity-analysis release keeps the archive of the release whose numbers it reports.
"""
VERSION = "2.1.0"
PREDICTIONS_RELEASE = "2026-11-v2.0"
