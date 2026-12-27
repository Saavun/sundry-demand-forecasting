"""Refit the model and write model.js for the browser demo."""
import json

from forecast import CATALOG, HERE, ITEMS, SAFETY, favorites, fit, load

history = load()
payload = {
    "favorites": [
        {"month": m, "top": [{"category": c, "label": l, "sold": n} for c, (l, n) in top.items()]}
        for m, top in favorites(history)
    ],
    "safety": SAFETY,
    "items": [{"id": k, "label": v[0], "shelf": v[1], "pack": v[2], "category": CATALOG[k][1]} for k, v in ITEMS.items()],
    "model": fit(history),
}
(HERE / "model.js").write_text("const DEMO = " + json.dumps(payload, indent=1) + ";\n")
print("wrote model.js")
