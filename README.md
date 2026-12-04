# ScamShield AI

Turns a scam message or advisory into a Hindi and English awareness carousel and poster, branded EnfoldAI.

Built for the EnfoldAI Hackathon (JIIT Noida), Scam Studio track.

## What it does

1. You paste a scam message, or a news or advisory text, into the web page.
2. Personal details are removed and links are made unclickable.
3. A rule-based check names the likely scam pattern and its warning signs.
4. The app draws a 5-slide carousel (1080x1350) and a poster (phone size and A4 at 300 DPI), in Hindi or English, with EnfoldAI on every output and official help at the end.

Everything runs on your own computer. No internet, API key or account is needed for the core app.

## How to run

### Requirements

- Windows with PowerShell
- Python 3.10 or newer (tested on 3.13 and 3.14)
- Node.js 18 or newer, with npm

### 1. Get the code

```
git clone https://github.com/Abhishek-Kumar2428/scamshield-ai.git
cd scamshield-ai
```

### 2. Install (one command)

```
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

This creates a Python virtual environment in `.venv`, installs the backend packages from `backend/requirements.txt`, and installs the frontend packages with `npm install`. It takes a few minutes the first time.

### 3. Run (one command)

```
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

This opens two windows (backend on port 8000, frontend on port 5173) and opens http://localhost:5173 in your browser. Close the two windows to stop the app.

### 4. Use the app

1. Choose the output language (Hindi or English) and the input type.
2. Paste a message, or pick one of the made-up samples from the list.
3. Click **Generate**.
4. Use the **Analysis**, **Carousel** and **Poster** tabs. Download single slides, all slides, or the phone and A4 posters, and use **Copy caption** for the post text.

API documentation is at http://127.0.0.1:8000/docs while the app is running.

### Run the two parts by hand (optional)

Backend, in one terminal:

```
.\.venv\Scripts\Activate.ps1
cd backend
uvicorn api:app --reload
```

Frontend, in a second terminal:

```
cd frontend
npm run dev
```

### Configuration

No configuration is needed. To turn on the optional Groq classifier, copy `backend/.env.example` to `backend/.env` and fill in `GROQ_API_KEY` and `GROQ_MODEL`. Only the redacted text is sent, the model can only choose a scam type, risk level and confidence from fixed lists, and all slide wording stays the fixed, reviewed text. If the key is missing or the call fails, the rule-based analysis is used. `.env` is ignored by git. To change the backend address the page uses, set `VITE_API_URL` before `npm run dev`.

### Screenshots

`setup.ps1` installs OpenCV (QR/face blurring) and pytesseract. To read text from screenshots, also install the Tesseract OCR program (Windows installer from the UB Mannheim build) and tick the Hindi language data. The app finds it on the PATH or at `C:\Program Files\Tesseract-OCR`. Without Tesseract, screenshots return a clear message and pasted text still works. Uploaded screenshots are processed in memory and never stored.



### Troubleshooting

| Problem | Fix |
| --- | --- |
| "running scripts is disabled" | Use the full `powershell -ExecutionPolicy Bypass -File ...` commands above. |
| `uvicorn` is not recognized | Activate the environment first: `.\.venv\Scripts\Activate.ps1`. |
| Page says "Cannot reach the server" | The backend window is not running. Start it again with `run.ps1`. |
| Port 8000 or 5173 is busy | Close the other program using it, or the old app windows, and run again. |
| Hindi shows broken letters | Run `python -c "from PIL import features; print(features.check('raqm'))"` in the environment. It must print `True`. |

## Architecture

```mermaid
flowchart TD
    A["Browser<br/>React + Vite, port 5173"] -->|"JSON over HTTP"| B["FastAPI backend, port 8000<br/>api.py"]
    B --> C["1. safety_service.py<br/>validate text and uploads"]
    C --> D["2. preprocessing.py<br/>redact personal data, defang links"]
    D --> E["3. analyzer.py<br/>rule-based analysis, one Analysis object"]
    E --> F["4. content_service.py<br/>Hindi and English slide text"]
    F --> G["5. generators/<br/>carousel.py and poster.py, drawn with Pillow"]
    G --> H["PNG images returned as base64 in the JSON response"]
    H --> A
```

Key design choices:

- **One analysis, many outputs.** The carousel, poster and caption are all built from the same validated `Analysis` object, so `/generate/all` analyzes once.
- **Privacy first.** Personal data is removed before analysis, and only the cleaned text is analyzed or shown.
- **Fixed official help.** The help numbers and links are constants in code and are checked by the data model, so nothing can replace them.
- **Nothing is stored.** Images are made in a temporary folder, sent back, and deleted.
- **Hindi done properly.** Text is shaped with the raqm layout engine and the bundled Noto Sans Devanagari font, so conjuncts and vowel marks render correctly with no internet connection.

## Tech stack

| Part | Technology |
| --- | --- |
| Backend | Python 3, FastAPI, Uvicorn, Pydantic, httpx |
| Images | Pillow (slides, posters, reel GIF), OpenCV (blurring), Tesseract via pytesseract (OCR) |
| Images | Pillow (with raqm for Devanagari) |
| Fonts | Noto Sans and Noto Sans Devanagari (SIL Open Font License), bundled in `assets/fonts/` |
| Frontend | React 18, Vite, plain CSS, Fetch API, Lucide icons |
| Tests | pytest, httpx (FastAPI test client) |
| Platform | Windows with PowerShell |

## API

| Method and path | Purpose |
| --- | --- |
| `GET /health` | Service check |
| `POST /analyze` | Cleaned text and analysis |
| `POST /generate/carousel` | 5 slide PNGs, alt text |
| `POST /generate/poster` | Phone and A4 poster PNGs, alt text |
| `POST /generate/all` | Everything above in one call, plus a caption |
| `POST /analyze/image` | Blurs QR codes and faces, reads the text, returns it cleaned |
| `POST /generate/reel` | Looping GIF built from the carousel slides |

Request body for the JSON endpoints: `{"text": "...", "input_type": "text" | "news", "language": "hi" | "en"}`.
Errors always use one format: `{"error": {"code": "...", "message": "..."}}`.

## What is built

- Text and news or advisory input, with validation of empty, too long and wrong-type input.
- Privacy step: names after a greeting or title, phone numbers, emails, UPI IDs, and card, account and Aadhaar-like numbers become placeholders such as `[PHONE REDACTED]`. Links are defanged, for example `hxxp://fake-bank[.]example`. No link is ever opened.
- Rule-based analysis for 12 scam types, with risk level, confidence, and an uncertainty note when the evidence is weak.
- Carousel (5 slides, at most 12 words each, alt text) and poster, in Hindi and English.
- Web page with Analysis, Carousel and Poster tabs, downloads, a copy-caption button and a reel (GIF) button.
- Screenshot input: QR codes and faces are blurred, text is read with OCR (when Tesseract is installed), redacted, and shown for checking.
- Optional Groq classification with a safe fallback to the rules.
- Sample outputs in `samples/` for three synthetic cases: courier, KYC and job offer.
- Automated tests in `backend/tests/`.

## Not built

- **Text is not read from every screenshot reliably.** Screenshot reading uses Tesseract OCR, which must be installed separately (see Screenshots below). OCR can misread text, so the app shows what it read for you to check before generating.
- **Face blurring is best-effort.** It needs OpenCV 4 (setup installs it) and uses its standard face detector, which can miss faces that are small, angled or partly hidden. QR blurring only covers codes OpenCV can detect.
- **The reel is an animated GIF**, not an MP4 video.
- **Groq is optional and only classifies.** Without a key the rule-based analysis is used.

## Known limitations

- Names are only redacted when they follow a greeting or title, for example "Dear Rahul Sharma". A name elsewhere in the text is not caught.
- Web addresses without `http://`, `https://` or `www.` are not defanged.
- The analysis is keyword-based. It knows English wording and only a few common Hindi keywords, so other messages may come out as "not clearly a scam".
- Slide and poster text depends on the scam type, not on details of the specific message.
- The Hindi text has not been reviewed by a native speaker.
- "Not clearly a scam" never means a message is safe.

## Official help

Fixed in code and never generated:

- Call 1930
- https://cybercrime.gov.in
- Chakshu on Sanchar Saathi: https://sancharsaathi.gov.in

## Tests

With the virtual environment active:

```
cd backend
pytest -q
```

The tests cover validation, redaction and link defanging, analysis, slide word limits, poster sizes, the API and the samples.

## Regenerate the samples

```
cd backend
python make_samples.py
```

## Project layout

```
backend/        FastAPI app, privacy step, analysis, generators, tests
frontend/       React (Vite) web page
assets/fonts/   Bundled fonts
inputs/         Synthetic inputs written for this project
samples/        Generated outputs for the three sample cases
```

## Privacy and safety

- All input is treated as untrusted data. Text inside a message is only searched for keywords and never followed as an instruction.
- Uploads are limited to PNG, JPG or JPEG, up to 5 MB, and checked by file content. Folder parts are stripped from file names. Nothing is stored.
- No secrets are needed or stored, and `.env` files are ignored by Git.
- The output explains warning signs only. It never advises sharing an OTP, PIN, password or card details, installing an app, or moving money.

## License

Not chosen yet.
