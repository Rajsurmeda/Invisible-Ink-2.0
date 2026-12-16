# Invisible Ink 2.0 – AI-Powered Secure File Hiding and Steganography Detection System

An educational project that combines the **Information Security Lab** and **AI Lab** proposals
(Hyderabad Institute for Technology and Management Sciences).

* **Module A – Information Security:** encrypt text or real files with **AES-256-GCM** (key from your password via **Scrypt**)
  and hide them inside the pixels of a PNG image using **LSB steganography**. Recover them later with the password.
* **Module B – Artificial Intelligence:** a **Random Forest** and a **CNN** estimate whether an image is a *Cover Image*
  (original) or a *Stego Image* (modified by this project's LSB method).

Everything runs **locally**. No file, password or image is sent to any online service.

> **Honesty notes.** AI predictions are *estimates*, not guarantees. The detectors only know this project's LSB method.
> This ZIP contains **no dataset and no trained models** – you create them (Step 5–7 below), and every number shown in
> the app comes from your own real training and testing.

---

## 1. What is inside

```
INVISIBLE_INK_2.0/
├── app.py                  Streamlit entry point (navigation)
├── config.py               All settings (paths, limits, seeds)
├── static/fonts/           Bundled fonts (Sora, Plus Jakarta Sans, JetBrains Mono - open licence)
├── .streamlit/config.toml  Theme colours and server settings
├── requirements.txt        Python libraries
├── setup_windows.bat       One-click setup (creates .venv, installs libraries)
├── run_windows.bat         One-click start of the application
├── security/               MODULE A
│   ├── encryption.py       AES-256-GCM + Scrypt key derivation
│   ├── decryption.py       Decryption and password/tamper detection
│   ├── steganography.py    LSB embedding / extraction engine
│   ├── payload_format.py   Header format (magic "IINK", version, length, seed)
│   ├── file_handler.py     Packaging text/files (ZIP for several files) + SHA-256 inside
│   ├── integrity.py        SHA-256 helpers
│   ├── capacity.py         Image capacity calculator
│   └── errors.py           Friendly error messages
├── ai/                     MODULE B
│   ├── preprocessing.py    Image loading, CNN input building
│   ├── feature_extraction.py  ~100 statistical LSB features for Random Forest
│   ├── dataset.py          Dataset preparation, validation, leak-free 70/15/15 split
│   ├── train_random_forest.py, train_cnn.py
│   ├── prediction.py       Loads saved models and predicts
│   ├── evaluation.py       Metrics and Matplotlib charts
│   └── experiments.py      Payload-size experiments
├── interface/              Streamlit pages + theme.py (design system: colours, fonts, components)
├── scripts/                prepare_dataset.py, generate_stego_dataset.py (command-line tools)
├── tests/                  Automated tests (pytest)
├── dataset/ (cover, stego) Created/filled by you
├── models/ (random_forest, cnn)  Filled when you train
└── output/                 Experiment results (JSON)
```

## 2. How it works (short)

**Hiding:** message/files → package + SHA-256 → AES-256-GCM encryption (random salt + random nonce each time) →
17-byte header + encrypted bytes → written into the *least significant bit* of the R, G, B values of a PNG.
A 1-level change in a colour value (e.g. 200 → 201) is invisible to the eye.

**Revealing:** read header → check length against image size → read bits → AES-GCM verifies and decrypts.
A wrong password *or* any modification makes authentication fail, so the message is never shown.

**Detecting:** Random Forest uses statistics such as bit-ones ratio, neighbouring-pixel differences, pairs-of-values counts
and residual noise. The CNN reads a 128×128 window as 9 channels (pixels, residual, LSB planes). Images are **never
resized** before analysis because resizing would erase the LSB pattern.

## 3. Required software

* Windows 10/11
* **Python 3.10, 3.11 or 3.12** (3.12 recommended). *Python 3.13+ will not work because TensorFlow does not support it yet.*
* **Visual Studio Code** (optional but recommended)
* About 3 GB free disk space (TensorFlow is large) and an internet connection for the one-time install.

### Install Python
1. Download Python 3.12 from <https://www.python.org/downloads/windows/>.
2. In the installer **tick “Add python.exe to PATH”**, then click *Install Now*.
3. Check in PowerShell: `python --version` (should print 3.12.x).

## 4. Easiest setup (recommended)

1. Extract the ZIP (right-click → *Extract All*). Do not run it from inside the ZIP.
2. Double-click **`setup_windows.bat`** and wait until it says *Setup finished successfully*
   (several minutes the first time).
3. Double-click **`run_windows.bat`**. Your browser opens the app (usually <http://localhost:8501>).
   Keep the black window open while you use the app.

### Same thing manually in PowerShell
```powershell
cd C:\path\to\INVISIBLE_INK_2.0
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```
If PowerShell says *running scripts is disabled*, run once:
`Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` and try again.

### Open in VS Code
Start VS Code → *File → Open Folder…* → choose `INVISIBLE_INK_2.0`. Press `Ctrl+Shift+P` → *Python: Select Interpreter*
→ choose the one inside `.venv`. Open a terminal (menu *Terminal → New Terminal*) and run the commands above.

## 5. Using the Information Security features (works immediately, no dataset needed)

| Page | What to do |
|---|---|
| **Hide Message** | Upload a cover image (PNG recommended) → type the secret → enter + confirm a password (min. 8 characters) → check the capacity panel → **Encrypt and Hide** → **Download stego PNG**. |
| **Hide Files** | Same, but upload one or more files (PDF, DOCX, XLSX, TXT, JPG, PNG, ZIP, …). Several files are bundled into one ZIP before encryption. Max 20 MB of data; the image must have enough capacity. |
| **Reveal Hidden Data** | Upload the stego PNG → enter the password → **Extract and Decrypt** → read the message or download the files. The original and recovered SHA-256 are compared. |

Tips: bigger images hold more data (a 1000×1000 image holds about 375 KB). Send the PNG **as a file/document**; WhatsApp,
Instagram and screenshots re-compress images and destroy the hidden data.

## 6. Preparing the dataset (needed only for the AI part)

You need about **1,000 images that the team took or that have a licence allowing educational use**. The tool does not
download anything for you. Put the images in any folder, for example `C:\Users\you\Pictures\project_photos`.

**Option A – inside the app:** open **Model Training** → *Prepare dataset from my images* → enter the folder and a
source/licence note (e.g. “Photos taken by team members”) → **Add cover images** → **Generate stego images and metadata.csv**.

**Option B – PowerShell:**
```powershell
.\.venv\Scripts\Activate.ps1
python scripts\prepare_dataset.py --source "C:\Users\you\Pictures\project_photos" --source-note "Photos taken by team members" --limit 1000
python scripts\generate_stego_dataset.py
```
What happens: images are converted to lossless PNG (shorter side ≥ 128 px, longest side reduced to 512 px), duplicates are
skipped, and for every cover one stego image is created with random payloads of 10/25/50/75 % of the capacity.
`dataset/metadata.csv` records image ID, source image ID, label (0 = Cover, 1 = Stego), size, payload ratio,
embedding method and source/licence. The tool warns you if the dataset is small.

**No data leakage:** the split is 70/15/15 (train/validation/test) **grouped by source image**, so a cover and its stego
version are always in the same split. The seed is fixed (42) so results are reproducible.

## 7. Training the models

In the app: **Model Training** → **Train Random Forest** (a few minutes for 2,000 images) and **Train CNN**
(minutes to an hour on a CPU). Or in PowerShell:
```powershell
python -m ai.train_random_forest
python -m ai.train_cnn --epochs 15 --batch-size 32
```
Models are saved to `models\random_forest\` and `models\cnn\` together with `metrics.json`; a checksum is verified
before any model is loaded. A GPU is **not** required. The CNN streams images from disk, so memory use stays low.

Then use:
* **AI Steganography Detection** – upload any image, choose a model, see the predicted class and model score.
* **AI Analytics** – accuracy, precision, recall, F1, confusion matrix, training time, classification report, majority-class
  baseline and charts, all from the **test split** only.
* **Payload Experiments** – generates stego versions of the *test* covers at 10/25/50/75 % payload and shows how F1 and
  recall change for each model.

## 8. Automated tests
```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```
The tests cover encryption, wrong passwords, tampering, text/file/multi-file hiding, capacity limits, invalid images,
corrupted payloads, SHA-256 integrity, dataset validation, leak-free splits, Random Forest (synthetic data) and the CNN
pipeline. **Test images are synthetic; scores from tests are not research results.**

## 9. Common problems

| Problem | Solution |
|---|---|
| `Python was not found` / `python` not recognised | Reinstall Python and tick *Add python.exe to PATH*, or use `py -3.12`. |
| Setup says Python 3.13 is not supported | Install Python 3.12 (you can keep 3.13 installed too). |
| `pip install` fails on TensorFlow | Check Python is 3.10–3.12 and 64-bit; re-run `setup_windows.bat`. Without TensorFlow everything works except the CNN. |
| `ImportError: DLL load failed` when using TensorFlow | Install the *Microsoft Visual C++ Redistributable 2015–2022 (x64)* and restart. |
| Port already in use | `streamlit run app.py --server.port 8502` |
| “No Invisible Ink data was found” | Wrong image, or the image was resized/re-compressed/screenshotted. Use the original PNG file. |
| “Decryption failed” | Wrong password, or the image/data was modified. Passwords are case-sensitive. |
| “Data is too large for this image” | Use a bigger image or hide less data (see the capacity panel). |
| Training buttons are disabled | Prepare the dataset first (Step 6); fix the errors shown in red. |
| CNN stays at ~50 % | The dataset is too small or too few epochs. Use ≥ 1,000 covers and 15–30 epochs. Random Forest is usually the stronger model on small data – report whichever result you actually measure. |
| Very low detection on small payloads | Expected: a short text in a large image changes very few bits. See *Payload Experiments*. |

## 10. Security design summary

AES-256-GCM (authenticated) • Scrypt (N=2¹⁵, r=8, p=1) with a random 16-byte salt • fresh random 12-byte nonce per
encryption • header authenticated as associated data • passwords never stored • uploads kept only in memory (use *Clear
result*) • size limits (25 MB image, 10 M pixels, 20 MB data) • extraction never reads beyond the image • ZIP bomb and
path-traversal checks on recovered archives • no `pickle` of uploaded data; model files are loaded only from `models/`
after a SHA-256 check.

**Known limitations:** LSB hiding is fragile (lossless PNG only), the AI detectors are trained on this project's own
method only, and this is a university prototype that has not been security-audited.
