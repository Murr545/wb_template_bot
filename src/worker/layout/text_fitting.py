from PIL import ImageFont

from .emoji_support import is_emoji
from .font_utils import get_text_drawer


def measure_text_width(text: str, font_main: ImageFont.FreeTypeFont, font_emoji=None) -> float:
    draw = get_text_drawer()
    width = 0
    for char in text:
        if font_emoji and is_emoji(char):
            width += draw.textlength(char, font=font_emoji)
        else:
            width += draw.textlength(char, font=font_main)
    return width


def split_text_by_width(text, max_width, font_main, font_emoji=None):
    draw = get_text_drawer()
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        test_width = measure_text_width(test_line, font_main, font_emoji)
        if test_width <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    print("🟩 Финальный lines для отрисовки:", lines)
    return lines


def fit_text_to_box(text, box_width, box_height, font_path, start_font_size, min_font_size=10, font_emoji_path=None):
    """
    Уменьшает размер шрифта, пока текст не влезет по ширине и высоте.
    """
    font_size = start_font_size
    while font_size >= min_font_size:
        font_main = ImageFont.truetype(font_path, font_size)
        font_emoji = ImageFont.truetype(font_emoji_path, font_size) if font_emoji_path else None

        lines = split_text_by_width(text, box_width, font_main, font_emoji)
        line_height = font_main.getbbox("Ay")[3] + 5
        total_height = line_height * len(lines)

        if total_height <= box_height:
            # Проверим, что ни одна строка не выходит по ширине
            line_fits = all(measure_text_width(line, font_main, font_emoji) <= box_width for line in lines)
            if line_fits:
                print(font_size)
                return lines, font_size
        font_size -= 1

    # Если вообще не влезает — вернуть текст как есть, минимальным размером
    return [text], min_font_size
