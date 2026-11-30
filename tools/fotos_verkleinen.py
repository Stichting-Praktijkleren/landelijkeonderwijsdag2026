"""
Verkleint de originele foto's voor de fotogalerij.

Gebruik (vanuit de hoofdmap), met de map waarin de originele JPG's staan:
    python tools/fotos_verkleinen.py "C:/pad/naar/map-met-originelen"

Resultaat
  - assets/img/fotos/NNNNN.jpg          lange zijde 1800 px (downloaden, grote weergave, LinkedIn-voorvertoning)
  - assets/img/fotos/thumbs/NNNNN.webp  lange zijde 640 px (raster)
  - tools/fotos.json                    lijst met nr, w, h en alt per foto. Bestaande foto's en beschrijvingen blijven
                                        staan; nieuwe foto's komen erbij met een lege alt (op nr gesorteerd)

NNNNN zijn de laatste vijf cijfers van een DSC-bestandsnaam (DSC05190.jpg wordt 05190); andere bestanden behouden hun
naam in kleine letters (C2298T01.jpg wordt c2298t01). Foto's die al in de galerij staan worden overgeslagen
(gebruik --opnieuw om ze te vervangen) en foto's in UITGESLOTEN worden nooit (opnieuw) toegevoegd.
Vul daarna de alt-teksten in (korte beschrijving voor slechtzienden) en draai: python tools/maak_fotogalerij.py
Vereist Pillow. Lees originelen van onbekende herkomst alleen met een Python die geen script uit die map laadt (python -I).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
UIT = ROOT / "assets" / "img" / "fotos"
JSON_UIT = ROOT / "tools" / "fotos.json"
# Foto's die op verzoek van een deelnemer niet getoond mogen worden
UITGESLOTEN = {"06514"}


def foto_nr(pad):
    stem = pad.stem
    return stem[-5:] if stem.upper().startswith("DSC") else stem.lower()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opnieuw = "--opnieuw" in sys.argv
    if len(args) != 1:
        sys.exit(__doc__)
    bron = Path(args[0])
    (UIT / "thumbs").mkdir(parents=True, exist_ok=True)
    bestaand = {}
    if JSON_UIT.exists():
        bestaand = {f["nr"]: f for f in json.loads(JSON_UIT.read_text(encoding="utf-8"))}
    lijst = dict(bestaand)
    nieuw = 0
    for pad in sorted(p for p in bron.iterdir() if p.suffix.lower() in (".jpg", ".jpeg")):
        nr = foto_nr(pad)
        if nr in UITGESLOTEN or (nr in bestaand and not opnieuw):
            continue
        im = ImageOps.exif_transpose(Image.open(pad)).convert("RGB")
        groot = im.copy()
        groot.thumbnail((1800, 1800), Image.LANCZOS)
        groot.save(UIT / f"{nr}.jpg", "JPEG", quality=82, optimize=True, progressive=True)
        klein = im.copy()
        klein.thumbnail((640, 640), Image.LANCZOS)
        klein.save(UIT / "thumbs" / f"{nr}.webp", "WEBP", quality=78)
        lijst[nr] = {"nr": nr, "w": groot.width, "h": groot.height, "alt": bestaand.get(nr, {}).get("alt", "")}
        nieuw += 1
    uit = [lijst[k] for k in sorted(lijst) if k not in UITGESLOTEN]
    JSON_UIT.write_text(json.dumps(uit, ensure_ascii=False, indent=1), encoding="utf-8")
    zonder = [f["nr"] for f in uit if not f["alt"]]
    print(f"{nieuw} foto's toegevoegd of vervangen, {len(uit)} in totaal. Zonder alt-tekst: {zonder or 'geen'}")


if __name__ == "__main__":
    main()
