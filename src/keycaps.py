"""Omarchy keycaps: the Super key (1.25u) and the space bar (6.25u). Cherry profile, bottom row, MX stems.

    pip install cadquery
    python keycaps.py            writes every STL to ../stl
    python keycaps.py 0.05       the same with looser stems (0.00 = as shipped; pick yours with stl/fit-test.stl)

The key sizes are those of KeyV2 by rsheldiii (github.com/rsheldiii/KeyV2, GPL-3.0); the names in comments are KeyV2's.
Every key is a body and a legend that fill each other exactly, for two colours. Sizes in mm.
"""
import sys
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parent.parent / "stl"
FIT = 0.0                             # extra room in the + hole ($stem_inner_slop; KeyV2's 0.2 was far too loose in PETG)

UNIT, BOTTOM = 19.05, 18.16           # $unit, $bottom_key_height
TOP_LESS_W, TOP_LESS_H = 6.31, 3.52   # how much smaller the top is: $width_difference, $height_difference
DEPTH, TILT, BACK = 7.35, 11.5, 2.0   # $total_depth, $top_tilt, $top_skew: the top leans and sits back a little
DISH = 0.65                           # $dish_depth, across the width
CORNER, WALLS, KEYTOP = 1.0, 3.0, 1.0 # side edges; both walls together; thickness over the hollow
STEM_D, CROSS_DEEP = 5.5, 4.0         # round stem, depth of the + hole
ROOF = CROSS_DEEP + (DEPTH - CROSS_DEEP) / 4   # solid above this: a flat ceiling the printer can bridge

ICON = """
###############
#......#......#
#.######...##.#
#.#.........#.#
#.#.........#.#
#.#.........#.#
#.#.........#.#
###.........#.#
#.#.........#.#
#.#.........#.#
#.#.........#.#
#.#.........#.#
#.###########.#
#......#......#
########.######
""".split()

WORDMARK = """
.................###.............................................................
..#####......###########......#######....#######....#######....#...#......#...#..
.#######....#############....########...########...########...##...##....##...##.
###...###..###...###...###..###...###..###...###..###...###..###...###..###...###
###...###..###...###...###..###...###..###...###..###...###..###...###..###...###
###...###..###...###...###..###...###..###...###..###...##...###...###..###...###
###...###..###...###...###..###...###..###...###..###...#....###...###..###...###
###...###..###...###...###..###...###..###...###..###........###...###..###...###
###...###..###...###...###.##########.#########...###.......###########.#########
###...###..###...###...###.##########.########....###......###########..#########
###...###..###...###...###..###...###..###........###........###...###........###
###...###..###...###...###..###...###.##########..###...#....###...###...##...###
###...###..###...###...###..###...###.##########..###...##...###...###..###...###
###...###..###...###...###..###...###..###...###..###...###..###...###..###...###
###...###..###...###...###..###...###..###...###..###...###..###...###..###...###
.#######....##...###...##...###...##...###...###..########...###...##....#######.
..#####......#...###...#....###...#....###...###..#######....###...#......#####..
.......................................###...##..................................
.......................................###...#...................................
""".split()


DIGITS = (".#. ##. .#. .#. ###", "### ..# ### #.. ###", "### ..# .## ..# ###", "#.# #.# ### ..# ..#",
          "### #.. ### ..# ###", "### #.. ### #.# ###", "### ..# .#. .#. .#.")


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


class Key:
    """A key of `units` width, standing as it does on the keyboard: open side at z 0, +y away from you."""

    def __init__(self, units, stems=(0.0,), dish=True):
        self.w, self.h, self.stems, self.dish = BOTTOM + UNIT * (units - 1), BOTTOM, stems, dish
        self.tw, self.th = self.w - TOP_LESS_W, self.h - TOP_LESS_H

    def top(self, drop=0.0):
        return cq.Location(cq.Vector(0, BACK, DEPTH - drop)) * cq.Location(cq.Vector(), cq.Vector(1, 0, 0), -TILT)

    def hull(self, less=0.0, drop=0.0, below=0.0):
        bottom = cq.Workplane().rect(self.w - less, self.h - less).val().moved(cq.Location(cq.Vector(0, 0, -below)))
        top = cq.Workplane().rect(self.tw - less, self.th - less).val().moved(self.top(drop))
        solid = cq.Workplane(obj=cq.Solid.makeLoft([bottom, top], True))
        sides = [e for e in solid.edges().vals() if abs(e.startPoint().z - e.endPoint().z) > 1]
        return cq.Workplane(obj=solid.val().fillet(CORNER, sides))

    def scoop(self, deeper=0.0):
        r, long = (self.tw ** 2 + 4 * DISH ** 2) / (8 * DISH), self.th + 20
        return cq.Workplane(obj=cq.Solid.makeCylinder(r + deeper, long, cq.Vector(0, -long / 2, r - DISH), cq.Vector(0, 1, 0)).moved(self.top()))

    def legend(self, rows, cell, deep):
        """The picture as a block through the top, one box per run of filled cells."""
        w, h, runs = len(rows[0]) * cell, len(rows) * cell, []
        for r, row in enumerate(rows):
            c = 0
            while c < len(row):
                start = c
                while c < len(row) and row[c] == "#":
                    c += 1
                if c > start:
                    y = h / 2 - r * cell
                    runs.append(box(start * cell - w / 2, c * cell - w / 2, y - cell, y, -deep, 3))
                c += 1
        block = runs[0]
        for run in runs[1:]:
            block = block.union(run)
        return cq.Workplane(obj=block.clean().val().moved(self.top()))


def cross(fit, deep=CROSS_DEEP):
    a, b, c, d = 4.03 + fit, 1.25 + fit / 3, 1.15 + fit / 3, 4.23 + fit / 3      # cherry_cross()
    return box(-a / 2, a / 2, -b / 2, b / 2, -1, deep).union(box(-c / 2, c / 2, -d / 2, d / 2, -1, deep))


def ribs(reach, fit):
    """Thin ribs on the plate that keep a lone stem from being knocked over. Snip them off after printing."""
    return box(-reach, reach, -.4, .4, 0, .8).union(box(-.4, .4, -reach, reach, 0, .8)).cut(cross(fit, 2))


def super_key(fit=FIT):
    """Printed as it stands, open side down."""
    k = Key(1.25)
    inside = k.hull(drop=DISH)
    cap = k.hull().cut(k.scoop()).cut(k.hull(less=WALLS, drop=KEYTOP + DISH, below=1))
    rise = ROOF - CROSS_DEEP
    cone = cq.Workplane(obj=cq.Solid.makeCone(STEM_D / 2, STEM_D / 2 + rise + .01, rise + .01, cq.Vector(0, 0, CROSS_DEEP)))
    stem = cq.Workplane().circle(STEM_D / 2).extrude(DEPTH).cut(cross(fit)).intersect(inside)
    roof = inside.cut(k.scoop()).intersect(box(-30, 30, -30, 30, ROOF, 20))
    whole = cap.union(stem).union(ribs(15, fit).intersect(k.hull())).union(roof).union(cone.intersect(inside.cut(k.scoop())))
    icon = whole.intersect(k.legend(ICON, 12 / len(ICON), 3)).intersect(k.scoop(.8).cut(k.scoop()))      # 0.8 deep, follows the dish
    return whole.cut(icon), icon


def space_bar(fit=FIT):
    """Printed top down, so the top is flat and the wordmark is the first layers."""
    k = Key(6.25, stems=(-50.0, 0.0, 50.0))
    whole = k.hull().cut(k.hull(less=WALLS, below=1).intersect(box(-80, 80, -20, 20, -2, ROOF)))
    for x in k.stems:
        stem = cq.Workplane().circle(STEM_D / 2).extrude(ROOF + .5).cut(cross(fit)).translate((x, 0, 0))
        whole = whole.union(stem.intersect(k.hull()))
    mark = whole.intersect(k.legend(WORDMARK, .6, .48))
    turn = cq.Location(cq.Vector(), cq.Vector(1, 0, 0), 180) * k.top().inverse
    return tuple(cq.Workplane(obj=p.val().moved(turn)) for p in (whole.cut(mark), mark))


def fit_test():
    """Seven bare stems, number 1 the tightest: which one grips your switch?"""
    posts = []
    for i, fit in enumerate((-.20, -.15, -.10, -.05, 0, .05, .10)):
        r, flare = STEM_D / 2, CROSS_DEEP + 4.5 - STEM_D / 2
        p = cq.Workplane().circle(r).extrude(CROSS_DEEP)
        p = p.union(cq.Workplane(obj=cq.Solid.makeCone(r, 4.5, flare - CROSS_DEEP, cq.Vector(0, 0, CROSS_DEEP))))
        p = p.union(cq.Workplane().workplane(offset=flare).circle(4.5).extrude(1.2)).union(ribs(5, fit)).cut(cross(fit))
        for k, on in enumerate(DIGITS[i].replace(" ", "")):
            if on == "#":
                x, y = (k % 3 - 1.5) * 1.1, (2.5 - k // 3) * 1.1
                p = p.cut(box(x, x + 1.1, y - 1.1, y, flare + .6, flare + 2))
        posts.append(p.translate(((i - 3) * 12, 0, 0)).val())
    return cq.Workplane(obj=cq.Compound.makeCompound(posts))


def save(name, part):
    cq.exporters.export(part, str(OUT / f"{name}.stl"), tolerance=.005, angularTolerance=.05)
    print(f"{name}: {part.val().Volume():.1f} mm3")


if __name__ == "__main__":
    fit = float(sys.argv[1]) if len(sys.argv) > 1 else FIT
    OUT.mkdir(exist_ok=True)
    for name, parts in (("super-key", super_key(fit)), ("space-bar", space_bar(fit))):
        save(f"{name}-body", parts[0])
        save(f"{name}-legend", parts[1])
    save("fit-test", fit_test())
