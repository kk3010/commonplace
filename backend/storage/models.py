"""SQLAlchemy models for the Commonplace knowledge management system."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Paper(Base):
    __tablename__ = "papers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(500), nullable=False)
    authors = Column(String(1000), nullable=False)
    year = Column(Integer, nullable=True)
    journal = Column(String(500), nullable=True)
    doi = Column(String(200), nullable=True)
    file_path = Column(String(500), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    chunks = relationship("Chunk", back_populates="paper")
    quotes = relationship("Quote", back_populates="paper")


class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    paper_id = Column(String(36), ForeignKey("papers.id"), nullable=False)
    section = Column(String(500), nullable=True)
    page_number = Column(Integer, nullable=True)
    text = Column(Text, nullable=False)
    embedding_id = Column(String(100), nullable=True)

    paper = relationship("Paper", back_populates="chunks")
    quotes = relationship("Quote", back_populates="chunk")

    __table_args__ = (
        Index('idx_chunk_paper_id', 'paper_id'),
    )


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    embedding_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    thoughts = relationship("Thought", back_populates="topic")


class Quote(Base):
    __tablename__ = "quotes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    chunk_id = Column(Integer, ForeignKey("chunks.id"), nullable=False)
    paper_id = Column(String(36), ForeignKey("papers.id"), nullable=False)
    exact_text = Column(Text, nullable=False)
    page_number = Column(Integer, nullable=True)
    apa_citation = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    chunk = relationship("Chunk", back_populates="quotes")
    paper = relationship("Paper", back_populates="quotes")
    thoughts = relationship("Thought", back_populates="quote")


class Thought(Base):
    __tablename__ = "thoughts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quote_id = Column(Integer, ForeignKey("quotes.id"), nullable=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=True)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    quote = relationship("Quote", back_populates="thoughts")
    topic = relationship("Topic", back_populates="thoughts")