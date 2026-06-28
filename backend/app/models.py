"""
SQLAlchemy database models for Zambia Tourism App
Matches Supabase schema exactly
"""

from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, Numeric, Index, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.database import Base


# ===================== PROFILES =====================

class Profile(Base):
    __tablename__ = "profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(255), unique=True, nullable=True)
    full_name = Column(String(255), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    bio = Column(Text, nullable=True)
    city = Column(String(255), nullable=True)
    country = Column(String(255), default='Zambia')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    place_media = relationship("PlaceMedia", back_populates="uploaded_by")
    reviews = relationship("Review", back_populates="user")
    favorites = relationship("Favorite", back_populates="user")
    events = relationship("Event", back_populates="created_by")


# ===================== CATEGORIES =====================

class Category(Base):
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True)
    icon = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    places = relationship("Place", back_populates="category")


# ===================== PLACES =====================

class Place(Base):
    __tablename__ = "places"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    province = Column(String(255), nullable=True)
    city = Column(String(255), nullable=True)
    address = Column(String(500), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    phone = Column(String(20), nullable=True)
    website = Column(String(500), nullable=True)
    opening_hours = Column(String(500), nullable=True)
    entry_fee = Column(String(255), nullable=True)
    cover_image = Column(String(500), nullable=True)
    average_rating = Column(Numeric(2, 1), default=0)
    total_reviews = Column(Integer, default=0)
    verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_places_category', 'category_id'),
        Index('idx_places_location', 'latitude', 'longitude'),
        Index('idx_places_verified', 'verified'),
    )
    
    # Relationships
    category = relationship("Category", back_populates="places")
    place_media = relationship("PlaceMedia", back_populates="place", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="place", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="place", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="place", cascade="all, delete-orphan")
    place_tags = relationship("PlaceTag", back_populates="place", cascade="all, delete-orphan")


# ===================== PLACE_MEDIA =====================

class PlaceMedia(Base):
    __tablename__ = "place_media"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    place_id = Column(Integer, ForeignKey("places.id", ondelete="CASCADE"), nullable=False)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    media_type = Column(String(50), nullable=False)
    file_url = Column(String(500), nullable=False)
    caption = Column(Text, nullable=True)
    ai_enhanced = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Constraints
    __table_args__ = (
        CheckConstraint("media_type IN ('image', 'video')", name='check_media_type'),
        Index('idx_place_media_place', 'place_id'),
        Index('idx_place_media_uploaded_by', 'uploaded_by'),
    )
    
    # Relationships
    place = relationship("Place", back_populates="place_media")
    uploaded_by_user = relationship("Profile", back_populates="place_media")


# ===================== REVIEWS =====================

class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    place_id = Column(Integer, ForeignKey("places.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    rating = Column(Numeric(2, 1), nullable=False)
    comment = Column(Text, nullable=True)
    helpful_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Constraints & Indexes
    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name='check_rating_range'),
        Index('idx_reviews_place', 'place_id'),
        Index('idx_reviews_user', 'user_id'),
    )
    
    # Relationships
    place = relationship("Place", back_populates="reviews")
    user = relationship("Profile", back_populates="reviews")


# ===================== FAVORITES =====================

class Favorite(Base):
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    place_id = Column(Integer, ForeignKey("places.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Constraints & Indexes
    __table_args__ = (
        UniqueConstraint('user_id', 'place_id', name='unique_user_place'),
        Index('idx_favorites_user', 'user_id'),
        Index('idx_favorites_place', 'place_id'),
    )
    
    # Relationships
    user = relationship("Profile", back_populates="favorites")
    place = relationship("Place", back_populates="favorites")


# ===================== EVENTS =====================

class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    place_id = Column(Integer, ForeignKey("places.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    event_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False)
    image_url = Column(String(500), nullable=True)
    ticket_url = Column(String(500), nullable=True)
    price = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_events_place', 'place_id'),
        Index('idx_events_date', 'event_date'),
    )
    
    # Relationships
    place = relationship("Place", back_populates="events")
    created_by_user = relationship("Profile", back_populates="events")


# ===================== PLACE_TAGS =====================

class PlaceTag(Base):
    __tablename__ = "place_tags"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    place_id = Column(Integer, ForeignKey("places.id", ondelete="CASCADE"), nullable=False)
    tag = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Constraints & Indexes
    __table_args__ = (
        UniqueConstraint('place_id', 'tag', name='unique_place_tag'),
        Index('idx_place_tags_place', 'place_id'),
        Index('idx_place_tags_tag', 'tag'),
    )
    
    # Relationships
    place = relationship("Place", back_populates="place_tags")