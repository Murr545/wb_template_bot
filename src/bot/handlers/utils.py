from typing import List, Dict, Iterator


def get_editable_text_elements(elements: List[Dict]) -> Iterator[Dict]:
    """
    Рекурсивно возвращает все текстовые элементы с editable=True из вложенных групп.
    Используется генератор для эффективной итерации.
    """
    for e in elements:
        if e.get("type") == "group":
            yield from get_editable_text_elements(e.get("elements", []))
        elif e.get("type") == "text" and e.get("editable"):
            yield e
