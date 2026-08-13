# 🧠 Interactive Question Generator

AI-powered multiple-choice quiz generator built with **Python, Gradio, and Google Gemini**.

## Features

- Generate 3, 5, or 10 questions
- Easy, Medium, and Hard difficulty
- Four multiple-choice options
- Correct-answer checking
- Explanations for answers
- Final score and percentage
- Deployable on Render

## Local Setup

```bash
pip install -r requirements.txt
```

Set your Gemini API key as an environment variable.

Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY"
```

Linux/macOS:

```bash
export GEMINI_API_KEY="YOUR_API_KEY"
```

Run:

```bash
python app.py
```

## Render Deployment

Use:

- **Runtime:** Python
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `python app.py`

Add this Render environment variable:

```text
GEMINI_API_KEY=your_gemini_api_key
```

Do **not** upload the API key to GitHub.

## Project Files

- `app.py` — main Gradio application
- `requirements.txt` — Python dependencies
- `.gitignore` — prevents secrets and temporary files from being uploaded
- `README.md` — project and deployment instructions
