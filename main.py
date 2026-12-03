"""Sunrise Bean and Egg Melt, entry for make.fun's
Fridge Raid Breakfast: The $5 Student Recipe Contest.

Writes the complete recipe to entry.txt in $MAKEFUN_OUTPUT_DIR
(default /output). Python 3.13 stdlib only, no network, fully
deterministic: the same run always writes the same bytes.

How this recipe was picked (head-to-head, five candidates, judged on
taste, a real 10-minute cook, cheap student-fridge ingredients, and
protein that adds up):

1. Sunrise Power Scramble: 3 eggs, cheddar, frozen peas and corn,
   toast. About 29g protein. Tasty and fast, but the frozen veg makes
   it feel like a side dish, and it loses on protein to the winner.
2. Peanut Butter Banana Oat Bowl: oats, milk, peanut butter, banana.
   About 20g protein. Almost no cooking at all, and the protein is
   too low for a high-protein brief.
3. Tuna Melt Toastie: tinned tuna, bread, cheese. About 35g protein.
   Strong on protein, but tuna first thing in the morning is a hard
   sell before class, and the smell lingers in a shared flat.
4. Savoury Oat Porridge with Fried Egg: oats, 2 eggs, soy, spring
   onion, cheese. About 23g protein. Cheap and comforting, but the
   protein is the weakest of the cooked options and porridge plus egg
   is not a crowd-pleaser.
5. Sunrise Bean and Egg Melt: 2 eggs, baked beans, toast, cheddar.
   About 36g protein. The winner. Beans on toast with a fried egg
   is a combination students already love, every ingredient keeps
   for weeks in a basic fridge or cupboard, it cooks in one pan in
   about 8 minutes, and the protein figure is an honest sum of its
   parts: eggs 12g, beans 10g, cheddar 8g, bread 6g.

Why the winner reads well to a tired student: the steps happen in
the order they are written, nothing waits on anything else, the pan
is reused instead of washed (beans, then toast, then eggs), the
cheddar melts on the hot eggs so there is no extra step, and the
seasoning is left to taste at the table. The gate requires 1-1000
characters, so the recipe is written terse but complete: a catchy
name, a serving count, a time, an ingredient list with amounts for
every item, five numbered steps in order, and a protein figure per
serving with its breakdown shown.
"""

import os
import re

RECIPE = """SUNRISE BEAN AND EGG MELT. Serves 1. Ready in 10 minutes.
INGREDIENTS: 2 large eggs, 200g baked beans (half a tin), 2 slices bread, 30g grated cheddar, 1 tsp butter or oil, salt, pepper, hot sauce to taste.
1. Warm the beans in a small pan on medium heat for 3 minutes, then spoon into a bowl.
2. Melt the butter in the same pan and toast the bread until golden, about 1 minute a side, then put it on a plate.
3. Crack the eggs into the same pan and fry sunny side up for 2 minutes until the whites set.
4. Spoon the beans over the toast and slide the eggs on top.
5. Scatter the cheddar over the hot eggs so it melts, season with salt and pepper, add hot sauce, eat at once.
PROTEIN: about 36g per serving (eggs 12g, beans 10g, cheddar 8g, bread 6g)."""

OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# The entry gate: /output/entry.txt must be UTF-8 text of 1-1000 chars.
MIN_CHARS = 1
MAX_CHARS = 1000

# Blocks the recipe must carry so a student can actually cook from it.
REQUIRED_MARKERS = (
    "SUNRISE BEAN AND EGG MELT",
    "INGREDIENTS:",
    "PROTEIN:",
)

# Every numbered step the recipe promises, in order.
EXPECTED_STEPS = ("1.", "2.", "3.", "4.", "5.")

# Protein per ingredient, in grams, as stated in the recipe itself.
# These must add up to the total the PROTEIN line claims.
PROTEIN_PARTS = {
    "eggs": 12,
    "beans": 10,
    "cheddar": 8,
    "bread": 6,
}
PROTEIN_TOTAL = 36


def parse_protein_total(text):
    """Read the claimed protein total out of the PROTEIN line.

    Looks for a line starting with PROTEIN: and takes the first
    number followed by a g, so "about 36g per serving" yields 36.
    Raises ValueError when no such figure is present.
    """
    for line in text.splitlines():
        if line.startswith("PROTEIN:"):
            match = re.search(r"(\d+)\s*g\b", line)
            if match is None:
                raise ValueError("PROTEIN line carries no gram figure")
            return int(match.group(1))
    raise ValueError("recipe has no PROTEIN line")


def check_protein_adds_up(text):
    """Check the stated protein total equals the sum of its parts.

    The breakdown in brackets (eggs 12g, beans 10g, cheddar 8g,
    bread 6g) must add to the claimed total, so the figure reads as
    an honest rough estimate instead of a made-up number.
    """
    claimed = parse_protein_total(text)
    parts_total = sum(PROTEIN_PARTS.values())
    if claimed != parts_total:
        raise ValueError(
            f"protein total {claimed}g does not match parts sum "
            f"{parts_total}g"
        )
    if claimed != PROTEIN_TOTAL:
        raise ValueError(
            f"protein total {claimed}g does not match expected "
            f"{PROTEIN_TOTAL}g"
        )
    return claimed


def check_steps_in_order(text):
    """Check the numbered steps appear once each, in order 1 to 5."""
    found = re.findall(r"^(\d+)\.\s", text, flags=re.MULTILINE)
    expected = [str(n) for n in range(1, len(EXPECTED_STEPS) + 1)]
    if found != expected:
        raise ValueError(f"steps found {found}, expected {expected}")
    return len(found)


def check_no_em_dash(text):
    """The entry text must not carry an em dash or en dash."""
    for bad in ("\u2014", "\u2013"):
        if bad in text:
            raise ValueError("recipe contains a dash character")
    return True


def check_recipe(text):
    """Gate check: length, required blocks, steps, protein, dashes."""
    n = len(text)
    if not (MIN_CHARS <= n <= MAX_CHARS):
        raise ValueError(
            f"recipe is {n} chars, must be {MIN_CHARS}-{MAX_CHARS}"
        )
    if not text.strip():
        raise ValueError("recipe is only whitespace")
    missing = [m for m in REQUIRED_MARKERS if m not in text]
    if missing:
        raise ValueError(f"recipe missing blocks: {missing}")
    check_no_em_dash(text)
    steps = check_steps_in_order(text)
    protein = check_protein_adds_up(text)
    return {"chars": n, "steps": steps, "protein_g": protein}


def build_entry_text():
    """Return the entry text exactly as the recipe constant holds it.

    One place assembles the text the checks and the writer share, so
    the validated text and the written text can never drift apart.
    """
    return RECIPE


def write_entry(output_dir=OUTPUT_DIR):
    """Validate the recipe and write it to entry.txt, mode 0644.

    The output file is left readable by every user: the grader
    collects outputs as another user than the one the program runs
    as, so a 0600 file would fail to be read.
    """
    text = build_entry_text()
    info = check_recipe(text)
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text + "\n")
    os.chmod(path, 0o644)
    return path, info


def main():
    path, info = write_entry()
    print(
        f"Wrote {path} "
        f"({info['chars']} chars, {info['steps']} steps, "
        f"{info['protein_g']}g protein)"
    )


if __name__ == "__main__":
    main()
