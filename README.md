# SecureShield

SecureShield is a Flask-based cryptography and AI security learning platform. It provides a bilingual web interface (English and Arabic) and a REST API for classical and modern cryptography, hashing, digital signatures, file protection, password analysis, and suspicious URL/message detection.

## Features

- 15 classical cryptography algorithms across substitution and transposition ciphers
- AES-128, AES-192, AES-256, and ChaCha20 symmetric operations
- RSA-OAEP encryption and X25519 key exchange
- Ed25519, ECDSA, and RSA-PSS digital signatures
- MD5, SHA-1, SHA-2, SHA-3, and BLAKE hashing
- AES-256-GCM file encryption with RSA-OAEP key wrapping
- Password strength and estimated entropy analysis
- TF-IDF and logistic-regression phishing/message classification
- SQLite-backed operation statistics and activity history

## Technology Stack

- **Backend:** Python, Flask
- **Cryptography:** `cryptography`, PyCryptodome
- **AI:** scikit-learn, pandas, NumPy
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Testing:** pytest

## Requirements

- Python 3.10 or newer
- pip
- A modern web browser

## Installation

```powershell
cd "D:\Courses\Computer Security And Cryptograph Project\SecureShield – Advanced Cryptography & AI Security Platform"

py -m venv .venv
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation scripts, use:

```powershell
.venv\Scripts\activate.bat
```

## Running the Application

```powershell
python app.py
```

Open `http://127.0.0.1:5000` in a browser.

The Flask server listens on `0.0.0.0:5000` with debug mode enabled when started directly.

## Running Tests

```powershell
pytest
```

Tests cover classical cipher round trips, AES-GCM integrity, hashing, signatures, password analysis, and AI endpoints.

## Project Structure

```text
.
├── app.py                  # Flask application and route registration
├── config.py               # Database and frontend configuration
├── requirements.txt        # Python dependencies
├── backend/
│   ├── crypto/
│   │   └── classical/      # Classical cipher implementations
│   ├── database/           # SQLite initialization and connection helper
│   └── routes/             # API blueprints
├── frontend/
│   ├── css/                # Interface styles
│   ├── js/                 # Client-side interface and API calls
│   └── index.html          # Web application entry point
├── docs/
│   └── USER_GUIDE.md       # Basic user instructions
└── tests/                  # pytest test suite
```

## Main API Areas

| Area | Example endpoints |
|---|---|
| Dashboard | `GET /api/dashboard/stats`, `GET /api/dashboard/history` |
| Classical | `GET /api/classical/algorithms`, `POST /api/classical/<algorithm>/<operation>` |
| Symmetric | `POST /api/symmetric/generate-key`, `POST /api/symmetric/<algorithm>/<operation>` |
| RSA/X25519 | `POST /api/asymmetric/rsa/generate`, `POST /api/asymmetric/rsa/<operation>`, `POST /api/asymmetric/x25519/exchange` |
| Hashing | `GET /api/hashing/algorithms`, `POST /api/hashing/<algorithm>`, `POST /api/hashing/compare` |
| Signatures | `POST /api/signatures/generate-key`, `POST /api/signatures/<algorithm>/<operation>` |
| Files | `POST /api/files/encrypt`, `POST /api/files/decrypt`, `POST /api/files/hash` |
| AI security | `POST /api/ai/phishing`, `POST /api/ai/message`, `POST /api/ai/password` |

The SQLite database is stored at `secureshield.db` in the project root and is initialized automatically on application startup.

## Security Notice

SecureShield is designed for education and demonstration. The AI models use small built-in training datasets, and their classifications should not replace professional anti-phishing or threat-detection systems.

Do not use built-in or generated keys for sensitive production data unless they are managed, stored, and validated according to a production-grade key-management policy.
