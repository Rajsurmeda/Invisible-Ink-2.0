<div align="center">

# 🕵️ Invisible Ink 2.0

### AI-Powered Secure File Hiding and Steganography Detection System

**Hide it. Lock it. Detect it.**

A local-first security application that combines password-based encryption, image steganography, and AI-based stego-image detection.

<p>
  <img src="https://img.shields.io/badge/Python-3.10--3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10 to 3.12">
  <img src="https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Security-AES--256--GCM-6C63FF?style=for-the-badge" alt="AES-256-GCM">
  <img src="https://img.shields.io/badge/AI-Random%20Forest%20%7C%20CNN-0A8F6A?style=for-the-badge" alt="AI models">
</p>

[Repository](https://github.com/Rajsurmeda/Invisible-Ink-2.0) · [Installation](#-installation) · [Features](#-features) · [How It Works](#-how-it-works)

</div>

---

## 📖 About the Project

**Invisible Ink 2.0** is an educational project combining the **Information Security Lab** and **AI Lab** proposals at Hyderabad Institute for Technology and Management Sciences (HITMS).

The application has two main modules:

| Module | Area | What it does |
|---|---|---|
| **Module A** | Information Security | Encrypts text or files with AES-256-GCM and hides the encrypted payload inside PNG image pixels using LSB steganography. |
| **Module B** | Artificial Intelligence | Uses Random Forest and CNN models to estimate whether an image is an original Cover Image or a Stego Image modified using this project's LSB method. |

Everything runs locally. The application does not send your images, files, or passwords to an online service.

> [!IMPORTANT]
> AI predictions are estimates, not guarantees. The detection models are designed for the LSB method implemented in this project; they are not universal steganalysis tools. The repository does not include a ready-made dataset or trained models. You prepare the dataset and train the models yourself.

## ✨ Features

### 🔐 Secure Message and File Hiding

- Encrypts messages and files using **AES-256-GCM** authenticated encryption.
- Derives encryption keys from user passwords using **Scrypt**.
- Hides encrypted payloads inside PNG images using **Least Significant Bit (LSB)** steganography.
- Supports recovering hidden content with the correct password.
- Supports one or multiple files; multiple files are packaged into a ZIP archive.
- Uses SHA-256 checks to help verify recovered file integrity.
- Checks image capacity and applies input-size limits.

### 🤖 AI Steganography Detection

- **Random Forest** classifier using statistical and LSB-related image features.
- **Convolutional Neural Network (CNN)** using image, residual, and LSB-plane information.
- Predicts one of two classes:
  - `Cover Image` — original image.
  - `Stego Image` — image modified by this project's LSB embedding method.
- Includes model training, evaluation, analytics, and payload experiments.

### 📊 Streamlit Interface

- Dashboard and project information pages.
- Separate workflows for hiding messages and files.
- Hidden-data reveal and decryption.
- AI detection and model training.
- Analytics and payload-size experiments.

## 🧰 Technology Stack

| Technology | Role |
|---|---|
| Python | Core application and processing |
| Streamlit | Interactive web interface |
| Cryptography | AES-256-GCM encryption and Scrypt key derivation |
| Pillow | Image loading and processing |
| NumPy | Numerical and array operations |
| scikit-learn | Random Forest model |
| TensorFlow / Keras | CNN model |
| pandas | Dataset and metadata processing |
| Matplotlib | Evaluation charts and visualizations |
| pytest | Automated testing |

## 🏗️ Project Structure

The following structure reflects the project files and modules documented in this repository:

```text
Invisible-Ink-2.0/
└── INVISIBLE_INK_2.0/
    ├── app.py
    ├── config.py
    ├── requirements.txt
    ├── pytest.ini
    ├── setup_windows.bat
    ├── run_windows.bat
    │
    ├── .streamlit/
    │   └── config.toml
    │
    ├── static/
    │   └── fonts/
    │
    ├── security/                     # Module A: Information Security
    │   ├── encryption.py
    │   ├── decryption.py
    │   ├── steganography.py
    │   ├── payload_format.py
    │   ├── file_handler.py
    │   ├── integrity.py
    │   ├── capacity.py
    │   └── errors.py
    │
    ├── ai/                           # Module B: Artificial Intelligence
    │   ├── preprocessing.py
    │   ├── feature_extraction.py
    │   ├── dataset.py
    │   ├── train_random_forest.py
    │   ├── train_cnn.py
    │   ├── prediction.py
    │   ├── evaluation.py
    │   └── experiments.py
    │
    ├── interface/                    # Streamlit pages and UI
    │   ├── about.py
    │   ├── analytics.py
    │   ├── dashboard.py
    │   ├── detection.py
    │   ├── experiments.py
    │   ├── hide.py
    │   ├── reveal.py
    │   ├── theme.py
    │   └── training.py
    │
    ├── scripts/
    │   ├── prepare_dataset.py
    │   └── generate_stego_dataset.py
    │
    ├── tests/
    │
    ├── dataset/                       # Created and populated locally
    │   ├── cover/
    │   ├── stego/
    │   ├── metadata.csv
    │   └── cover_register.csv
    │
    ├── models/                        # Generated after model training
    │   ├── random_forest/
    │   └── cnn/
    │
    └── output/
        └── payload_experiments.json
```

**Note:** `dataset/`, trained model files, and experiment output are generated locally. The `.gitignore` excludes generated datasets, model artifacts, caches, virtual environments, and sensitive environment files from Git commits.

## ⚙️ Installation

### Requirements

- Windows 10 or Windows 11
- Python **3.10, 3.11, or 3.12**
- Internet connection for installing dependencies
- Approximately 3 GB of free disk space for the dependencies, including TensorFlow
- Visual Studio Code (optional)

> [!WARNING]
> Use Python 3.10–3.12. The project's dependency notes state that Python 3.13+ is not supported by the TensorFlow version range used here.

### Option 1 — Windows Quick Setup

1. Clone or download the repository.
2. Open the `INVISIBLE_INK_2.0` project folder.
3. Double-click `setup_windows.bat`.
4. Wait for setup to finish successfully.
5. Double-click `run_windows.bat`.
6. Keep the terminal window open while using the application.

### Option 2 — Manual Setup

**1. Clone the repository**

```bash
git clone https://github.com/Rajsurmeda/Invisible-Ink-2.0.git
```

**2. Open the application directory**

```bash
cd Invisible-Ink-2.0/INVISIBLE_INK_2.0
```

**3. Create a virtual environment**

```bash
python -m venv .venv
```

**4. Activate it on Windows Command Prompt**

```cmd
.venv\Scripts\activate
```

For PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

**5. Upgrade pip and install dependencies**

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**6. Start the Streamlit application**

```bash
python -m streamlit run app.py
```

The application normally opens at:

```text
http://localhost:8501
```

If port 8501 is already in use:

```bash
python -m streamlit run app.py --server.port 8502
```

## 🚀 Using the Application

### Information Security Module

| Page | How to use it |
|---|---|
| **Hide Message** | Upload a cover image, enter a secret message, set and confirm a password, review capacity, then encrypt and hide the message. Download the resulting stego PNG. |
| **Hide Files** | Upload a cover image and one or more files, set a password, then encrypt and hide the file package. |
| **Reveal Hidden Data** | Upload the original stego PNG, enter the password, and extract and decrypt the hidden message or files. |

**Important:** Use PNG files and transfer the resulting image as a file/document. Messaging apps and social platforms may resize or recompress images, which can destroy the hidden LSB data.

### AI Module

The AI module requires you to prepare a dataset and train the models.

| Page | Purpose |
|---|---|
| **Model Training** | Prepare the image dataset and train the Random Forest and CNN models. |
| **AI Steganography Detection** | Upload an image and use an available trained model to estimate whether it is a Cover or Stego Image. |
| **AI Analytics** | Review model evaluation metrics, classification reports, confusion matrices, and charts. |
| **Payload Experiments** | Explore how different payload sizes affect detection performance. |

## 🧪 Preparing the AI Dataset

The AI module does not include a ready-made dataset. Prepare approximately **1,000 images** that your team owns or is licensed to use for educational purposes.

### Option A — Through the Application

1. Open **Model Training**.
2. Select **Prepare dataset from my images**.
3. Enter the source image folder.
4. Add a source/licence note.
5. Select **Add cover images**.
6. Generate stego images and metadata.

### Option B — Through the Command Line

```powershell
python scripts\prepare_dataset.py --source "C:\path\to\project_photos" --source-note "Photos taken by team members" --limit 1000

python scripts\generate_stego_dataset.py
```

The preparation process converts images to lossless PNG, skips duplicates, and generates stego samples using payload ratios of 10%, 25%, 50%, and 75%.

The metadata records image IDs, source IDs, labels, dimensions, payload ratios, embedding method, and source/licence information.

### Dataset Split

The project uses a **70% / 15% / 15%** train, validation, and test split. Images are grouped by their source image so that an original cover and its corresponding stego version remain in the same split.

The random seed is set to `42` for reproducibility.

## 🧠 Training the AI Models

Train the models from the application using **Model Training**, or run the commands below:

**Random Forest**

```bash
python -m ai.train_random_forest
```

**CNN**

```bash
python -m ai.train_cnn --epochs 15 --batch-size 32
```

Trained models and their evaluation metadata are saved under:

```text
models/
├── random_forest/
└── cnn/
```

A GPU is not required, although CNN training can take longer on a CPU.

## 🔬 How It Works

### 1. Hiding Data

```text
Message / Files
      │
      ▼
File Packaging + SHA-256
      │
      ▼
AES-256-GCM Encryption
      │
      ▼
Payload Header + Encrypted Data
      │
      ▼
LSB Embedding into PNG Pixels
      │
      ▼
Stego Image
```

The encrypted payload is embedded in the least significant bits of the red, green, and blue pixel values of a PNG image.

### 2. Revealing Data

```text
Stego PNG + Password
         │
         ▼
Read Payload Header
         │
         ▼
Extract Embedded Data
         │
         ▼
AES-GCM Authentication
         │
         ▼
Decrypt + Verify Integrity
         │
         ▼
Recovered Message / Files
```

A wrong password or modified authenticated data causes decryption/authentication to fail.

### 3. AI Detection

```text
Input Image
     │
     ├───────────────┐
     ▼               ▼
Random Forest       CNN
     │               │
     ▼               ▼
Statistical       Image / Residual /
LSB Features      LSB-plane Information
     │               │
     └───────┬───────┘
             ▼
     Cover / Stego Estimate
```

The Random Forest uses statistical image features. The CNN processes a 128×128 window represented using image, residual, and LSB-plane information.

## 🔒 Security Design

The project includes the following security measures:

- AES-256-GCM authenticated encryption.
- Password-based key derivation using Scrypt.
- Random 16-byte salt and fresh 12-byte nonce for encryption.
- Authentication of the payload header as associated data.
- Passwords are not stored by the application.
- Image and hidden-data size limits.
- ZIP extraction safeguards against oversized archives and path traversal.
- SHA-256 integrity checks.
- Model checksum verification before loading model files.

### Configured Limits

| Setting | Value |
|---|---:|
| Maximum image upload | 25 MB |
| Maximum image dimensions | 10 million pixels |
| Maximum hidden data | 20 MB |
| Maximum uncompressed archive size | 100 MB |
| Minimum password length | 8 characters |
| CNN input size | 128 × 128 |
| CNN training epochs | 15 |
| CNN batch size | 32 |

## 🧪 Running Tests

Run the automated test suite from the application directory:

```bash
python -m pytest -q
```

The tests cover encryption, incorrect passwords, tampering, text and file hiding, capacity limits, image validation, payload corruption, integrity checks, dataset validation, data splitting, and AI pipeline components.

Test results using synthetic images are not research performance results.

## 🛠️ Troubleshooting

| Problem | Suggested solution |
|---|---|
| `ModuleNotFoundError` | Activate the project's virtual environment and run `python -m pip install -r requirements.txt`. |
| `cryptography` is missing | Run `python -m pip install cryptography` in the same Python environment used to launch Streamlit. |
| Python version not supported | Install Python 3.10, 3.11, or 3.12 and select that interpreter. |
| TensorFlow installation fails | Check that Python is 64-bit and within the supported version range. |
| TensorFlow DLL error | Install the Microsoft Visual C++ Redistributable 2015–2022 (x64). |
| Port already in use | Run Streamlit with `--server.port 8502`. |
| Hidden data cannot be found | Use the original PNG; avoid resized, recompressed, or screenshotted images. |
| Decryption fails | Check the password and ensure the image has not been modified. |
| Dataset or model is missing | Prepare the dataset and train the required model first. |

## ⚠️ Limitations

- LSB steganography is fragile and is intended for lossless PNG workflows.
- Image resizing, recompression, or screenshots can destroy embedded data.
- AI detectors are trained for this project's own LSB method and may not detect other steganography techniques.
- AI predictions are estimates and depend on dataset quality and model evaluation.
- This is an educational university project and has not undergone a professional security audit.

## 🤝 Contributing

Contributions and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Run the available tests.
5. Submit a pull request with a clear description.

## 👨‍💻 Author

**Raj Surmeda**

AI/ML Student · AI Automation Engineer · Technology Enthusiast

- GitHub: [@Rajsurmeda](https://github.com/Rajsurmeda)
- Repository: [Invisible Ink 2.0](https://github.com/Rajsurmeda/Invisible-Ink-2.0)

## 📄 License

No license file was included in the supplied project files. Unless a license is added to the repository, all rights remain with the copyright holder.

---

<div align="center">

### Invisible Ink 2.0

**Making the Invisible Visible. Securing What Matters.**

If you find this project interesting, consider giving the repository a ⭐ on GitHub.

</div>
