from enum import Enum
from typing import List, Optional

from pydantic import BaseModel

from localization import AnalysisDisplay
from analyzer import Analysis


class InputType(str, Enum):
    text = "text"
    news = "news"
    image = "image"


class Language(str, Enum):
    hindi = "hi"
    english = "en"


class AnalyzeRequest(BaseModel):
    text: str
    input_type: InputType = InputType.text
    language: Language = Language.english  # language of the carousel, poster and caption
    display_language: Optional[Language] = None  # language of the analysis text; defaults to `language`


class ImageFile(BaseModel):
    filename: str
    mime_type: str = "image/png"
    data_base64: str


class AnalyzeResponse(BaseModel):
    cleaned_text: str
    analysis: Analysis
    display: AnalysisDisplay  # the same analysis worded in the chosen language


class ImageAnalyzeResponse(BaseModel):
    extracted_text: str  # already redacted and defanged
    preview: ImageFile  # the blurred copy of the screenshot
    qr_codes_blurred: int
    faces_blurred: int
    blur_available: bool


class CarouselResponse(BaseModel):
    language: Language
    slides: List[ImageFile]
    alt_text: List[str]


class PosterResponse(BaseModel):
    language: Language
    phone: ImageFile
    a4: ImageFile
    alt_text: str


class ReelResponse(BaseModel):
    language: Language
    gif: ImageFile
    alt_text: str


class AllResponse(BaseModel):
    cleaned_text: str
    analysis: Analysis
    display: AnalysisDisplay
    carousel: CarouselResponse
    poster: PosterResponse
    caption: str
