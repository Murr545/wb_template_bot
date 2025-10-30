import logging
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_session
from .models import Template
from .scheme import TemplateConfig

logger = logging.getLogger(__name__)


async def fetch_templates(session: AsyncSession) -> List[Template]:
    """Получает все шаблоны из базы данных."""
    result = await session.execute(select(Template))
    return result.scalars().all()


async def get_all_templates() -> List[dict]:
    """
    Возвращает список всех шаблонов в формате dict (model_dump),
    пропуская невалидные конфиги.
    """
    async with get_session() as session:
        templates = await fetch_templates(session)
        valid_configs = []

        for template in templates:
            try:
                parsed_config = TemplateConfig(**template.config)
                valid_configs.append(parsed_config.model_dump())
            except Exception as e:
                logger.warning("❌ Ошибка валидации шаблона ID=%s: %s", getattr(template, "id", "unknown"), e)

        return valid_configs


async def get_template_by_code(code: str) -> Optional[dict]:
    """
    Ищет шаблон по коду в config['code'] и возвращает его как dict (model_dump).
    """
    async with get_session() as session:
        templates = await fetch_templates(session)

        for template in templates:
            try:
                parsed = TemplateConfig(**template.config)
                if parsed.code == code:
                    return parsed.model_dump()
            except Exception as e:
                logger.warning("Ошибка парсинга шаблона ID=%s: %s", getattr(template, "id", "unknown"), e)

        logger.info("Шаблон с code='%s' не найден", code)
        return None
