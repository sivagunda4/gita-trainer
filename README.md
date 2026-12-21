# gita-sloka-trainer

Multi-chapter Bhagavad Gītā Sloka Assembly Trainer (తెలుగు & English IAST) with synchronized teacher recordings.

## Repository Structure

```text
gita-sloka-trainer/
├── index.html          # Main chapter launcher (embed THIS URL once in Google Sites)
├── ch05/
│   ├── index.html      # Lightweight Chapter 5 trainer (~85 KB)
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
git commit -m "Initial commit: Chapter 5 Sloka Assembly Trainer"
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

## Keep Your Google Site URL Static Forever

Embed the launcher URL (`https://<your-username>.github.io/gita-sloka-trainer/`) once in your Google Site using **Insert → Embed → By URL** (or **Pages → New → Full page embed**). Whenever you add `ch06/`, `ch07/`, etc. and update the card link in `index.html`, your Google Site URL stays completely unchanged and new chapters appear automatically.
