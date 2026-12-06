import json
import os

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif")

CITY_NAMES = {
    "Cote_d'Azur": "Côte d'Azur",
    "Koln": "Köln",
    "Muenchen": "München",
    "Beijing": "Beijing 北京",
    "Shanghai": "Shanghai 上海",
    "HK": "Hong Kong 香港",
    "Wuhan": "Wuhan 武汉",
    "Rugen": "Rügen",
    "Sachsische_Schweiz": "Sächsische Schweiz",
    "Dusseldorf": "Düsseldorf",
    "NYC": "New York City",
    "LA": "Los Angeles",
    "Zurich": "Zürich",
    "Fort_Lauderdale": "Fort Lauderdale, FL",
    "Williamsburg": "Williamsburg, VA",
    "Madison": "Madison, WI",
    "Nuremberg": "Nürnberg"
}

SUBFOLDER_SECTIONS = [
    ("camera", "From Canon EOS R10"),
    ("iphone_7", "From iPhone 7"),
    ("iphone_13", "From iPhone 13"),
    ("iphone_16", "From iPhone 16 Pro"),
]

VALID_SUBFOLDERS = {key for key, _ in SUBFOLDER_SECTIONS if key != "camera"}

def collect_images(folder_path: str):
    return [
        f"{folder_path}/{f}".replace(os.sep, "/")
        for f in sorted(os.listdir(folder_path))
        if not f.startswith(".")
        and os.path.isfile(os.path.join(folder_path, f))
        and f.lower().endswith(IMAGE_EXTS)
    ]

albums = {}

for entry in sorted(os.listdir(".")):
    if not os.path.isdir(entry) or entry.startswith("."):
        continue

    display_name = CITY_NAMES.get(entry, entry)
    buckets = {
        "camera": collect_images(entry),
        "iphone_7": [],
        "iphone_13": [],
        "iphone_16": [],
    }

    for sub in sorted(os.listdir(entry)):
        sub_path = os.path.join(entry, sub)
        if os.path.isdir(sub_path) and not sub.startswith(".") and sub in VALID_SUBFOLDERS:
            buckets[sub].extend(collect_images(sub_path))

    if any(buckets.values()):
        albums[entry] = {
            "label": display_name,
            "sections": [
                {"caption": caption, "photos": buckets[key]}
                for key, caption in SUBFOLDER_SECTIONS
                if buckets[key]
            ],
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
      padding: 0 16px 32px;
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
      margin: 0 -16px 24px;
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
    .source-caption {{
      text-align: center;
      font-size: 1.1rem;
      font-weight: 600;
      letter-spacing: 0.03em;
      color: #b5b5b5;
      margin: 28px 0 16px;
    }}
    .source-caption:first-child {{
      margin-top: 4px;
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
    <select class="album-select" id="album-select" aria-label="Choose city"></select>
  </header>

  <main id="gallery"></main>

  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="Full screen photo">
    <img id="lightbox-img" src="" alt="" />
  </div>

  <script>
    const albums = {json.dumps(albums, indent=2)};
    const selectEl = document.getElementById("album-select");
    const gallery = document.getElementById("gallery");
    const lightbox = document.getElementById("lightbox");
    const lightboxImg = document.getElementById("lightbox-img");
    const cityKeys = Object.keys(albums);

    cityKeys.forEach(city => {{
      const option = document.createElement("option");
      option.value = city;
      option.textContent = albums[city].label;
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

    function appendSection(captionText, photos) {{
      if (!photos || photos.length === 0) return;

      const caption = document.createElement("div");
      caption.className = "source-caption";
      caption.textContent = captionText;
      gallery.appendChild(caption);

      const grid = document.createElement("div");
      grid.className = "grid";

      photos.forEach(src => {{
        const img = document.createElement("img");
        img.src = src;
        img.alt = src;
        img.loading = "lazy";
        img.addEventListener("click", () => openLightbox(src));
        grid.appendChild(img);
      }});

      gallery.appendChild(grid);
    }}

    function loadCity(city, scrollToTop = false) {{
      if (!albums[city]) return;
      const data = albums[city];
      document.title = `${{data.label}} — Photo Gallery`;
      selectEl.value = city;

      gallery.innerHTML = "";
      data.sections.forEach(sec => appendSection(sec.caption, sec.photos));

      history.replaceState(null, "", "#" + encodeURIComponent(city));
      if (scrollToTop) {{
        window.scrollTo({{ top: 0, behavior: "instant" }});
      }}
    }}

    selectEl.addEventListener("change", () => {{
      loadCity(selectEl.value, true);
    }});

    lightbox.addEventListener("click", closeLightbox);
    document.addEventListener("keydown", (e) => {{
      if (e.key === "Escape" && lightbox.classList.contains("open")) {{
        closeLightbox();
      }}
    }});

    const initial = decodeURIComponent(location.hash.slice(1));
    loadCity(albums[initial] ? initial : cityKeys[0], false);
  </script>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

for city, data in albums.items():
    summary = ", ".join(f"{s['caption'].replace('From ', '')}: {len(s['photos'])}" for s in data["sections"])
    print(f"{city} ({data['label']}): {summary}")
