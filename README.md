# GlucoFlow

A secure, gestational diabetes (GDM) focused blood glucose tracking web application.

---

**GlucoFlow** was designed specifically to help pregnant mothers record, track, and monitor their daily blood sugar levels. It monitors fasting glucose and post-meal readings across standard pregnancy-relevant phases (Breakfast, Lunch, Dinner - including food intake details, start times, and 1-hour post-prandial glucose levels). It highlights readings outside reference targets, plots monthly trend charts, supports multi-language localization, and exports logs to Excel spreadsheets for sharing with doctors.

---

## Key Features

- **🤰 Gestational-Diabetes-Optimized Logging**
  - Logs morning fasting glucose.
  - Logs meal details, start times, and 1-hour post-meal glucose levels (the standard GDM monitoring interval).
- **🎨 Target Range Visual Alerts**
  - Instantly color-codes values to show status:
    - **Fasting Glucose:** Target is $\le$ 5.1 mmol/L (92 mg/dL)
    - **Post-Meal (1-hour):** Target is $\le$ 7.8 mmol/L (140 mg/dL)
- **📈 Interactive SVG Trend Charts**
  - Renders monthly glucose trends dynamically via custom SVG, showing daily variations for all four measurement periods.
- **📥 Excel Exports**
  - Generates and downloads clean, clinical-ready monthly spreadsheets (`.xlsx`) using `openpyxl`, making it simple to print or share with obstetricians and endocrinologists.
- **🌐 Multi-Language Support**
  - Seamlessly switch between **English (EN)**, **Traditional Chinese (繁中)**, and **Vietnamese (VI)**.
- **🔒 Privacy & Security**
  - Data is stored locally in an SQLite database.
  - Multi-user authentication, secure password hashing, and CSRF protection are built in.

---

## Directory Structure

```text
GlucoFlow/
├── gluc_flow/                  # Core package
│   ├── auth.py                 # User authentication (Login, Register/Setup)
│   ├── web.py                  # Dashboard, SVG chart, and form routes
│   ├── db.py                   # SQLite database initialization & helper
│   ├── services.py             # Validation, normalization, and range checking
│   ├── export.py               # Excel file compilation (.xlsx)
│   ├── i18n.py                 # Multi-language translations (EN, ZH, VI)
│   ├── templates/              # HTML layout and pages
│   └── static/                 # Custom CSS stylesheet
├── instance/                   # App database & local configuration
├── tests/                      # Unit test suites
├── app.py                      # Local development entrypoint
├── requirements.txt            # Python dependencies
└── start_glucoflow.bat         # Windows double-click quick starter
```

---

## Getting Started

### 1. Windows Quick Start (Recommended)
Simply double-click the `start_glucoflow.bat` script.
- On first launch, it automatically creates a Python virtual environment (`.venv`), installs the dependencies from `requirements.txt`, initializes the SQLite database, and launches the web interface in your default browser.
- On subsequent launches, it boots the local server and opens the browser automatically.

### 2. Manual Installation (Windows, macOS, Linux)

If you prefer to run it manually:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/crab650/GlucoFlow.git
   cd GlucoFlow
   ```

2. **Set up a virtual environment:**
   - **Windows:**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app:**
   ```bash
   python app.py
   ```

5. **Access the application:**
   Open your browser and navigate to `http://127.0.0.1:5111`.
   *Note: On your first visit, you will be prompted to create the initial user login (stored safely on your local device).*

---

## Running Tests

Execute the test suites via unittest:
```bash
python -m unittest discover -s tests -v
```

---

## Production Deployment (e.g., PythonAnywhere)

To host the application on WSGI servers like PythonAnywhere:

1. **Set Environment Variables:**
   Configure the following variables in your hosting environment:
   - `GLUCOFLOW_ENV=production`
   - `GLUCOFLOW_SECRET_KEY=<generate-a-secure-random-key>`
   - `GLUCOFLOW_DATABASE=/home/<username>/GlucoFlow/instance/glucoflow.sqlite3`
   - `GLUCOFLOW_SECURE_COOKIE=1`

2. **Configure WSGI Entry Point:**
   In your host's WSGI configuration file, import the application without calling `app.run()`:
   ```python
   import sys
   import os

   project_root = "/home/<username>/GlucoFlow"
   if project_root not in sys.path:
       sys.path.insert(0, project_root)

   # Environment variables can also be set inline here if needed:
   # os.environ["GLUCOFLOW_ENV"] = "production"

   from gluc_flow import app as application
   ```

---

## Disclaimer

**Disclaimer:** GlucoFlow is a personal tracking tool designed to aid record-keeping. It does not provide medical advice, diagnosis, or treatment. Always consult with an obstetrician, endocrinologist, or qualified healthcare professional regarding pregnancy health and glucose levels.
