import base64
import io
import re
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.concurrency import run_in_threadpool

from analyzer import analyze_text
from config import MAX_IMAGE_BYTES, MAX_TEXT_CHARS
from content_service import build_caption
from llm_service import classify_with_groq
from localization import display_analysis
from generators.carousel import generate_carousel
from generators.poster import generate_poster
from generators.reel import generate_reel
from image_service import OcrNotAvailable, process_screenshot
from preprocessing import preprocess
from safety_service import InputError, validate_image, validate_text
from schemas import (
    AllResponse,
    AnalyzeRequest,
    AnalyzeResponse,
    ImageAnalyzeResponse,
    CarouselResponse,
    ImageFile,
    InputType,
    Language,
    PosterResponse,
    ReelResponse,
)

app = FastAPI(title="ScamShield AI")

# Room for the image plus the multipart wrapper. Anything bigger is refused before it is read.
MAX_BODY_BYTES = MAX_IMAGE_BYTES + 512 * 1024


@app.middleware("http")
async def limit_request_size(request: Request, call_next):
    length = request.headers.get("content-length", "")
    if length.isdigit() and int(length) > MAX_BODY_BYTES:
        return _error(413, "request_too_large", "The request is too large.")
    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---- One consistent error format: {"error": {"code": ..., "message": ...}} ----
def _error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})


@app.exception_handler(InputError)
async def handle_input_error(request: Request, exc: InputError):
    return _error(400, "invalid_input", str(exc))


@app.exception_handler(OcrNotAvailable)
async def handle_ocr(request: Request, exc: OcrNotAvailable):
    return _error(
        501,
        "ocr_not_available",
        "Reading text from screenshots needs Tesseract OCR, which is not installed on this computer. "
        "Please paste the message text instead, or see the README to install Tesseract.",
    )


@app.exception_handler(RequestValidationError)
async def handle_validation(request: Request, exc: RequestValidationError):
    return _error(422, "invalid_request", "The request is not valid. Please check the fields and try again.")


@app.exception_handler(StarletteHTTPException)
async def handle_http(request: Request, exc: StarletteHTTPException):
    codes = {404: "not_found", 405: "method_not_allowed"}
    messages = {404: "That address does not exist.", 405: "That method is not allowed here."}
    return _error(exc.status_code, codes.get(exc.status_code, "http_error"),
                  messages.get(exc.status_code, "The request could not be completed."))


@app.exception_handler(Exception)
async def handle_unexpected(request: Request, exc: Exception):
    # Never expose stack traces or internal details to the user.
    return _error(500, "server_error", "Something went wrong. Please try again.")


# ---- Helpers ----
def _prepare(request: AnalyzeRequest):
    """Validate, redact + defang, then analyze ONCE. Returns (cleaned_text, analysis)."""
    if request.input_type is InputType.image:
        raise InputError("To use a screenshot, upload it with the image endpoint.")
    text = validate_text(request.text)
    cleaned = preprocess(text)
    return cleaned, classify_with_groq(cleaned) or analyze_text(cleaned)


def _image_file(path: Path) -> ImageFile:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return ImageFile(filename=path.name, data_base64=data)


def _carousel(analysis, language: Language) -> CarouselResponse:
    with tempfile.TemporaryDirectory() as tmp:  # temporary files are deleted on exit
        paths = generate_carousel(analysis, language.value, Path(tmp))
        alt = (Path(tmp) / "alt.txt").read_text(encoding="utf-8").splitlines()
        return CarouselResponse(language=language, slides=[_image_file(p) for p in paths], alt_text=alt)


def _poster(analysis, language: Language) -> PosterResponse:
    with tempfile.TemporaryDirectory() as tmp:
        phone, a4 = generate_poster(analysis, language.value, Path(tmp))
        alt = (Path(tmp) / "poster_alt.txt").read_text(encoding="utf-8").strip()
        return PosterResponse(language=language, phone=_image_file(phone), a4=_image_file(a4), alt_text=alt)


def _reel(analysis, language: Language) -> ReelResponse:
    with tempfile.TemporaryDirectory() as tmp:
        gif = generate_reel(analysis, language.value, Path(tmp))
        data = base64.b64encode(gif.read_bytes()).decode("ascii")
        alt = (
            f"Looping reel of the 5 carousel slides about a "
            f"{analysis.scam_type.value}, one slide every 2.5 seconds."
        )
        return ReelResponse(
            language=language,
            gif=ImageFile(filename=gif.name, mime_type="image/gif", data_base64=data),
            alt_text=alt,
        )


# ---- Endpoints ----
@app.get("/health")
def health():
    return {"status": "ok", "service": "ScamShield AI"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest):
    cleaned, analysis = _prepare(request)
    return AnalyzeResponse(cleaned_text=cleaned, analysis=analysis, display=display_analysis(analysis, (request.display_language or request.language).value))


@app.post("/analyze/image", response_model=ImageAnalyzeResponse)
async def analyze_image(file: UploadFile = File(...), language: Language = Form(Language.english)):
    """Blur QR codes and faces, read the text, redact it. Nothing is stored."""
    data = await file.read(MAX_IMAGE_BYTES + 1)  # never read more than the limit plus one byte
    validate_image(file.filename or "", file.content_type or "", data)
    result = await run_in_threadpool(process_screenshot, data)
    # OCR often puts spaces inside links ("http: //x"); close them so the links get defanged
    text = re.sub(r"(https?)\s*:\s*//\s*", r"\1://", result.text.strip())[:MAX_TEXT_CHARS]
    if not text:
        raise InputError("No readable text was found in the screenshot. Please paste the text instead.")
    buffer = io.BytesIO()
    result.image.save(buffer, format="PNG")
    preview = ImageFile(
        filename="screenshot_blurred.png",
        data_base64=base64.b64encode(buffer.getvalue()).decode("ascii"),
    )
    return ImageAnalyzeResponse(
        extracted_text=preprocess(text),
        preview=preview,
        qr_codes_blurred=result.qr_blurred,
        faces_blurred=result.faces_blurred,
        blur_available=result.blur_available,
    )


@app.post("/generate/carousel", response_model=CarouselResponse)
def generate_carousel_endpoint(request: AnalyzeRequest):
    _, analysis = _prepare(request)
    return _carousel(analysis, request.language)


@app.post("/generate/poster", response_model=PosterResponse)
def generate_poster_endpoint(request: AnalyzeRequest):
    _, analysis = _prepare(request)
    return _poster(analysis, request.language)


@app.post("/generate/reel", response_model=ReelResponse)
def generate_reel_endpoint(request: AnalyzeRequest):
    _, analysis = _prepare(request)
    return _reel(analysis, request.language)


@app.post("/generate/all", response_model=AllResponse)
def generate_all(request: AnalyzeRequest):
    """Full workflow with a single analysis. Carousel, poster and caption share it."""
    cleaned, analysis = _prepare(request)
    return AllResponse(
        cleaned_text=cleaned,
        analysis=analysis,
        display=display_analysis(analysis, (request.display_language or request.language).value),
        carousel=_carousel(analysis, request.language),
        poster=_poster(analysis, request.language),
        caption=build_caption(analysis, request.language.value),
    )
