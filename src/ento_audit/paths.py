"""Host-specific helpers used only during acquisition and legacy publishing."""

import os
from pathlib import Path

_SKILLS = Path.home() / ".gemini/config/plugins/scientific-literature/skills"
OPENALEX_CLI = os.environ.get(
    "OPENALEX_CLI", str(_SKILLS / "literature_search_openalex/scripts/openalex_cli.py")
)
PROCESS_SCRIPT = os.environ.get(
    "PROCESS_SCRIPT", str(_SKILLS / "paper_processing/scripts/process_paper.py")
)
ART_DIR = ARTIFACT_DIR = Path(
    os.environ.get("AUDIT_ARTIFACT_DIR", "reports/artifacts")
).expanduser()
