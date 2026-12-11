# Core pack generator (basic, extended, Dungeon Depths, Wilds)

Source of the art in `assets/basic/`, `assets/extended/`, `assets/dungeon/`, `assets/wilds/`, `assets/woodland/`, `assets/castle/`, `assets/underdark/` and `assets/city/`.
Every SVG there is drawn by these scripts (Python 3, standard library only), so colours, sizes and
details can be changed here and regenerated instead of edited by hand.

```
python scripts/core-pack/build.py            # everything
python scripts/core-pack/build.py p-pine d-  # only ids containing "p-pine" or "d-"
python scripts/core-pack/build.py "^w-"     # only ids starting with "w-" (the Woodland group)
python scripts/core-pack/build.py "^c-"     # only the Castle & Siege group
python scripts/core-pack/build.py "^u-"     # only the Underdark group
python scripts/core-pack/build.py "^r-"     # only the City Rooftops group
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
- Castle & Siege group (`c-` ids, 44 items): `kwalls.py` (curtain walls: stone / mossy / sandstone / breach, corner,
  palisade, wall stairs, gates closed / open / portcullis, gatehouse, drawbridge, round / roofed / square / wooden towers),
  `ksiege.py` (catapult, trebuchet, ballista, wrecked catapult, weapon / bow / bolt racks, arrow barrel, catapult shot,
  fire pots, siege ladder, spiked barricade, boiling-oil cauldron, training dummy, archery target), `kbits.py` (wall /
  standing torch, fire basket, lantern post; tintable banners, standard, bunting and pavilion), `kcaravan.py` (covered
  wagon, merchant wagon, hay cart, painted caravan), `klib.py` (shared helpers). Wall grid contract: walls are exactly
  1 cell thick with the OUTER side on the bottom edge; merlons follow a 50-unit rhythm anchored at x=0 (crenel centred on
  every multiple of 50), so 3x1 walls, 2x1 gates and the 1x1 corner chain in any order. The corner joins a wall coming
  from the left (outer side down) with one coming from the top (outer side right); rotate it for the other corners.
  The 3x3 towers and the 4x3 gatehouse take walls on their middle row. Engines and wagons face the top edge.
- Underdark group (`u-` ids): `ufungi.py` (zurkhwood single / young / grove, trillimac, barrelstalk, bluecaps, nightlight,
  glowcaps violet / amber / green, torchstalks, timmask, tongue of madness, puffballs, ripplebark, fire lichen, ormu moss,
  fungus ring, fungal carpet, tintable spore cloud), `ucrystals.py` (crystal clusters in five colours + tintable, large
  cluster, faerzress spire, geode, shards, crystal vein, crystal pool, tintable cut / rough gem, gem pile, gem chest,
  mithral vein, mine cart, chainable mine track straight / bend / buffer end), `uwebs.py` (corner web, orb web, web
  across a passage, silk ground sheet, funnel lair, cocoon, cocoons, egg sac), `ucave.py` (stalagmite(s), cave column,
  cave rocks, rimstone pools, chasm, fissure, rope bridge, bioluminescent pool, chainable glowing stream straight / bend,
  tintable faerzress, spider shrine, spider statue, tintable faerie-fire lantern), `ufauna.py` (giant spider, myconid,
  myconid sovereign, rothé, cave bats), `ulib.py` (shared helpers: mushroom cap, glowcaps, glow halos, crystal prisms,
  gem, silk / orb web, top-down spider figure). Mine track and stream follow the path grid contract above (straight 1x2
  on x=50, bend 2x2 top x=50 -> right y=150); the corner web is anchored in the top-left corner (rotate it for others).
  Textures `u-cave-stone`, `u-fungal-floor`, `u-webbed-stone`, `u-glow-water` come from `tools/texture-generator/underdark.py`
  (`python tools/texture-generator/build.py underdark`, then copy `out/underdark/patterns/*.svg` into `assets/underdark/patterns/`).
- City Rooftops group (`r-` ids, 22 items): `rcity.py` (chainable terraced houses: clay tiles, mossy tiles, slate with
  dormers, wood shingles, thatch, gable-front with hoist, caved-in; terrace corner; guildhall, courtyard house, chapel, domed
  temple, spire tower, tower house, mansard mansion, warehouse), `rland.py` (flat roof terrace, desert roof with dome and
  wind tower, alchemist's greenhouse, lean-to, small hipped cottage, burnt-out shell), `rlib.py` (roof machinery copied from
  the Tavern pack - roof planes in eave space, clay tiles / shakes / thatch - plus slate and fish-scale slate, copper standing
  seam, glazed tiles, lead rolls, hips, valleys, gutters, firewalls, parapets, dormers, skylights, n-gon spires, ribbed domes).
  Terrace grid contract: terraces are 2x3 and fill the full width; eaves at y=6 (back) and y=294 (front), ridge y=150
  (the gable-front one has its ridge on x=100); each side edge carries half of a stone party wall (x 0..5 and 195..200), so
  pieces chain left-right in any order and nothing is drawn past the side edges. The 3x3 corner continues a row arriving
  from the left and turns it down the right-hand street (eaves x=6 / 294, ridge x=150). Textures `r-roof-tiles`,
  `r-roof-slate`, `r-roof-fishscale`, `r-roof-shingles`, `r-roof-thatch`, `r-roof-copper`, `r-street-setts`, `r-plaza-flags`
  come from `tools/texture-generator/city.py` (`python tools/texture-generator/build.py city`, then copy
  `out/city/patterns/*.svg` into `assets/city/patterns/`); roof textures have the eave at the bottom of the tile.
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
