from sqlalchemy import Column, Integer, JSON, String, DateTime, func, BigInteger

from .database import Base


class Template(Base):
    """
    Модель шаблона, хранит конфигурацию в JSON.
    Добавлено поле `code` для быстрого поиска по уникальному коду шаблона.
    """
    __tablename__ = "templates"

    id = Column(Integer, primary_key=True)
    config = Column(JSON, nullable=False)  # Конфигурация шаблона (JSON)

    def __repr__(self):
        return f"<Template id={self.id} code={self.code}>"

    def to_dict(self):
        # Возвращает config как словарь
        return self.config


class UserImage(Base):
    """
    Модель изображения пользователя:
    - user_id — владелец,
    - template_name — к какому шаблону относится,
    - image_type — тип ('original', 'processed'),
    - image_id — ID изображения (Telegram file_id),
    - order_id — ID заказа,
    - created_at — время добавления.
    """
    __tablename__ = "user_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, index=True)
    template_name = Column(String, nullable=False, index=True)
    image_type = Column(String, nullable=False, index=True)
    image_id = Column(String, nullable=False, unique=True)
    order_id = Column(String, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return (
            f"<UserImage id={self.id} user_id={self.user_id} "
            f"template_name='{self.template_name}' type='{self.image_type}' "
            f"image_id='{self.image_id}' order_id='{self.order_id}'>"
        )
