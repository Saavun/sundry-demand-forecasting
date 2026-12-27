"""Refit the model and write model.js for the browser demo."""
import json

from forecast import HERE, ITEMS, SAFETY, fit, load

payload = {
    "safety": SAFETY,
    "items": [{"id": k, "label": v[0], "shelf": v[1]} for k, v in ITEMS.items()],
    "model": fit(load()),
}
(HERE / "model.js").write_text("const DEMO = " + json.dumps(payload, indent=1) + ";\n")
print("wrote model.js")
