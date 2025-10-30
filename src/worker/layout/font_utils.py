from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont


def is_char_in_font(char: str, font_path: str) -> bool:
    """Проверяет, содержит ли шрифт указанный символ."""
    font = TTFont(font_path)
    for table in font['cmap'].tables:
        if ord(char) in table.cmap:
            return True
    return False


def get_text_drawer() -> ImageDraw.ImageDraw:
    """Создает объект для измерения текста."""
    dummy_img = Image.new("RGB", (1, 1))
    return ImageDraw.Draw(dummy_img)
