from PIL import Image, ImageOps

# Пути к изображениям
original_path = "Pictures/Screen1.jpg"
mask_path = "Pictures/Rounded_image.png"
output_path = "Pictures/masked_final.png"

original = Image.open(original_path).convert("RGBA")
mask = Image.open(mask_path).convert("RGBA").resize(original.size)

alpha_channel = mask.getchannel("A")

# Превращаем альфа-канал в бинарную маску:
# внутри рамки (альфа < 128) → 255 (белое, оставляем),
# рамка и снаружи (альфа >=128) → 0 (чёрное, удаляем)
binary_mask = alpha_channel.point(lambda p: 255 if p < 128 else 0)

# Инвертируем, чтобы внутри рамки было 255, снаружи и рамка 0
inside_mask = binary_mask

# Создаём белый фон
white_background = Image.new("RGBA", original.size, (255, 255, 255, 255))

# Накладываем маску: внутри рамки — оригинал, снаружи и рамка — белый фон
result = Image.composite(original, white_background, inside_mask)

# Сохраняем
result.save(output_path)
print(f"Результат сохранён в {output_path}")