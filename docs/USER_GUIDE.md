# SecureShield User Guide

Open the application at `http://127.0.0.1:5000`.

- Use the Classical Cryptography page to select one of the 15 algorithms, enter its key or matrix, and run encryption or decryption.
- Generate an AES key from `/api/symmetric/generate-key` and use it with AES-256-GCM for authenticated encryption.
- Hash text from the Hashing Laboratory.
- Password analysis is performed locally in the browser-facing API flow and passwords are not stored.
- File encryption generates an AES-256-GCM key, wraps it with RSA-OAEP, and never persists the file or private key.
- AI endpoints use trained TF-IDF and Logistic Regression models and report measured test metrics.
