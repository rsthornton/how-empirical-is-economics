"""Deterministic rules that mark an item as not a research article, before and alongside the model.

A rule hit overrides the model's label. Each rule is named, so the series can be rebuilt without any one of them.
"""
import re

FRONT_MATTER = re.compile(
    r"^\s*(comments?|reply|replies|rejoinder|comments? and discussion|general discussion|discussion|announcements?|"
    r"volume information|front matter|back matter|(jeh |[a-z]+ )?volume \d+ issue \d+.*(cover|matter).*|"
    r"editor'?s?'? (introduction|note|report)|editorial|erratum|errata|corrigendum|correction|index|"
    r"minutes\b.*|report of the .*|reports? of (the )?(secretary|treasurer|editor|committee).*|summaries of articles|"
    r"list of .*|notes|notes and memoranda|books received|new books|new publications|recent publications|"
    r"obituary.*|in memoriam.*|officers.*|research in progress|selected papers|appreciation|"
    r".*: (a )?comment|.*: (a )?reply|.*: (a )?rejoinder|comment on .*|reply to .*)\s*\.?\s*$", re.I)

# Old book reviews come through OpenAlex as articles titled with the book's title, ending in a period,
# usually with no page range. Applied only before 2000, where the pattern holds; checked against the pilot.
BOOK_REVIEW = re.compile(r"^[^?!:]{3,200}\.\s*$")


def rule(title: str, year: int, pages: int | None) -> str | None:
    t = title or ""
    if FRONT_MATTER.match(t):
        return "title"
    if pages is not None and pages <= 2:
        return "two_pages_or_fewer"
    if year < 2000 and pages is None and BOOK_REVIEW.match(t):
        return "book_review_title"
    return None
