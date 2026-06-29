"""
Pydantic schemas for request/response validation
Matches the SQLAlchemy models exactly
"""

from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
import uuid


# ===================== PROFILE SCHEMAS =====================

class ProfileBase(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = 'Zambia'


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(BaseModel):
    username: Optional[str] = None
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None


class ProfileResponse(ProfileBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ===================== CATEGORY SCHEMAS =====================

class CategoryBase(BaseModel):
    name: str
    icon: Optional[str] = None
    description: Optional[str] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    description: Optional[str] = None


class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ===================== PLACE SCHEMAS =====================

class PlaceBase(BaseModel):
    category_id: int
    name: str
    description: Optional[str] = None
    province: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None
    latitude: float
    longitude: float
    phone: Optional[str] = None
    website: Optional[str] = None
    opening_hours: Optional[str] = None
    entry_fee: Optional[str] = None
    cover_image: Optional[str] = None
    verified: Optional[bool] = False


class PlaceCreate(PlaceBase):
    pass


class PlaceUpdate(BaseModel):
    category_id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    province: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    opening_hours: Optional[str] = None
    entry_fee: Optional[str] = None
    cover_image: Optional[str] = None
    verified: Optional[bool] = None


class PlaceResponse(PlaceBase):
    id: int
    average_rating: Optional[Decimal] = None
    total_reviews: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PlaceDetailResponse(PlaceResponse):
    category: Optional[CategoryResponse] = None
    place_media: List['PlaceMediaResponse'] = []
    reviews: List['ReviewResponse'] = []
    favorites: List['FavoriteResponse'] = []
    events: List['EventResponse'] = []
    place_tags: List['PlaceTagResponse'] = []


# ===================== PLACE_MEDIA SCHEMAS =====================

class PlaceMediaBase(BaseModel):
    place_id: int
    media_type: str
    file_url: str
    caption: Optional[str] = None
    ai_enhanced: Optional[bool] = False
    
    @validator('media_type')
    def validate_media_type(cls, v):
        if v not in ['image', 'video']:
            raise ValueError('media_type must be image or video')
        return v


class PlaceMediaCreate(PlaceMediaBase):
    uploaded_by: Optional[uuid.UUID] = None


class PlaceMediaUpdate(BaseModel):
    caption: Optional[str] = None
    ai_enhanced: Optional[bool] = None


class PlaceMediaResponse(PlaceMediaBase):
    id: int
    uploaded_by: Optional[uuid.UUID] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# ===================== REVIEW SCHEMAS =====================

class ReviewBase(BaseModel):
    place_id: int
    rating: float
    comment: Optional[str] = None
    
    @validator('rating')
    def validate_rating(cls, v):
        if v < 1 or v > 5:
            raise ValueError('rating must be between 1 and 5')
        return v


class ReviewCreate(ReviewBase):
    user_id: uuid.UUID


class ReviewUpdate(BaseModel):
    rating: Optional[float] = None
    comment: Optional[str] = None


class ReviewResponse(ReviewBase):
    id: int
    user_id: uuid.UUID
    helpful_count: int
    created_at: datetime
    updated_at: datetime
    user: Optional[ProfileResponse] = None
    
    class Config:
        from_attributes = True


# ===================== FAVORITE SCHEMAS =====================

class FavoriteBase(BaseModel):
    user_id: uuid.UUID
    place_id: int


class FavoriteCreate(FavoriteBase):
    pass


class FavoriteResponse(FavoriteBase):
    id: int
    created_at: datetime
    place: Optional[PlaceResponse] = None
    
    class Config:
        from_attributes = True


# ===================== EVENT SCHEMAS =====================

class EventBase(BaseModel):
    place_id: int
    name: str
    description: Optional[str] = None
    event_date: datetime
    end_date: Optional[datetime] = None
    image_url: Optional[str] = None
    ticket_url: Optional[str] = None
    price: Optional[str] = None


class EventCreate(EventBase):
    created_by: uuid.UUID


class EventUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    image_url: Optional[str] = None
    ticket_url: Optional[str] = None
    price: Optional[str] = None


class EventResponse(EventBase):
    id: int
    created_by: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ===================== PLACE_TAG SCHEMAS =====================

class PlaceTagBase(BaseModel):
    place_id: int
    tag: str


class PlaceTagCreate(PlaceTagBase):
    pass


class PlaceTagResponse(PlaceTagBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ===================== AUTHENTICATION SCHEMAS =====================

class UserSignup(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[ProfileResponse] = None


class TokenData(BaseModel):
    user_id: Optional[uuid.UUID] = None


# ===================== COMMON SCHEMAS =====================

class ErrorResponse(BaseModel):
    error: str
    status_code: int
    detail: Optional[str] = None


class SuccessResponse(BaseModel):
    message: str
    data: Optional[dict] = None


# Update forward references
PlaceDetailResponse.model_rebuild()