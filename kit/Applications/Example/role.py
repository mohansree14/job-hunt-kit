# Example role: copy this folder per job (folder name = slug), then run: python build_cvs.py <slug>
from cv_base import P_EXAMPLE

ROLE = dict(
    location="County, UK (open to relocating to City)",
    summary=r"Open with the target role's title, then three or four sentences of evidence from cv-facts.md, in the advert's own words.",
    skills=[
        ("Heading mirroring the advert", "tool, tool, tool."),
        ("Another heading", "tool, tool."),
        ("Another heading", "tool, tool."),
    ],
    # experience={"current": [r"Bullet tailored to this advert.", r"...", r"..."]},
    projects=[P_EXAMPLE],
)
