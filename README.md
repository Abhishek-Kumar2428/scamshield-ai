# ScamShield AI

Turns a scam message or advisory into a Hindi and English awareness carousel and poster, branded EnfoldAI.

Built for the EnfoldAI Hackathon (JIIT Noida), Scam Studio track.

## What it does

ScamShield AI helps people recognise scams. Give it a scam message, a news or advisory text, or a screenshot, and it produces ready-to-share awareness material in Hindi or English.

1. **Input.** Paste a message or advisory, or upload a screenshot (PNG, JPG, JPEG).
2. **Screenshot handling.** QR codes and faces are blurred, then the text is read with OCR and shown for you to check.
3. **Privacy.** Names, phone numbers, emails, UPI IDs and card or account numbers are replaced with placeholders. Links are made unclickable.
4. **Analysis.** The likely scam type, risk level, confidence, warning signs and safe actions are worked out.
5. **Output.** A 5-slide carousel, a poster (phone size and A4), a looping reel (GIF) and a ready-to-post caption, all branded EnfoldAI, with official help at the end.

Everything runs on your own computer. The core app needs no internet, API key or account.

## Features

| Feature | Details |
| --- | --- |
| Input types | Pasted message, news or advisory text, screenshot |
| Screenshot privacy | QR codes and faces are blurred before anything else happens |
| Screenshot reading | OCR with Tesseract (English and Hindi), text shown for review |
| Privacy step | Personal data becomes `[NAME REDACTED]`, `[PHONE REDACTED]`, `[EMAIL REDACTED]`, `[UPI ID REDACTED]`, `[FINANCIAL DATA REDACTED]`; links are defanged (`hxxp://fake-bank[.]example`) and never opened |
| Analysis | 12 scam types, risk level, confidence, uncertainty note; keyword-based, English plus common Hindi keywords |
| Optional Groq classification | Off by default; only chooses scam type, risk and confidence from fixed lists |
| Carousel | 5 slides, 1080x1350, at most 12 words per slide, alt text, Hindi or English |
| Poster | Phone (1080x1350) and A4 (2480x3508, 300 DPI), Hindi or English |
| Reel | Looping animated GIF built from the slides |
| Caption | Ready-to-post caption with the official help lines |
| Official help | Fixed in code: 1930, https://cybercrime.gov.in, Chakshu on Sanchar Saathi |
| Accessibility | Alt text for every image, keyboard-friendly tabs, high-contrast slides |
| Page language | One switch (English or हिन्दी) changes the whole page: labels, buttons, messages, and the analysis text. The carousel, poster, reel and caption follow the separate Output language setting. Results on screen are rebuilt when you switch, and the choice is remembered |
| Web interface | Analysis, Carousel and Poster tabs, single and bulk downloads, copy caption |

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

**Page language.** Use the English / हिन्दी switch in the page header. It changes the whole page and the language of the results.

**With text**
1. Choose the output language (Hindi or English).
2. Choose **Pasted message** or **News or advisory text**, then paste the text. You can also pick one of the made-up samples from the list.
3. Click **Generate**.

**With a screenshot**
1. Choose the input type **Screenshot** and pick a PNG, JPG or JPEG file (up to 5 MB).
2. Click **Read screenshot**. QR codes and faces are blurred, and the text found is shown in the message box with personal details already removed.
3. Check the text, fix anything the OCR misread, then click **Generate**.

**Results**
- **Analysis** tab: scam type, risk level, confidence, summary, warning signs, safe actions, official help, and the cleaned text that was analysed.
- **Carousel** tab: the 5 slides. Download one slide or all slides, copy the caption, or click **Create reel (GIF)** to build a looping reel and download it.
- **Poster** tab: preview, then download the phone poster or the A4 poster.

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
    A["Browser<br/>React + Vite, port 5173"] -->|"JSON / multipart over HTTP"| B["FastAPI backend, port 8000<br/>api.py"]
    B --> C["safety_service.py<br/>validate text and uploads"]
    C -->|"screenshot"| I["image_service.py<br/>blur QR and faces, OCR"]
    I --> D
    C -->|"text"| D["preprocessing.py<br/>redact personal data, defang links"]
    D --> E["analyzer.py<br/>rule-based analysis, one Analysis object"]
    D -.->|"optional"| L["llm_service.py<br/>Groq classification"]
    L -.-> E
    E --> F["content_service.py<br/>Hindi and English slide text"]
    F --> G["generators/<br/>carousel.py, poster.py, reel.py (Pillow)"]
    G --> H["PNG and GIF images returned as base64 in JSON"]
    H --> A
```

Key design choices:

- **One analysis, many outputs.** The carousel, poster, reel and caption are all built from the same validated `Analysis` object, so `/generate/all` analyzes once.
- **Privacy first.** Screenshots are blurred before reading, personal data is removed before analysis, and only the cleaned text is analyzed or shown.
- **Fixed wording and official help.** Slide text comes from a reviewed table. The help numbers and links are constants in code and are checked by the data model, so nothing can replace them.
- **Optional parts fail safe.** Without a Groq key, OpenCV or Tesseract, the app still works and says plainly what is missing.
- **Nothing is stored.** Images are made in a temporary folder or in memory, sent back, and deleted.
- **Hindi done properly.** Text is shaped with the raqm layout engine and the bundled Noto Sans Devanagari font, so conjuncts and vowel marks render correctly with no internet connection.

## Tech stack

| Part | Technology |
| --- | --- |
| Backend | Python 3, FastAPI, Uvicorn, Pydantic v2, python-multipart, httpx |
| Images | Pillow with the raqm layout engine (slides, posters, reel GIF) |
| Screenshot processing | OpenCV (QR and face detection, blurring), Tesseract OCR via pytesseract |
| Optional classifier | Groq chat completions API, called with httpx |
| Fonts | Noto Sans and Noto Sans Devanagari (SIL Open Font License), bundled in `assets/fonts/` |
| Frontend | React 18, Vite 5, plain CSS, Fetch API, Lucide icons, built-in English and Hindi text (no translation library) |
| Tests | pytest, FastAPI test client |
| Platform | Windows with PowerShell scripts for setup and run |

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

Request body for the JSON endpoints: `{"text": "...", "input_type": "text" | "news", "language": "hi" | "en", "display_language": "hi" | "en"}`. `language` is the language of the carousel, poster, reel and caption. `display_language` is optional and sets the language of the analysis text; it defaults to `language`. The analysis response includes both the validated English `analysis` and a `display` copy in the chosen language.
Errors always use one format: `{"error": {"code": "...", "message": "..."}}`.

## What is built

- Text and news or advisory input, with validation of empty, too long and wrong-type input.
- Privacy step: names after a greeting or title, phone numbers, emails, UPI IDs, and card, account and Aadhaar-like numbers become placeholders such as `[PHONE REDACTED]`. Links are defanged, for example `hxxp://fake-bank[.]example`. No link is ever opened.
- Rule-based analysis for 12 scam types, with risk level, confidence, and an uncertainty note when the evidence is weak.
- Carousel (5 slides, at most 12 words each, alt text) and poster, in Hindi and English.
- Web page with Analysis, Carousel and Poster tabs, downloads, a copy-caption button and a reel (GIF) button.
- English / हिन्दी page switch that changes the whole page, including the analysis text, and is remembered between visits.
- Screenshot input: QR codes and faces are blurred, text is read with OCR (when Tesseract is installed), redacted, and shown for checking.
- Optional Groq classification with a safe fallback to the rules.
- Sample outputs in `samples/` for three synthetic cases: courier, KYC and job offer.
- Automated tests in `backend/tests/`.

## Not built

- **Text is not read from every screenshot reliably.** Screenshot reading uses Tesseract OCR, which must be installed separately (see Screenshots above). OCR can misread text, so the app shows what it read for you to check before generating.
- **Face blurring is best-effort.** It needs OpenCV 4 (setup installs it) and uses its standard face detector, which can miss faces that are small, angled or partly hidden. QR blurring only covers codes OpenCV can detect.
- **The reel is an animated GIF**, not an MP4 video.
- **Groq is optional and only classifies.** Without a key the rule-based analysis is used.

## Known limitations

- Names are only redacted when they follow a greeting or title, for example "Dear Rahul Sharma". A name elsewhere in the text is not caught.
- Web addresses without `http://`, `https://` or `www.` are not defanged.
- The analysis is keyword-based. It knows English wording and only a few common Hindi keywords, so other messages may come out as "not clearly a scam".
- Slide and poster text depends on the scam type, not on details of the specific message.
- The Hindi text (slides, posters and page) has not been reviewed by a native speaker.
- When the page is in Hindi, a few server messages about a specific bad input (for example an unsupported file type) stay in English. The message you paste or the screenshot text is shown as written.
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

The tests cover validation, redaction and link defanging, analysis, slide word limits, poster sizes, the reel, screenshot blurring and OCR, the Groq fallback, the API and the samples. Tests that need Tesseract are skipped when it is not installed. No test uses a real API key or the network.

## Regenerate the samples

```
cd backend
python make_samples.py
```

## Project layout

```
backend/        FastAPI app, privacy step, analysis, Hindi and English wording, screenshot processing, generators, tests
frontend/       React (Vite) web page, with English and Hindi text in src/i18n.js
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
