import json
import os

LABELS = {
    "Barcelona": "Barcelona - iPhone 13",
    "Beijing": "Beijing - Canon EOS R10",
    "Berlin": "Berlin - Canon EOS R10",
    "Bologna": "Bologna - iPhone 13",
    "Chicago": "Chicago - iPhone 7",
    "Cleveland": "Cleveland, OH - iPhone 7",
    "Columbus": "Columbus, OH - iPhone 7",
    "Cote_d'Azur": "Côte d'Azur - Canon EOS R10",
    "Dresden": "Dresden - Canon EOS R10",
    "Dusseldorf": "Düsseldorf - Canon EOS R10",
    "Florence": "Firenze - iPhone 13",
    "Fort_Lauderdale": "Fort Lauderdale, FL - iPhone 7",
    "Garmisch": "Garmisch - Canon EOS R10",
    "Hannover": "Hannover - iPhone 13",
    "Helsinki": "Helsinki - iPhone 13",
    "HK": "Hong Kong - Canon EOS R10",
    "Houston": "Houston - iPhone 7",
    "Ingolstadt": "Ingolstadt - iPhone 13",
    "Karlovy Vary": "Karlovy Vary - Canon EOS R10",
    "Koln": "Köln - Canon EOS R10",
    "LA": "Los Angeles - iPhone 7",
    "Madison": "Madison, WI - iPhone 7",
    "Milan": "Milano - Canon EOS R10",
    "Muenchen": "München - Canon EOS R10",
    "Nuremberg": "Nürnberg - iPhone 13",
    "NYC": "New York City - iPhone 7",
    "Palermo": "Palermo - iPhone 13",
    "Pisa": "Pisa - iPhone 13",
    "Potsdam": "Potsdam - Canon EOS R10",
    "Poznan": "Poznan - Canon EOS R10",
    "Praha": "Praha - Canon EOS R10",
    "Praha_13": "Praha - iPhone 13",
    "Rugen": "Rügen - Canon EOS R10",
    "Sachsische_Schweiz": "Sächsische Schweiz - Canon EOS R10",
    "Shanghai": "Shanghai - iPhone 16 Pro",
    "Sicily": "Sicily - Canon EOS R10",
    "Sicily_13": "Sicily - iPhone 13",
    "Stuttgart": "Stuttgart - iPhone 13",
    "Tallinn": "Tallinn - iPhone 13",
    "Turin": "Torino - Canon EOS R10",
    "Venice": "Venezia - Canon EOS R10",
    "Verona": "Verona - Canon EOS R10",
    "Wernigerode": "Wernigerode - Canon EOS R10",
    "Wien": "Wien - Canon EOS R10",
    "Wien_13": "Wien - iPhone 13",
    "Williamsburg": "Williamsburg, VA - iPhone 7",
    "Wuhan": "Wuhan - Canon EOS R10",
    "Wuhan_7": "Wuhan - iPhone 7",
    "Zurich": "Zürich - iPhone 13"
}

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif")

albums = {}
for entry in sorted(os.listdir(".")):
    if os.path.isdir(entry) and not entry.startswith("."):
        files = [
            f"{entry}/{f}"
            for f in sorted(os.listdir(entry))
            if not f.startswith(".") and f.lower().endswith(IMAGE_EXTS)
        ]
        if files:
            albums[entry] = {
                "label": LABELS.get(entry, entry),
                "photos": files,
            }

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Photo Gallery</title>
  <style>
    body {{
      margin: 0;
      padding: 0 16px 24px;
      font-family: system-ui, sans-serif;
      background: #111;
      color: #eee;
    }}
    .sticky-header {{
      position: sticky;
      top: 0;
      z-index: 100;
      display: flex;
      align-items: center;
      justify-content: flex-start;
      padding: 14px 16px;
      margin: 0 -16px 20px;
      background: rgba(17, 17, 17, 0.92);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border-bottom: 1px solid #262626;
    }}
    .album-select {{
      background: #1e1e1e;
      color: #fff;
      border: 1px solid #383838;
      border-radius: 8px;
      padding: 8px 14px;
      font-size: 1.15rem;
      font-weight: 700;
      cursor: pointer;
      max-width: 100%;
    }}
    .album-select:focus {{
      outline: 2px solid #666;
      outline-offset: 2px;
    }}
    .grid {{
      column-width: 280px;
      column-gap: 16px;
    }}
    .grid img {{
      width: 100%;
      height: auto;
      border-radius: 8px;
      display: block;
      margin-bottom: 16px;
      break-inside: avoid;
      cursor: pointer;
    }}
    .lightbox {{
      display: none;
      position: fixed;
      inset: 0;
      z-index: 200;
      background: rgba(0, 0, 0, 0.95);
      align-items: center;
      justify-content: center;
      padding: 16px;
      cursor: zoom-out;
    }}
    .lightbox.open {{
      display: flex;
    }}
    .lightbox img {{
      max-width: 100%;
      max-height: 100%;
      width: auto;
      height: auto;
      object-fit: contain;
      border-radius: 6px;
      box-shadow: 0 12px 40px rgba(0, 0, 0, 0.6);
    }}
  </style>
</head>
<body>
  <header class="sticky-header">
    <select class="album-select" id="album-select" aria-label="Choose album"></select>
  </header>

  <div class="grid" id="gallery"></div>

  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="Full screen photo">
    <img id="lightbox-img" src="" alt="" />
  </div>

  <script>
    const albums = {json.dumps(albums, indent=2)};
    const selectEl = document.getElementById("album-select");
    const gallery = document.getElementById("gallery");
    const lightbox = document.getElementById("lightbox");
    const lightboxImg = document.getElementById("lightbox-img");
    const albumKeys = Object.keys(albums);

    albumKeys.forEach(key => {{
      const option = document.createElement("option");
      option.value = key;
      option.textContent = albums[key].label;
      selectEl.appendChild(option);
    }});

    function openLightbox(src) {{
      lightboxImg.src = src;
      lightboxImg.alt = src;
      lightbox.classList.add("open");
    }}

    function closeLightbox() {{
      lightbox.classList.remove("open");
      lightboxImg.src = "";
    }}

    function loadAlbum(key, scrollToTop = false) {{
      if (!albums[key]) return;
      const {{ label, photos }} = albums[key];
      document.title = `${{label}} — Photo Gallery`;
      selectEl.value = key;

      gallery.innerHTML = "";
      photos.forEach(src => {{
        const img = document.createElement("img");
        img.src = src;
        img.alt = src;
        img.loading = "lazy";
        img.addEventListener("click", () => openLightbox(src));
        gallery.appendChild(img);
      }});

      history.replaceState(null, "", "#" + encodeURIComponent(key));
      if (scrollToTop) {{
        window.scrollTo({{ top: 0, behavior: "instant" }});
      }}
    }}

    selectEl.addEventListener("change", () => {{
      loadAlbum(selectEl.value, true);
    }});

    lightbox.addEventListener("click", closeLightbox);
    document.addEventListener("keydown", (e) => {{
      if (e.key === "Escape" && lightbox.classList.contains("open")) {{
        closeLightbox();
      }}
    }});

    const initial = decodeURIComponent(location.hash.slice(1));
    loadAlbum(albums[initial] ? initial : albumKeys[0], false);
  </script>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Updated index.html:", {k: len(v["photos"]) for k, v in albums.items()})