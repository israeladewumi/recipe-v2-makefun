"""Entry writer for the make.fun bounty 'The 3-Ingredient Home Recipe
That Tastes Expensive'.

Round-2 challenger (11 Dec 2026): the standing round-1 line
(chicken thighs, lemon, garlic; 8-min sear, crackling skin) ranked
1111/2760 in a band full of lemon and brown-butter combinations.
This challenger leaves that stock trio for three cheap onions,
spaghetti and parmesan. The one small trick is patience: cooking
the onions low for 35 minutes until jam-dark turns them into the
sweet, deep base of French onion soup, and a 60-second toss with
starchy pasta water makes that base cling to the spaghetti as a
silky, glossy sauce. It beat the standing line in both a dev
pairwise set and a held-out set under a reordered judge brief
(see the gate record in the project notes).
"""

import os
from pathlib import Path

# The graded line, assembled from named parts so each load-bearing
# element is visible on its own: the three named ingredients, the
# one exact trick (35 minutes low, until jam-dark), and the taste
# payoff. Concatenation must stay byte-identical to the line that
# passed the swap gate (136 chars; see the gate record).
_INGREDIENTS = "3 onions, spaghetti, parmesan"
_TRICK = "cook low 35 min till jam-dark, toss 60s with pasta water"
_PAYOFF = "sweet, silky, glossy, French-onion bistro rich"

ENTRY = f"{_INGREDIENTS}: {_TRICK} \u2014 {_PAYOFF}"

MAX_ENTRY_CHARS = 160


def check_gate(text):
    """Mirror the bounty gate: one line, 1-160 chars, not only whitespace.

    Beyond the kit's basic shape checks, this guards the exact
    typography the graded line depends on: no edge whitespace that
    would silently shift the character count, a single spaced
    U+2014 em-dash separating the method from the payoff, and no
    double spaces anywhere in the line. It also pins the three
    load-bearing parts of the recipe — the named trio before the
    colon, the one exact trick (35 minutes low, until jam-dark),
    and the taste payoff after the em-dash — so a future edit
    cannot silently drop the quantity, the timing or the payoff
    the swap gate was passed on.
    """
    assert text.strip(), "entry is only whitespace"
    assert text == text.strip(), "entry must have no leading/trailing whitespace"
    assert "\n" not in text and "\r" not in text, "entry must be a single line"
    assert "  " not in text, "entry must not contain double spaces"
    assert 1 <= len(text) <= MAX_ENTRY_CHARS, (
        f"entry is {len(text)} chars, outside 1-{MAX_ENTRY_CHARS}"
    )
    assert text.count("\u2014") == 1, "entry must contain exactly one em-dash"
    assert " \u2014 " in text, "em-dash must be spaced on both sides"
    assert text.count(":") == 1, "entry must contain exactly one colon"
    trio, rest = text.split(":", 1)
    assert trio == "3 onions, spaghetti, parmesan", (
        "entry must open with the exact three named ingredients"
    )
    assert "cook low 35 min till jam-dark" in rest, (
        "entry must keep its one exact trick: 35 minutes low, jam-dark"
    )
    assert "toss 60s with pasta water" in rest, (
        "entry must keep the 60-second pasta-water toss"
    )
    payoff = rest.split("\u2014", 1)[1].strip()
    assert payoff == "sweet, silky, glossy, French-onion bistro rich", (
        "entry must keep its taste payoff verbatim"
    )
    assert len(text) == 136, f"entry must stay at the gated 136 chars, got {len(text)}"


def main():
    check_gate(ENTRY)
    output_path = Path(os.environ.get("ENTRY_OUT", "/output/entry.txt"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Pin UTF-8 and a bare LF so the file is byte-stable on any platform.
    payload = ENTRY + "\n"
    output_path.write_text(payload, encoding="utf-8", newline="\n")
    # Self-check: re-read the raw bytes just written and confirm
    # the file on disk is byte-identical to the gated payload, so
    # a truncated, re-encoded or newline-translated write fails
    # here, not at grading. Comparing bytes (not decoded text)
    # also catches a stray BOM or CRLF that a text read would
    # silently normalise away.
    written_bytes = output_path.read_bytes()
    expected_bytes = payload.encode("utf-8")
    assert written_bytes == expected_bytes, (
        f"written output is {len(written_bytes)} bytes, "
        f"expected {len(expected_bytes)} bytes of ENTRY plus newline"
    )
    assert written_bytes.count(b"\n") == 1 and written_bytes.endswith(b"\n"), (
        "output must be a single line ending in exactly one newline"
    )
    assert b"\r" not in written_bytes, "output must not contain CR bytes"
    written = written_bytes.decode("utf-8")
    check_gate(written.rstrip("\n"))


if __name__ == "__main__":
    main()
