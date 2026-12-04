import json
import os

LABELS = {
    "Beijing": "Beijing - Canon EOS R10",
    "Berlin": "Berlin - Canon EOS R10",
    "Cleveland": "Cleveland - iPhone 13",
    "Columbus": "Columbus - iPhone 13",
    "Cote_d'Azur": "Côte d'Azur - Canon EOS R10",
    "Dresden": "Dresden - Canon EOS R10",
    "Dusseldorf": "Düsseldorf - Canon EOS R10",
    "Garmisch": "Garmisch - Canon EOS R10",
    "HK": "Hong Kong - Canon EOS R10",
    "Karlovy Vary": "Karlovy Vary - Canon EOS R10",
    "Koln": "Köln - Canon EOS R10",
    "LA": "Los Angeles - iPhone 13",
    "Milan": "Milan - Canon EOS R10",
    "Muenchen": "München - Canon EOS R10",
    "NYC": "New York City - iPhone 13",
    "Potsdam": "Potsdam - Canon EOS R10",
    "Poznan": "Poznan - Canon EOS R10",
    "Praha": "Praha - Canon EOS R10",
    "Rugen": "Rügen - Canon EOS R10",
    "Sachsische_Schweiz": "Sächsische Schweiz - Canon EOS R10",
    "Shanghai": "Shanghai - iPhone 16 Pro",
    "Sicily": "Sicily - Canon EOS R10",
    "Turin": "Turin - Canon EOS R10",
    "Venice": "Venice - Canon EOS R10",
    "Verona": "Verona - Canon EOS R10",
    "Wernigerode": "Wernigerode - Canon EOS R10",
    "Wien": "Wien - Canon EOS R10",
    "Wuhan": "Wuhan - Canon EOS R10",
    "Wuhan-13": "Wuhan - iPhone 13"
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
    }}
  </style>
</head>
<body>
  <header class="sticky-header">
    <select class="album-select" id="album-select" aria-label="Choose album"></select>
  </header>

  <div class="grid" id="gallery"></div>

  <script>
    const albums = {json.dumps(albums, indent=2)};
    const selectEl = document.getElementById("album-select");
    const gallery = document.getElementById("gallery");
    const albumKeys = Object.keys(albums);

    albumKeys.forEach(key => {{
      const option = document.createElement("option");
      option.value = key;
      option.textContent = albums[key].label;
      selectEl.appendChild(option);
    }});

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

    const initial = decodeURIComponent(location.hash.slice(1));
    loadAlbum(albums[initial] ? initial : albumKeys[0], false);
  </script>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Updated index.html:", {k: len(v["photos"]) for k, v in albums.items()})
