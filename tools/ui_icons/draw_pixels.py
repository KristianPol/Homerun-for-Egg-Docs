"""Draws the pixel pictures of the rare find popup as SVG: the half egg shell, and the dark and light flecks of the gem card."""
import math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))

def save(name, wide, high, cell, cells):
    rects = "".join(f'<rect x="{x*cell}" y="{y*cell}" width="{cell}" height="{cell}" fill="{c}"{o}/>' for (x, y), (c, o) in sorted(cells.items()))
    with open(os.path.join(HERE, name + ".svg"), "w", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide*cell} {high*cell}" shape-rendering="crispEdges">{rects}</svg>')

# The shell: whites and greys, the game lays the egg's colour over it.
W, H = 24, 15
random.seed(5)
rim = [1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 5, 4, 3, 2, 1, 2, 3, 4, 3, 2, 1, 2, 3, 2]
inside = set()
for x in range(1, W - 1):
    for y in range(H - 1):
        a, b = (x + .5 - W / 2) / (W / 2 - 1), (y - 3) / (H - 4.2)
        if y >= rim[x] and (y < 3 and abs(a) < 1 or a * a + max(b, 0) ** 2 * .98 < 1):
            inside.add((x, y))
cells = {}
for x, y in inside:
    down, side = y / H, x / W
    tone = "#ffffff" if side < .42 and down < .62 else "#dedede" if side < .72 and down < .8 else "#b4b4b4"
    if y - rim[x] < 1: tone = "#ffffff"
    elif random.random() < .16: tone = "#8f8f8f"
    cells[x, y] = (tone, "")
for x, y in inside:
    for n in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
        if n not in inside: cells[n] = ("#000000", "")
save("find_shell", W, H + 1, 20, cells)

# The flecks: clumps of a few pixels, like the grain of a ruby.
W, H = 85, 20
def flecks(name, clumps, most, seed):
    random.seed(seed)
    cells = {}
    for _ in range(clumps):
        x, y = random.randrange(W), random.randrange(H)
        for _ in range(random.randint(1, most)):
            if 0 <= x < W and 0 <= y < H:
                cells[x, y] = ("#ffffff", f' fill-opacity="{random.choice((1, .7, .45))}"')
            dx, dy = random.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            x, y = x + dx, y + dy
    save(name, W, H, 8, cells)
flecks("find_flecks_dark", 150, 6, 11)
flecks("find_flecks_light", 70, 3, 4)
