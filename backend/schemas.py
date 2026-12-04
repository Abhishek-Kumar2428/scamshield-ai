from enum import Enum

from pydantic import BaseModel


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
    language: Language = Language.english
