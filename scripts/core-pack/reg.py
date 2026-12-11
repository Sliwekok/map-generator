"""Asset registry: every drawing function registers itself with its group and library metadata."""

ASSETS = []


def asset(aid, group, category, cells, en, pl, **meta):
    def deco(fn):
        ASSETS.append(dict(id=aid, group=group, category=category, cells=cells, name={"en": en, "pl": pl}, meta=meta, fn=fn))
        return fn
    return deco
