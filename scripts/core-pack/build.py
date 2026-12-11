"""Builds the core library art: redraws assets/basic + assets/extended (same ids, sizes and layers as
before, so existing maps keep working) and writes the Dungeon (d-) and Wilds (n-) groups.

usage: python scripts/core-pack/build.py [id-substring ...]
  Without arguments every registered item is rewritten. With arguments only matching ids are drawn
  ("^w-" matches ids that start with "w-", "^u-" the Underdark group)
  (group.json files are still rewritten from the full registry, so that is safe).
  CORE_MODULES=nature,dungeon limits which drawing modules are imported (then group.json is only
  updated for the groups that were drawn).
"""
import importlib
import json
import os
import re
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from reg import ASSETS  # noqa: E402

MODULES = os.environ.get("CORE_MODULES", "nature,terrain,dungeon,structures,furniture,tokens,newdungeon,wilds,wtrees,wstones,wpaths,kwalls,ksiege,kbits,kcaravan,ufungi,ucrystals,uwebs,ucave,ufauna,rcity,rland").split(",")
for _m in MODULES:
    importlib.import_module(_m.strip())

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.environ.get("CORE_OUT", os.path.join(REPO, "assets"))

# New groups (existing ones keep their own header from group.json)
NEW_GROUPS = {
    "dungeon": {
        "name": {"en": "Dungeon Depths", "pl": "Głębiny lochów"},
        "description": {"en": "Doors, portcullis, cells, traps, torches, statues, rubble, crypt and treasure for dungeon crawls",
                        "pl": "Drzwi, krata, cele, pułapki, pochodnie, posągi, gruz, krypta i skarby do lochów"},
        "access": "user",
        "order": 32,
    },
    "wilds": {
        "name": {"en": "Wilds", "pl": "Dzicz"},
        "description": {"en": "Oaks, birches, willows, bushes, flowers, reeds, stumps, mossy rocks and forest-floor details",
                        "pl": "Dęby, brzozy, wierzby, krzewy, kwiaty, trzciny, pniaki, omszałe skały i detale runa leśnego"},
        "access": "user",
        "order": 33,
    },
    "woodland": {
        "name": {"en": "Woodland & Trails", "pl": "Las i szlaki"},
        "description": {"en": "Tree variants (summer, autumn, blossom, fey, frost, bare, dying, dead, burnt, conifers), bushes, boulders and stones, "
                              "stone circle, ground cover and chainable dirt, cobblestone, flagstone and forest-trail paths",
                        "pl": "Warianty drzew (letnie, jesienne, kwitnące, fey, szronione, nagie, usychające, martwe, spalone, iglaste), krzewy, "
                              "głazy i kamienie, kamienny krąg, runo oraz łączone ścieżki: polne, brukowane, z płyt i leśne"},
        "access": "user",
        "order": 34,
    },
    "castle": {
        "name": {"en": "Castle & Siege", "pl": "Zamek i oblężenie"},
        "description": {"en": "Chainable curtain walls (stone, mossy, sandstone, breach, corner), palisade, towers, gates, gatehouse, drawbridge, "
                              "catapult, trebuchet, ballista, ammunition racks, torches, tintable banners and pavilion, wagons and caravans",
                        "pl": "Łączone mury obronne (kamienne, omszałe, z piaskowca, wyłom, narożnik), palisada, baszty, bramy, wieża bramna, "
                              "most zwodzony, katapulta, trebusz, balista, stojaki z amunicją, pochodnie, barwione sztandary i namiot, wozy i karawany"},
        "access": "user",
        "order": 36,
    },
    "underdark": {
        "name": {"en": "Underdark", "pl": "Podmrok"},
        "description": {"en": "Giant and glowing fungi (zurkhwood, trillimac, nightlight, bluecap...), crystals and geodes, tintable gems, "
                              "webs, cocoons and egg sacs, stalagmites, chasm and rope bridge, glowing pools and stream, mine tracks, "
                              "drow spider shrine, faerzress, giant spider, myconids, rothé and bats",
                        "pl": "Olbrzymie i świecące grzyby (zurkhwood, trillimak, nocne światło, niebieskołebki...), kryształy i geody, "
                              "barwione klejnoty, pajęczyny, kokony i jaja, stalagmity, przepaść i most linowy, świecące sadzawki i strumień, "
                              "tory kopalniane, kapliczka pajęczej bogini drowów, faerzress, olbrzymi pająk, mykonidy, rothé i nietoperze"},
        "access": "user",
        "order": 37,
    },
}
NEW_GROUPS["city"] = {
    "name": {"en": "City Rooftops", "pl": "Dachy miasta"},
    "description": {"en": "Chainable terraced roofs (clay tiles, mossy tiles, slate, shingles, thatch, gable-front, caved-in) with a block corner, "
                          "guildhall, courtyard house, chapel, domed temple, spire, mansard mansion, warehouse, flat roof terraces, desert roof, "
                          "greenhouse, tower house, cottage, lean-to and a burnt-out shell, plus roofing and street textures for the brush",
                    "pl": "Łączone dachy szeregowe (dachówka, omszała dachówka, łupek, gont, strzecha, szczytowy, zapadnięty) z narożnikiem pierzei, "
                          "ratusz cechowy, dom z dziedzińcem, kaplica, świątynia z kopułą, iglica, pałac z mansardą, magazyn, płaskie tarasy, "
                          "dach pustynny, oranżeria, dom wieżowy, chata, przybudówka i spalone mury, a także tekstury dachów i ulic do pędzla"},
    "access": "user",
    "order": 38,
}
TEXTURES = {
    "city": {"r-roof-tiles": {"en": "Roof: clay tiles", "pl": "Dach: dachówka"}, "r-roof-slate": {"en": "Roof: slate", "pl": "Dach: łupek"},
             "r-roof-fishscale": {"en": "Roof: fish-scale slate", "pl": "Dach: łuska"}, "r-roof-shingles": {"en": "Roof: wood shingles", "pl": "Dach: gont"},
             "r-roof-thatch": {"en": "Roof: thatch", "pl": "Dach: strzecha"}, "r-roof-copper": {"en": "Roof: copper", "pl": "Dach: miedź"},
             "r-street-setts": {"en": "Street setts", "pl": "Kostka brukowa"}, "r-plaza-flags": {"en": "Plaza flagstones", "pl": "Płyty rynku"}},
    "wilds": {"n-meadow": {"en": "Meadow", "pl": "Łąka"}, "n-moss": {"en": "Moss", "pl": "Mech"}},
    "underdark": {"u-cave-stone": {"en": "Cave stone", "pl": "Skała jaskini"}, "u-fungal-floor": {"en": "Fungal floor", "pl": "Grzybowe podłoże"},
                  "u-webbed-stone": {"en": "Webbed stone", "pl": "Skała w pajęczynach"},
                  "u-glow-water": {"en": "Glowing water", "pl": "Świecąca woda"}},
}

FORBIDDEN = [r"<!ENTITY|<!DOCTYPE", r"<(script|foreignObject|iframe|embed|object|audio|video|handler|listener|animate|set)\b",
             r"\son[a-z]+\s*=", r"javascript:|vbscript:", r"@import|expression\s*\(", r"url\(\s*(?!['\"]?#)", r"<style\b", r"<filter\b"]


def seed_of(i):
    return zlib.crc32(i.encode())


def write(p, text):
    # always UTF-8 + LF (Windows would otherwise write cp1250 and break Polish names)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def existing_files(gdir):
    out = {}
    for root, _, files in os.walk(gdir):
        for fn in files:
            if fn.endswith(".svg") and "patterns" not in os.path.relpath(root, gdir).split(os.sep):
                out[fn[:-4]] = os.path.relpath(os.path.join(root, fn), gdir).split(os.sep)[0]
    return out


def J(v):
    return json.dumps(v, ensure_ascii=False, separators=(", ", ": "))


def write_group(gname, header, assets, patterns):
    lines = ["{"]
    for k in ("name", "description", "access", "order", "hidden", "defaultCategory"):
        if k in header:
            lines.append(f'  "{k}": {J(header[k])},')
    lines.append('  "assets": {')
    items = list(assets.items())
    for i, (k, v) in enumerate(items):
        lines.append(f'    "{k}": {J(v)}' + ("," if i < len(items) - 1 else ""))
    lines.append("  }" + ("," if patterns else ""))
    if patterns:
        lines.append('  "patterns": {')
        pt = list(patterns.items())
        for i, (k, v) in enumerate(pt):
            lines.append(f'    "{k}": {J(v)}' + ("," if i < len(pt) - 1 else ""))
        lines.append("  }")
    lines.append("}")
    write(os.path.join(OUT, gname, "group.json"), "\n".join(lines) + "\n")


def main():
    only = sys.argv[1:]
    ids = [a["id"] for a in ASSETS]
    dup = {i for i in ids if ids.count(i) > 1}
    assert not dup, f"duplicate ids: {dup}"
    sizes = []
    by_group = {}
    for a in ASSETS:
        by_group.setdefault(a["group"], []).append(a)

    for gname, items in by_group.items():
        gdir = os.path.join(OUT, gname)
        gj_path = os.path.join(gdir, "group.json")
        old = json.load(open(gj_path, encoding="utf-8")) if os.path.exists(gj_path) else None
        have = existing_files(gdir) if os.path.isdir(gdir) else {}
        header = {k: v for k, v in (old or NEW_GROUPS[gname]).items() if k not in ("assets", "patterns")}
        old_assets = (old or {}).get("assets", {})
        reg = {a["id"]: a for a in items}
        manifest = {}
        # existing items first, in their old order, keeping their metadata (ids, sizes, layers, tints are permanent)
        for aid, meta in old_assets.items():
            m = dict(meta)
            if aid in reg:
                a = reg[aid]
                cells = list(a["cells"])
                assert list(meta.get("cells", [1, 1])) == cells, (aid, "cells changed", meta.get("cells"), cells)
                assert have.get(aid, a["category"]) == a["category"], (aid, "category folder changed", have.get(aid))
                for k, v in a["meta"].items():
                    if k == "tags" or k not in m:
                        m[k] = v
            manifest[aid] = m
        for a in items:
            if a["id"] in manifest:
                continue
            m = {"name": a["name"]}
            if list(a["cells"]) != [1, 1]:
                m["cells"] = list(a["cells"])
            m.update(a["meta"])
            manifest[a["id"]] = m
        patterns = (old or {}).get("patterns") or {k: {"name": v} for k, v in TEXTURES.get(gname, {}).items()}
        os.makedirs(gdir, exist_ok=True)
        write_group(gname, header, manifest, patterns)

        for a in items:
            if only and not any((a["id"].startswith(o[1:]) if o.startswith("^") else o in a["id"]) for o in only):
                continue
            svg = a["fn"](seed_of(a["id"]))
            for r in FORBIDDEN:
                assert not re.search(r, svg, re.I), (a["id"], r)
            tint = manifest[a["id"]].get("defaultTint")
            if tint:
                assert "currentColor" in svg, (a["id"], "tintable item lost currentColor")
            assert len(svg.encode()) < 230 * 1024, (a["id"], len(svg))
            d = os.path.join(gdir, a["category"])
            os.makedirs(d, exist_ok=True)
            write(os.path.join(d, a["id"] + ".svg"), svg)
            sizes.append((a["id"], len(svg)))

    total = sum(n for _, n in sizes)
    for i, n in sorted(sizes, key=lambda x: -x[1])[:10]:
        print(f"  {i:22s} {n / 1024:6.1f} KB")
    print(f"{len(sizes)} drawn, total {total / 1024:.0f} KB")


if __name__ == "__main__":
    main()
