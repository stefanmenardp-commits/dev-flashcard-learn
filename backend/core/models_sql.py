from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from backend.core.database import Base

class Vocabulary(Base):
    __tablename__ = "vocabulary"

    id = Column(Integer, primary_key=True, index=True)
    lang_1_word = Column(String, unique=False, index=True, nullable=False)
    level = Column(Integer, default=1)
    tag = Column(String, nullable=False)
    detail = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_reviewed = Column(DateTime(timezone=True), nullable=True)

    # Relation vers les traductions
    translations = relationship("Translation", back_populates="word", cascade="all, delete-orphan")


class Translation(Base):
    __tablename__ = "translations"

    id = Column(Integer, primary_key=True, index=True)
    vocabulary_id = Column(Integer, ForeignKey("vocabulary.id"), nullable=False)
    lang_2_word = Column(String, nullable=False)

    word = relationship("Vocabulary", back_populates="translations")