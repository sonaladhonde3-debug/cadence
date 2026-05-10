# Cadence | Premium Portfolio Platform

![License: MIT](https://img.shields.io/badge/License-MIT-gold.svg)
![Python: 3.10+](https://img.shields.io/badge/Python-3.10+-darkgreen.svg)
![Flask: 2.3+](https://img.shields.io/badge/Flask-2.3+-blue.svg)
![Aesthetics: Premium](https://img.shields.io/badge/Aesthetics-Premium-gold.svg)

Cadence is a high-performance, aesthetically-driven personal portfolio platform. It combines a robust Flask-based microservices architecture with a premium frontend experience featuring parallax effects, micro-animations, and secure authentication flows.

---

## 🏗 Architecture & Design Patterns

The project follows a **Monolithic Service Pattern** where the Flask backend handles both API orchestration and static file delivery.

- **Backend**: Python/Flask with asynchronous capability for email dispatching.
- **Frontend**: Vanilla JavaScript (ES6+) and CSS3 with a "Premium Minimalist" design system.
- **Security**: 
  - Password Hashing: PBKDF2 with SHA-256 (via Werkzeug).
  - Bot Protection: Google reCAPTCHA v2 Integration.
  - Verification: Token-based email verification and password reset flows.
- **Data Persistence**: JSON-based flat-file storage for lightweight, portable user management.

---

## 🚀 Key Features

- **🔐 Secure Authentication**: Full signup/login lifecycle with email normalization and domain deliverability checks.
- **📧 Automated Communication**: Integrated SMTP logic for password resets and account verification.
- **✨ Premium UI/UX**:
  - Parallax Hero sections with high-resolution assets.
  - Micro-interactions for button states and form feedback.
  - Dynamic content loading and state-aware navigation.
- **🛡 Anti-Abuse**: Server-side reCAPTCHA validation to prevent automated account creation.

---

## 🛠 Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python, Flask, Flask-CORS |
| **Frontend** | HTML5, CSS3 (Vanilla), JavaScript (ES6+) |
| **Security** | Werkzeug Security, Google reCAPTCHA v2 |
| **Communication** | SMTP (SSL/TLS), EmailMessage API |
| **Validation** | Email-Validator (MX record checks) |

---

## 🏁 Getting Started

### Prerequisites

- Python 3.10 or higher
- Virtual Environment tool (`venv`)

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/cadence.git
   cd cadence
   ```

2. **Set up the Virtual Environment**:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate  # Windows
   source .venv/bin/activate  # macOS/Linux
   ```

3. **Install Dependencies**:
   ```bash
   pip install flask flask-cors requests email-validator
   ```

### Configuration

Create a `.env` file in the root directory (optional, defaults are in `app.py`):
```env
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-app-password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=465
```

### Running the Application

```bash
python src/app.py
```
The application will be accessible at `http://127.0.0.1:5000`.

---

## 📂 Directory Structure

```text
.
├── .venv/               # Python Virtual Environment
├── src/                 # Primary Source Directory
│   ├── app.py           # Flask Backend & API Logic
│   ├── index.html       # Homepage / Hero Section
│   ├── login.html       # Authentication Interface
│   ├── signup.html      # Registration Interface
│   ├── script.js        # Frontend Logic & API Integration
│   ├── users.json       # User Database (JSON)
│   └── [assets]         # Images and Static Media
├── requirements.txt     # Dependency Specification
└── README.md            # Project Documentation
```

---

## ⚖️ License

Distributed under the MIT License. See `LICENSE` for more information.

---

<p align="center">
  Developed with ❤️ by the Cadence Team
</p>
