# app/models.py
from sqlalchemy import Column, Integer, Text, ForeignKey, String
from sqlalchemy.orm import relationship
from .db import Base

class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)

    rules = relationship("GameRule", back_populates="game", cascade="all, delete-orphan")

class GameRule(Base):
    __tablename__ = "game_rules"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id", ondelete="CASCADE"))
    rule_text = Column(Text, nullable=False)
    step_number = Column(Integer, nullable=False) # volgorde van de spelregels

    game = relationship("Game", back_populates="rules")

class PlatformInfo(Base):
    __tablename__ = "platform_info"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, nullable=False)
    value = Column(Text, nullable=False)