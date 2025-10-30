import os
from copy import deepcopy
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw
from PIL import ImageFont

from src.database.database import get_session
from src.database.models import UserImage
from .layout import fit_text_to_box


class CollageRenderer:
    def __init__(self, font_folder, system_images_folder, processed_folder):
        self.font_folder = font_folder
        self.system_images_folder = system_images_folder
        self.processed_folder = processed_folder

    def get_layer(self, element):
        return element.get("layer", 0)

    def apply_texts_to_template(self, elements, texts, text_index=0, clear_existing_texts=False):
        for element in elements:
            if element.get("type") == "group":
                text_index = self.apply_texts_to_template(
                    element.get("elements", []), texts, text_index, clear_existing_texts
                )
            elif element.get("type") == "text" and element.get("editable", False):
                if clear_existing_texts:
                    element["text"] = ""

                if text_index < len(texts):
                    print(f'в {element.get("display_name", "")} подставили {texts[text_index]}')
                    element["text"] = texts[text_index]
                    text_index += 1
        return text_index

    async def render_template(self, template, data, user_id, order_id, is_template):
        template = deepcopy(template)
        canvas = template["canvas"]
        background_image_path = canvas.get("background_image")
        template = deepcopy(template)
        if background_image_path:
            path = self.system_images_folder / background_image_path
            if path.exists():
                image = Image.open(path).convert("RGB").resize((canvas["width"], canvas["height"]))
            else:
                print(f"❌ Фоновое изображение не найдено: {path}")
                image = Image.new("RGB", (canvas["width"], canvas["height"]), canvas.get("background_color", "#FFF"))
        else:
            image = Image.new("RGB", (canvas["width"], canvas["height"]), canvas.get("background_color", "#FFF"))

        draw = ImageDraw.Draw(image)
        texts = data.get("texts", [])
        self.apply_texts_to_template(template["elements"], texts, clear_existing_texts=not is_template)

        elements_sorted = sorted(template["elements"], key=self.get_layer)
        for element in elements_sorted:
            self.render_element(draw, image, element, data, parent_offset=(0, 0))

        os.makedirs(self.processed_folder, exist_ok=True)

        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"{user_id}_{timestamp}.png"
        file_path = os.path.join(self.processed_folder, filename)

        image.save(file_path, format="PNG")

        async with get_session() as session:
            new_image = UserImage(
                user_id=int(user_id),
                image_type="processed",
                image_id=filename,
                template_name=template["code"],
                order_id=order_id
            )
            session.add(new_image)
            await session.commit()

        return new_image.id

    def render_element(self, draw, image, element, data, parent_offset=(0, 0)):
        el_type = element.get("type")
        key = element.get("name", "")
        pos = tuple(element.get("position", [0, 0]))
        abs_pos = (pos[0] + parent_offset[0], pos[1] + parent_offset[1])

        if el_type in ("photo", "image"):
            if element.get("editable", True):
                img_data = data.get(key)
                if img_data is None:
                    print(f"❌ Изображение для ключа '{key}' не найдено в data")
                    return

                try:
                    if hasattr(img_data, "resize"):
                        img_resized = img_data.resize(tuple(element["size"]))
                        image.paste(img_resized, abs_pos, img_resized if img_resized.mode == 'RGBA' else None)
                    elif isinstance(img_data, str) and os.path.exists(img_data):
                        img = Image.open(img_data).resize(tuple(element["size"]))
                        image.paste(img, abs_pos)
                    else:
                        print(f"❌ Неподдерживаемый формат изображения для ключа '{key}'")
                except Exception as e:
                    print(f"Ошибка при вставке изображения: {e}")

            else:
                source_path = element.get("source_path")
                path = self.system_images_folder / source_path if source_path else None
                if path and os.path.exists(path):
                    try:
                        img = Image.open(path).resize(tuple(element["size"]))
                        image.paste(img, abs_pos)
                    except Exception as e:
                        print(f"Ошибка при вставке системного изображения: {e}")
                else:
                    print('❌ Системное изображение не найдено:', path)

        elif el_type == "text":
            print(f"Рендерим текст: key='{key}', editable={element.get('editable')}, text_from_data='{data.get(key)}'")
            overrides = data.get("overrides", {})
            override_text = overrides.get(key)
            data_text = data.get(key)

            text = override_text or data_text or element.get("text", "")
            element["text"] = text
            font_name = element.get("font_path", "arial.ttf")
            font_path = self.font_folder / Path(font_name).name
            font_size = element.get("font_size", 48)
            font_color = element.get("font_color", "black")
            print(f'Сейчас выводится: {element.get("display_name")}')
            box_size = element.get("size", [500, 100])
            box_width, box_height = box_size

            try:
                lines, fitted_size = fit_text_to_box(
                    text=text,
                    box_width=box_width,
                    box_height=box_height,
                    font_path=str(font_path),
                    start_font_size=font_size
                )
                font = ImageFont.truetype(str(font_path), fitted_size)
            except Exception as e:
                print(f"❌ Ошибка при рендеринге текста: {e}")
                font = ImageFont.load_default()
                lines = [text]

            line_height = font.getbbox("Ay")[3] + 5
            for i, line in enumerate(lines):
                y = abs_pos[1] + i * line_height
                draw.text((abs_pos[0], y), line, font=font, fill=font_color)

        sub_elements = element.get("elements") or []
        sub_elements_sorted = sorted(sub_elements, key=self.get_layer)
        for sub in sub_elements_sorted:
            self.render_element(draw, image, sub, data, parent_offset=abs_pos)
