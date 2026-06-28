# gdrive-extractor

A CLI tool that recursively extracts file names, paths, and URLs from a publicly shared Google Drive folder (including all nested subfolders). Outputs CSV or JSON.

## Quickstart

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_ORG/gdrive-extractor
cd gdrive-extractor
```

### 2. Install dependencies

```bash
pip3 install -r requirements.txt
```

### 3. Get a Google API key

You need your own free API key — **do not share or reuse someone else's**, it's tied to their Google account and has usage limits.

1. Go to [console.cloud.google.com](https://console.cloud.google.com/)
2. Create a new project (any name)
3. Go to **APIs & Services → Enable APIs** → search and enable **Google Drive API**
4. Go to **APIs & Services → Credentials → + Create Credentials → API key**
5. Copy the key

### 4. Run it

```bash
python3 gdrive_extractor.py "https://drive.google.com/drive/folders/FOLDER_ID" \
  --api-key "YOUR_API_KEY" \
  --output results.csv
```

Results are saved to `results.csv` (or wherever you point `--output`).

---

## Usage

```bash
python3 gdrive_extractor.py <folder_url> [--api-key KEY] [--format csv|json] [--output FILE]
```

| Argument | Description |
|---|---|
| `folder_url` | Shared Drive folder URL or raw folder ID |
| `--api-key` | Your Google API key (or set `GOOGLE_API_KEY` env var) |
| `--format` | `csv` (default) or `json` |
| `--output` / `-o` | Output file path — defaults to stdout |

### Save to Desktop

```bash
python3 gdrive_extractor.py "FOLDER_URL" --api-key "YOUR_KEY" --output ~/Desktop/results.csv
```

### Set API key as environment variable (avoids typing it every time)

```bash
export GOOGLE_API_KEY="YOUR_KEY"
python3 gdrive_extractor.py "FOLDER_URL" --output results.csv
```

Add the `export` line to your `~/.zshrc` to make it permanent.

---

## Output columns (CSV)

| Column | Description |
|---|---|
| `name` | File name |
| `path` | Full path within the folder (e.g. `Subfolder/Nested/file.pdf`) |
| `url` | Google Drive link — opens the file in browser |

---

## Notes

- The folder must be **publicly shared** ("Anyone with the link can view")
- Google Docs, Sheets, Slides are included — their URL opens them in the browser
- Trashed files are excluded
- For very large folders (1000s of files) the script may take a minute — it handles pagination automatically
- Once you've extracted the URLs you need, you can delete your API key in Google Cloud Console under **APIs & Services → Credentials** — it can't be used after deletion
