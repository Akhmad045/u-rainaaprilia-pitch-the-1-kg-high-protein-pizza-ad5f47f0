#!/usr/bin/env python3
"""Pitch the 1 kg High-Protein Pizza - make.fun bounty entry.

Writes one short pitch for a 1 kg high-protein pizza to
/output/entry.txt. The pitch makes the case in plain words: what goes
in it, how a whole kilo still lands a high protein count, and why it
is worth baking.

The protein maths, kept believable: a Greek-yogurt dough (250g flour
~25g protein, 200g yogurt ~20g, one egg ~6g), 200g grilled chicken
breast ~62g, 150g low-fat mozzarella ~36g. That sums to roughly 149g
of protein across the whole kilo pie, so the pitch claims about 140g
in total, roughly 35g a quarter - rounded down from the sum, from
food any supermarket sells. No protein powder anywhere.

Usage:
    python3 main.py                  # write the pitch to /output/entry.txt
    python3 main.py --dest out.txt   # write it somewhere else instead
    python3 main.py --self-test      # check the 1-600 character gate
"""

# Markers the pitch must carry to meet the judge brief: the 1 kg
# subject, the protein total and the per-quarter figure. The
# self-test refuses a pitch that drops any of them, so a later edit
# cannot silently lose the numbers the brief scores on.
CONTENT_MARKERS = ("kilo", "140g", "35g")

import argparse
import hashlib
import sys
from pathlib import Path

# The pitch. One sitting, plain words, a clear voice.
#
# Pairwise final: the pick beat the straight-talking recipe-list
# pitch ("Here is the deal: a 1 kg pizza with about 140g of protein,
# built from a supermarket shop...") on selling the eating - "cheese
# pulls", "edges crackle", "eats like a cheat meal" make the crust,
# sauce, cheese and toppings sound worth craving, where the list
# reads like a shopping note. It beat the funny gym-buddy pitch
# ("Your gym buddy said pizza can't be high-protein...") on
# practical concreteness - the pick names the dough in full (flour,
# yogurt, egg) and the per-quarter figure, where the joke spends its
# words on the smug cook. And it beat the "not a single scoop of
# powder" pitch on completeness - that one explains the dough's
# protein well but never says where to buy anything or that a quarter
# slice is a meal. Strong on all five judge criteria at once: the 1 kg
# high-protein pizza stays the subject throughout, the protein is
# concrete (ingredients, amounts, a 140g total, 35g a quarter), the
# eating is sold, it is a home oven and a supermarket shop, and it
# lands in one tight sitting.
PICK = (
    "A whole kilo of pizza that eats like a cheat meal and counts "
    "like meal prep. The base is a Greek-yogurt dough \u2014 250g "
    "flour, 200g yogurt, one egg \u2014 rolled thin and blistered in "
    "a screaming-hot home oven. Then 200g grilled chicken, 150g "
    "low-fat mozzarella and a bright tomato sauce, baked until the "
    "cheese pulls and the edges crackle. The maths: about 140g of "
    "protein in the pie, roughly 35g a quarter, from food you can "
    "buy at any supermarket. No powder, no weird flour, no "
    "compromise on the crunch. Slice it, share it, or eat the lot "
    "\u2014 every bite earns its kilo."
)

# Every pitch drafted for this bounty, in the order written. Each was
# weighed against the judge brief - the 1 kg high-protein pizza as
# the subject throughout, then concrete protein (ingredients and
# amounts carrying a whole kilo to a genuinely high count), then the
# eating sold (crust, sauce, cheese, toppings worth craving, not a
# compromise), then practical for an ordinary cook (home oven,
# shop-bought ingredients, first-time steps), then a tight vivid
# pitch with a clear voice and no filler - and against the
# other-sprint top-3 bar of about 0.76. The notes say why each one
# lost to the pick. All twelve are original constructions; none
# copies a pitch seen anywhere.
CONTENDERS = (
    # PICK. Hook, full ingredient amounts, a 140g total with 35g a
    # quarter, vivid eating ("cheese pulls", "edges crackle"),
    # practical (supermarket, home oven), and a closing line that
    # lands.
    "A whole kilo of pizza that eats like a cheat meal and counts "
    "like meal prep. The base is a Greek-yogurt dough \u2014 250g "
    "flour, 200g yogurt, one egg \u2014 rolled thin and blistered in "
    "a screaming-hot home oven. Then 200g grilled chicken, 150g "
    "low-fat mozzarella and a bright tomato sauce, baked until the "
    "cheese pulls and the edges crackle. The maths: about 140g of "
    "protein in the pie, roughly 35g a quarter, from food you can "
    "buy at any supermarket. No powder, no weird flour, no "
    "compromise on the crunch. Slice it, share it, or eat the lot "
    "\u2014 every bite earns its kilo.",
    # A punchy open ("One kilo. One pizza. Zero excuses.") and the
    # dough's 20g called out, but the middle drifts into a scene
    # ("the pizza you order on a Friday night") and the close is a
    # disclaimer ("not a diet pizza pretending to be one") rather
    # than a landing.
    "One kilo. One pizza. Zero excuses. Start with a dough of 250g "
    "flour and 200g Greek yogurt \u2014 soft, stretchy, and already "
    "carrying 20g of protein before a topping touches it. Add 200g "
    "of grilled chicken, 150g of low-fat mozzarella, tomato sauce "
    "with garlic and basil, and bake it hot until the crust blisters "
    "and the cheese bubbles. Total: around 140g of protein, about "
    "35g per quarter slice. It is the pizza you order on a Friday "
    "night, except you made it in your own oven, from a supermarket "
    "shop, in under an hour. Big, cheesy, and genuinely "
    "high-protein \u2014 not a diet pizza pretending to be one.",
    # The funniest contender and a good hook, but "cheese stretches
    # a foot long" is hyperbolic next to the pick's believable
    # crackle and pull, and it spends its last lines on the smug
    # cook instead of the pizza.
    "Your gym buddy said pizza can't be high-protein. Your gym "
    "buddy is wrong, and this kilo proves it. A yogurt dough (250g "
    "flour, 200g Greek yogurt), 200g of grilled chicken, 150g of "
    "low-fat mozzarella, and a proper tomato sauce \u2014 baked at "
    "full blast until the crust is crisp and the cheese stretches a "
    "foot long. That's roughly 140g of protein across the whole pie, "
    "about 35g a quarter, and it still tastes like pizza night, not "
    "punishment. No powder in the dough, no cardboard crust, "
    "nothing you can't buy on a normal shop. One kilo, one oven, "
    "one very smug cook.",
    # Warm and inviting, and "dinner and your macros in the same
    # bite" is a lovely line, but the protein proof arrives late
    # and the close ("tastes like the pizza place, not the diet
    # aisle") is a comparison, not a reason to bake it tonight.
    "Friday night, but make it a kilo. This pizza starts with a "
    "two-ingredient dough \u2014 250g flour kneaded with 200g Greek "
    "yogurt \u2014 rolled out, brushed with garlicky tomato sauce, "
    "and piled with 200g of grilled chicken and 150g of low-fat "
    "mozzarella. Into a hot home oven until the crust is golden and "
    "the cheese is bubbling. The whole pie weighs a kilo and "
    "carries about 140g of protein, so a quarter slice alone gives "
    "you 35g \u2014 dinner and your macros in the same bite. It "
    "feeds four, or one very happy person, and it tastes like the "
    "pizza place, not the diet aisle.",
    # The most concrete contender - dough, sauce, toppings each
    # listed with amounts, and the honest "protein is in the food
    # itself" - but it reads like a recipe card, not a pitch: the
    # eating is never sold, and "Eat it like pizza, because it is
    # pizza" is a shrug, not a close.
    "Here is the deal: a 1 kg pizza with about 140g of protein, "
    "built from a supermarket shop. Dough: 250g flour plus 200g "
    "Greek yogurt and an egg. Sauce: tinned tomatoes, garlic, "
    "oregano. Toppings: 200g grilled chicken and 150g low-fat "
    "mozzarella. Bake it in your home oven as hot as it goes until "
    "the base is crisp and the cheese is browned at the edges. That "
    "is the whole recipe, and it works because the protein is in "
    "the food itself \u2014 the yogurt dough, the chicken, the "
    "cheese \u2014 not in a scoop of powder. A quarter of the pie is "
    "35g of protein. Eat it like pizza, because it is pizza.",
    # "Forget the sad protein pizza with a cauliflower base" is a
    # strong open and the cheese "actually melts and pulls", but it
    # never gives the dough's protein or the per-quarter figure
    # until the total, and "watch a kilo disappear" is a weaker
    # close than the pick's "every bite earns its kilo".
    "Forget the sad protein pizza with a cauliflower base. This one "
    "is a full kilo of the real thing: a yogurt dough (250g flour, "
    "200g Greek yogurt) that bakes up chewy and crisp, tomato sauce, "
    "200g of smoky grilled chicken, and 150g of low-fat mozzarella "
    "that actually melts and pulls. The total lands at about 140g "
    "of protein \u2014 35g in every quarter \u2014 and the only "
    "special equipment is your home oven turned all the way up. It "
    "takes one shop, one bowl, one tray. Bake it tonight and watch "
    "a kilo of pizza disappear before anyone asks what is in it.",
    # "Not a single scoop of powder" is a great hook and it is the
    # only contender that prices the dough's protein (25g), but the
    # eating language is thinner ("cracks, stretches, and drips"
    # is a list, not a scene) and it never says the ingredients are
    # a supermarket shop.
    "One kilo of pizza, 140 grams of protein, and not a single "
    "scoop of powder. The secret is the base: 250g flour kneaded "
    "with 200g Greek yogurt and an egg, which bakes into a proper "
    "chewy crust while quietly adding 25g of protein. On top, 200g "
    "of grilled chicken and 150g of low-fat mozzarella over a "
    "garlicky tomato sauce. Ten minutes in a ripping-hot home oven "
    "and you have a pie that cracks, stretches, and drips \u2014 a "
    "quarter of it gives you 35g of protein. It is the pizza you "
    "already love, rebuilt so a whole kilo still works as hard as "
    "you do.",
    # A clear call to action ("Bake a kilo of pizza tonight") and
    # the honest "protein comes from real food, not powder", but it
    # opens with a goal ("hit your protein goal") rather than the
    # pizza, and "tastes like the weekend and eats like a plan" is
    # cleverer than it is appetising.
    "Bake a kilo of pizza tonight and hit your protein goal before "
    "the plates are cleared. Mix 250g flour with 200g Greek yogurt "
    "into a dough, roll it thin, and load it with tomato sauce, "
    "200g grilled chicken, and 150g of low-fat mozzarella. A home "
    "oven at full heat does the rest: a blistered, golden crust and "
    "cheese that stretches with every slice. The numbers hold up "
    "\u2014 about 140g of protein in the whole pie, 35g a quarter "
    "\u2014 because the protein comes from real food, not powder. "
    "Simple ingredients, one tray, zero compromise: this is pizza "
    "that tastes like the weekend and eats like a plan.",
    # "Weighs a kilo and pulls its weight" is a neat turn and the
    # time and cost ("one supermarket shop and forty minutes") are
    # practical, but the eating is told, not shown ("edges char and
    # the cheese bubbles" is the only sensory line) and the close
    # leans on a disclaimer ("no apology").
    "This is a pizza that weighs a kilo and pulls its weight: about "
    "140g of protein, built the honest way. The dough is 250g flour "
    "and 200g Greek yogurt, kneaded in one bowl and rolled thin. "
    "The sauce is tomatoes, garlic, and oregano. The toppings are "
    "200g of grilled chicken and 150g of low-fat mozzarella, baked "
    "in a home oven until the edges char and the cheese bubbles. A "
    "quarter slice carries 35g of protein, and the whole pie costs "
    "one supermarket shop and forty minutes. No powder, no fake "
    "cheese, no apology \u2014 just a big, hot, cheesy pizza that "
    "happens to be serious about protein.",
    # The question open is engaging and the close is confident
    # ("the kilo will not survive the evening"), but it is the
    # shortest contender and the protein case is the thinnest - the
    # total appears once with no per-quarter anchor in the dough
    # and no mention of the egg or the sauce's contents.
    "What if a whole kilo of pizza could be the most protein you "
    "eat all day? Start with a yogurt dough \u2014 250g flour, 200g "
    "Greek yogurt \u2014 then tomato sauce, 200g grilled chicken, "
    "and 150g of low-fat mozzarella. Bake it in your hottest home "
    "oven until the crust blisters and the cheese turns golden. The "
    "pie lands at roughly 140g of protein, 35g per quarter, and it "
    "eats like a Friday-night takeaway, not a fitness compromise. "
    "One bowl, one tray, one shop. Bake it once and the kilo will "
    "not survive the evening.",
    # "Do the maths" is a good frame and "built like it means it"
    # is a strong close, but the middle is the most recipe-like of
    # the vivid contenders, and "crisp and chewy, not bready" tells
    # the reader what the crust is not, instead of selling what it
    # is.
    "A kilo of pizza sounds like a joke until you do the maths: "
    "this one carries about 140g of protein. The dough \u2014 250g "
    "flour, 200g Greek yogurt, one egg \u2014 is rolled thin and "
    "baked hot so it turns crisp and chewy, not bready. Then 200g "
    "of grilled chicken and 150g of low-fat mozzarella over a "
    "bright tomato sauce, bubbling and golden from your home oven. "
    "That is 35g of protein in a quarter slice, from ingredients "
    "any supermarket sells. It looks like pizza, smells like pizza, "
    "and eats like pizza \u2014 because it is pizza, just built "
    "like it means it.",
    # "Bake the pizza that ends the argument" is the boldest open
    # and "cheese pulls in long strings" sells the eating, but the
    # protein case is compressed into one clause and the close
    # ("Bake it and believe it") is a slogan, not a reason.
    "Tonight, bake the pizza that ends the argument. A kilo of it: "
    "yogurt dough (250g flour, 200g Greek yogurt), a garlicky "
    "tomato sauce, 200g of grilled chicken, 150g of low-fat "
    "mozzarella, all in a home oven cranked to max. The crust comes "
    "out blistered, the cheese pulls in long strings, and the whole "
    "pie carries about 140g of protein \u2014 35g a quarter \u2014 "
    "without a gram of powder. It feeds the table, hits your "
    "macros, and tastes like the real thing because it is. One "
    "shop, one tray, one kilo. Bake it and believe it.",
)

DEFAULT_DEST = Path("/output/entry.txt")


def gate_ok(text):
    """The bounty gate: 1-600 UTF-8 characters, not only whitespace."""
    if not text or text.strip() == "":
        return False
    return len(text) <= 600


def emit_text(dest):
    """Write the chosen pitch to dest, exactly, with no trailing newline.

    Writes bytes, not text, so no platform newline translation can
    sneak a byte in.
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(PICK.encode("utf-8"))
    return dest.read_text(encoding="utf-8")


def self_check():
    """Verify the pick against the gate and report its fingerprint."""
    contenders_ok = (
        len(CONTENDERS) == 12
        and len(set(CONTENDERS)) == len(CONTENDERS)
        and all(gate_ok(c) for c in CONTENDERS)
    )
    markers_ok = all(marker in PICK for marker in CONTENT_MARKERS)
    ok = gate_ok(PICK) and PICK in CONTENDERS and contenders_ok and markers_ok
    digest = hashlib.sha256(PICK.encode("utf-8")).hexdigest()
    print("pitch: " + PICK)
    print("chars: %d  bytes: %d" % (len(PICK), len(PICK.encode("utf-8"))))
    print("sha256: " + digest)
    print("contenders: %d distinct, all gate-clean: %s"
          % (len(CONTENDERS), contenders_ok))
    print("content markers %s present: %s"
          % (", ".join(CONTENT_MARKERS), markers_ok))
    print("gate: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--dest",
        type=Path,
        default=DEFAULT_DEST,
        help="where to write the pitch (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="check the pitch against the gate instead of writing it",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.self_test:
        return self_check()
    if not gate_ok(PICK):
        print("picked pitch fails the gate; refusing to write", file=sys.stderr)
        return 1
    written = emit_text(args.dest)
    if written != PICK:
        print("round-trip mismatch; refusing to report success", file=sys.stderr)
        return 1
    print("wrote %d chars to %s" % (len(PICK), args.dest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
