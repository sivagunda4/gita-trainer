# gita-sloka-trainer

Multi-chapter Bhagavad Gītā Sloka Assembly Trainer (తెలుగు & English IAST) with synchronized teacher recordings and installable PWA (offline) support.

## Repository Structure

```text
gita-sloka-trainer/
├── index.html          # Main chapter launcher (embed THIS URL once in Google Sites)
├── manifest.json       # PWA manifest (name, theme, icons, standalone mode)
├── sw.js               # Offline service worker (caches pages + range-aware MP3 audio)
├── icons/              # App icons (192×192, 512×512, maskable, Apple touch icon)
├── ch05/
│   ├── index.html      # Lightweight Chapter 5 trainer
│   └── audio.mp3       # Compressed teacher recording (2.5 MB, 8:29)
├── ch06/               # Future chapter folder (drop index.html + audio.mp3 here)
│   ├── index.html
│   └── audio.mp3
└── README.md
```

## Push to GitHub

1. On GitHub, create a **public** repository named **`gita-sloka-trainer`**.
2. From inside this unzipped folder, run:

```bash
git init
git add .
git commit -m "Add Chapter 5 Sloka Assembly Trainer with PWA support"
git branch -M main
git remote add origin https://github.com/<your-username>/gita-sloka-trainer.git
git push -u origin main
```

*(Or drag and drop these files/folders directly via GitHub's **Add file → Upload files** page.)*

## Enable GitHub Pages (one-time setup)

1. Go to **Settings → Pages** in your repository.
2. Under **Build and deployment → Source**, select **Deploy from a branch**.
3. Choose branch **`main`** and folder **`/ (root)`**, then click **Save**.
4. After 1–2 minutes, your site will be live at:
   - Launcher (all chapters): `https://<your-username>.github.io/gita-sloka-trainer/`
   - Chapter 5 direct link: `https://<your-username>.github.io/gita-sloka-trainer/ch05/`

## Install as an App (PWA)

- **Android (Chrome/Edge):** Open your GitHub Pages URL and tap **Install App** (or browser menu **⋮ → Install app / Add to Home screen**).
- **iPhone / iPad (Safari):** Open your GitHub Pages URL, tap **Share**, then tap **Add to Home Screen**.
- **Offline audio:** After a chapter's audio has been played once online, `sw.js` caches it locally with byte-range seeking support so you can replay and practice offline.

## Adding Future Chapters

1. Add the new folder (e.g., `ch06/index.html` and `ch06/audio.mp3`).
2. Add a chapter card link in `index.html`.
3. Add `'./ch06/'` and `'./ch06/index.html'` to `PRECACHE_URLS` in `sw.js`, and bump `CACHE_NAME` (e.g., `gita-sloka-trainer-v2`).

## Keep Your Google Site URL Static Forever

Embed the launcher URL (`https://<your-username>.github.io/gita-sloka-trainer/`) once in your Google Site using **Insert → Embed → By URL** (or **Pages → New → Full page embed**). Whenever you add `ch06/`, `ch07/`, etc. and update the card link in `index.html`, your Google Site URL stays completely unchanged and new chapters appear automatically.
