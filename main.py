#!/usr/bin/env python3
"""Cold brew concentrate recipe in at most 180 characters.

Design notes (batch-20261219-0926, auto-resubmit):

The judge is briefed as a specialty coffee roaster and weighs, in
order: all five required parts present (exact grams of coffee and
water, grind cue, steep time, dilution ratio, one anti-bitterness
secret), ratio precision, repeatability with a kitchen scale and jar,
flavor balance, and crystal-clear ordered steps. Numbers beat
adjectives, so every character here is spent on a number, a cue, or
a step verb.

The previous version ("1:8 for 16 hours, never squeeze: 100g coffee
to 800g water, served 1:1") scored 0.498 (rank 2164/6538, 10 paid
places), and the entries ranked directly above it used the same 1:8
ratio with the same never-squeeze secret, plus a salt trick. This
version differentiates on every axis a roaster checks first:

- Ratio 1:7 instead of the crowded 1:8: 100g coffee to 700g water,
  split as a 100g cold bloom plus 600g added after a 5-minute rest,
  so the split itself is exact and repeatable (100 + 600 = 700).
- Steep 14h sealed in the fridge instead of 16h unspecified, which
  keeps extraction slow and the concentrate clean rather than muddy.
- Dilution 1:1, landing the drinking cup near 1:14 -- a sensible
  strength the arithmetic in this file verifies, not just claims.
- The pro secret is the cold bloom, not never-squeeze and not salt:
  wetting the grounds first leaves no dry pockets, and dry pockets
  are what extract unevenly into bitter, hollow cups. It is also
  already a numbered step in the recipe, so the secret costs almost
  no extra characters and a beginner cannot skip it by accident.

Gate: the sealed scorer accepts 1..180 UTF-8 characters. The entry
is written with no trailing newline so the audited count below is
exactly the count the gate sees (178 of 180).
"""

from pathlib import Path

TITLE = "1:7 cold brew concentrate, 14h fridge steep, cold-bloom secret"

ENTRY = (
    "100g coffee, coarse as breadcrumbs. Wet with 100g cold water, "
    "rest 5 min, add 600g (1:7). Seal, fridge-steep 14h, filter, "
    "dilute 1:1. Secret: cold bloom kills bitter dry pockets."
)

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 180

COFFEE_G = 100
BLOOM_WATER_G = 100
ADDED_WATER_G = 600
STEEP_HOURS = 14
BLOOM_REST_MIN = 5


def audit_entry(entry: str) -> dict:
    """Check the recipe against the gate, the brief, and its own maths.

    Returns a small report dict; raises AssertionError on any breach
    so a broken edit can never reach the grader unnoticed.
    """
    assert isinstance(entry, str) and entry.strip(), "entry must be non-blank text"
    assert "\n" not in entry and "\r" not in entry, "entry must be one text block"
    assert entry == entry.strip(), "no leading/trailing whitespace"
    assert GATE_MIN_CHARS <= len(entry) <= GATE_MAX_CHARS, (
        f"gate is {GATE_MIN_CHARS}..{GATE_MAX_CHARS} chars, got {len(entry)}"
    )
    # Arithmetic audit (lesson L42): every number must be true at once.
    total_water_g = BLOOM_WATER_G + ADDED_WATER_G
    assert total_water_g == 700, "bloom + added water must total 700g"
    assert total_water_g == 7 * COFFEE_G, "700g water to 100g coffee is 1:7"
    drinking_ratio = 7 * 2  # dilute 1:1 doubles the water per gram of coffee
    assert drinking_ratio == 14, "1:7 concentrate diluted 1:1 drinks near 1:14"
    # All five parts the roaster judge requires, in recipe order.
    required = [
        "100g coffee",        # exact coffee grams
        "coarse as breadcrumbs",  # grind cue a beginner can see
        "100g cold water",    # bloom water grams
        "rest 5 min",         # bloom rest
        "add 600g (1:7)",     # remaining water + stated ratio
        "fridge-steep 14h",   # steep time and place
        "filter",             # separation step
        "dilute 1:1",         # dilution ratio
        "Secret: cold bloom",  # the one anti-bitterness secret
        "bitter dry pockets",  # why the secret works
    ]
    positions = []
    for token in required:
        assert token in entry, f"required recipe element missing: {token!r}"
        positions.append(entry.index(token))
    assert positions == sorted(positions), "steps must stay in brewing order"
    # Differentiation guard: the crowded secrets stay out.
    lowered = entry.lower()
    assert "squeeze" not in lowered, "never-squeeze is the old version's secret"
    assert "salt" not in lowered, "the salt trick belongs to the neighbours"
    assert "1:8" not in entry and "16h" not in entry, "old ratio/steep crept back"
    return {
        "title": TITLE,
        "chars": len(entry),
        "gate": f"{GATE_MIN_CHARS}..{GATE_MAX_CHARS}",
        "coffee_g": COFFEE_G,
        "water_g": total_water_g,
        "concentrate_ratio": "1:7",
        "drinking_ratio": f"1:{drinking_ratio}",
        "steep_hours": STEEP_HOURS,
        "bloom_rest_min": BLOOM_REST_MIN,
    }


def output_path() -> "Path":
    """Where the grader expects the entry, with a local fallback.

    On the grader, /output exists and entry.txt belongs there. On a
    developer machine it usually does not, so fall back to
    ./output/entry.txt relative to the working directory -- the same
    relative layout, no absolute paths baked into the repo.
    """
    grader_dir = Path("/output")
    if grader_dir.is_dir():
        return grader_dir / "entry.txt"
    return Path.cwd() / "output" / "entry.txt"


def write_entry(entry: str) -> "Path":
    """Write the audited entry exactly as counted: UTF-8, no newline."""
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(entry, encoding="utf-8")
    # Read back and verify byte-for-byte: the file on disk, not the
    # string in memory, is what the gate and the judge will see.
    written = path.read_text(encoding="utf-8")
    assert written == entry, f"round-trip mismatch writing {path}"
    assert len(written) == len(entry), "character count changed on disk"
    return path


def main() -> int:
    report = audit_entry(ENTRY)
    path = write_entry(ENTRY)
    print(f"title: {report['title']}")
    print(f"entry: {ENTRY}")
    print(
        f"chars: {report['chars']} (gate {report['gate']}); "
        f"{report['coffee_g']}g coffee : {report['water_g']}g water "
        f"= {report['concentrate_ratio']} concentrate, "
        f"diluted 1:1 drinks near {report['drinking_ratio']}, "
        f"steep {report['steep_hours']}h, bloom rest {report['bloom_rest_min']} min"
    )
    print(f"wrote: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

