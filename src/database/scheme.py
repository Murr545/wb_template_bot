import re
from enum import Enum
from typing import Optional, List, Tuple

from pydantic import BaseModel, field_validator

HEX_COLOR_PATTERN = re.compile(r"^#(?:[0-9a-fA-F]{3}){1,2}$")


class ElementType(str, Enum):
    text = "text"
    image = "image"
    group = "group"


class TemplateElement(BaseModel):
    name: str
    type: ElementType
    editable: Optional[bool] = None
    display_name: Optional[str] = None
    font_size: Optional[int] = None
    position: Optional[Tuple[int, int]] = None
    size: Optional[Tuple[int, int]] = None
    text: Optional[str] = None
    source_path: Optional[str] = None
    font_path: Optional[str] = None
    font_color: Optional[str] = None
    elements: Optional[List['TemplateElement']] = None
    layer: int = 0

    @field_validator('font_color')
    def validate_font_color(cls, v):
        if v is None:
            return v
        if not HEX_COLOR_PATTERN.match(v):
            raise ValueError('font_color должен быть HEX цветом, например #FFF или #FFFFFF')
        return v

    @field_validator('text', mode='before')
    def validate_text(cls, v, info):
        if info.data.get('type') == ElementType.text and not v:
            raise ValueError('Поле text обязательно для типа "text"')
        return v

    @field_validator('source_path', mode='before')
    def validate_source_path(cls, v, info):
        if info.data.get('type') == ElementType.image and not v:
            raise ValueError('Поле source_path обязательно для типа "image"')
        return v

    @field_validator('elements', mode='before')
    def validate_elements(cls, v, info):
        if info.data.get('type') == ElementType.group and not v:
            raise ValueError('Поле elements обязательно для типа "group"')
        return v


class Canvas(BaseModel):
    width: int
    height: int
    background_color: str

    @field_validator('background_color')
    def validate_background_color(cls, v):
        if not HEX_COLOR_PATTERN.match(v):
            raise ValueError('background_color должен быть HEX цветом, например #FFF или #FFFFFF')
        return v


class TemplateConfig(BaseModel):
    code: str
    title: str
    display_name: Optional[str] = None
    canvas: Canvas
    elements: List[TemplateElement]


TemplateElement.model_rebuild()  # Для рекурсивных ссылок
