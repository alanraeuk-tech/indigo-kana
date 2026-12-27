"""Put src/data.json into src/app.html and write site/index.html."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
html = (R / "src/app.html").read_text(encoding="utf-8")
data = (R / "src/data.json").read_text(encoding="utf-8")
assert html.count("/*DATA*/0") == 1
(R / "site/index.html").write_text(html.replace("/*DATA*/0", data), encoding="utf-8")
print("Wrote site/index.html")
