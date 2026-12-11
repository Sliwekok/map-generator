# Core pack generator (basic, extended, Dungeon Depths, Wilds)

Source of the art in `assets/basic/`, `assets/extended/`, `assets/dungeon/`, `assets/wilds/` and `assets/woodland/`.
Every SVG there is drawn by these scripts (Python 3, standard library only), so colours, sizes and
details can be changed here and regenerated instead of edited by hand.

```
python scripts/core-pack/build.py            # everything
python scripts/core-pack/build.py p-pine d-  # only ids containing "p-pine" or "d-"
python scripts/core-pack/build.py "^w-"     # only ids starting with "w-" (the Woodland group)
npm run assets:check
```

- `nature.py` - tree, bush, grass tuft, pine, dead tree, mushrooms, log, boulders, cactus
- `terrain.py` - rock, pond, campfire, lava pool, river bend (chainable), crater, cliff edge
- `dungeon.py` - chest, pillar, stairs, altar, bones, portal (tintable), sarcophagus, spike trap, trapdoor
- `structures.py` - wall, door, house, bridge, tent, tower, well, fence, castle wall, ruins
- `furniture.py` - table, chair, bed, barrel, crate, bookshelf, throne, rug (tintable)
- `tokens.py` - hero / monster / dragon / skeleton / wizard / archer tokens, X marker, pin, danger, treasure, star, compass
- `newdungeon.py` - Dungeon Depths group (`d-` ids)
- `wilds.py` - Wilds group (`n-` ids)
- Woodland & Trails group (`w-` ids, 72 items): `wtrees.py` (tree colour/season variants, bare/dying/dead/burnt,
  ancient, sapling, conifers, palm, bushes, bramble, thicket, glowing mushrooms, flowers, tall grass, mud),
  `wstones.py` (boulders by rock type, rocks, outcrop, standing stone, stone circle, cairn, crystal rock, pebbles,
  scree, flat slab, stepping stones, dry-stone wall), `wpaths.py` (chainable dirt / cobblestone / flagstone / forest-trail
  paths), `wlib.py` (shared helpers). Path grid contract: straight 1x2 on x=50; bend 2x2 enters top at x=50 and
  leaves right at y=150; end 1x1 enters top at x=50; T and crossroads 3x3 meet edges at their midpoints. Stepping
  stones (1x2, stones every 50 units on x=50) and the wall (3x0.6, cut square) chain too.
- `clib.py` - shared helpers (tree crowns, conifers, grass, boulders, cut stone, water, coins);
  `lib.py` / `hlib.py` are copies of the hell-pack toolkit

Rules the build enforces:
- **basic / extended ids, sizes (`cells`), folders and tints never change** - maps store only the id. The
  build reads the existing `group.json` and fails if a redrawn item's `cells` or category folder differ.
- Tintable items must keep `currentColor`.
- No filters, `<style>`, scripts or external references; each SVG < 230 KB.

Textures (`grass`, `cobble`, `parchment`, `p-wood`, `p-water`, `p-sand`, `p-dungeon`, `p-snow`,
`p-lava-rock`, `n-meadow`, `n-moss`) come from `tools/texture-generator/core.py`:
`python tools/texture-generator/build.py basic extended wilds`, then copy `out/<group>/patterns/*.svg`
into `assets/<group>/patterns/`.

Conventions: top-down, 100 viewBox units per grid cell (viewBox ratio = `cells`), light from the
top-left, soft stacked-copy shadows. Each item is seeded from its id, so a rebuild is deterministic.
