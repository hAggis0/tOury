"""
Reviews endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Review, Place
from app.schemas import ReviewResponse, ReviewCreate, ReviewUpdate
from app.auth import get_current_user_id
from typing import List
import uuid

router = APIRouter(
    prefix="/api/reviews",
    tags=["reviews"],
)


# ===================== GET ENDPOINTS =====================

@router.get("/place/{place_id}", response_model=List[ReviewResponse])
def get_place_reviews(
    place_id: int,
    db: Session = Depends(get_db)
):
    """Get all reviews for a place"""
    
    # Verify place exists
    place = db.query(Place).filter(Place.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    reviews = db.query(Review).filter(
        Review.place_id == place_id
    ).order_by(Review.created_at.desc()).all()
    
    return reviews


@router.get("/{review_id}", response_model=ReviewResponse)
def get_review(
    review_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific review"""
    review = db.query(Review).filter(Review.id == review_id).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    return review


@router.get("/user/{user_id}", response_model=List[ReviewResponse])
def get_user_reviews(
    user_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    """Get all reviews written by a user"""
    reviews = db.query(Review).filter(
        Review.user_id == user_id
    ).order_by(Review.created_at.desc()).all()
    
    return reviews


# ===================== CREATE ENDPOINTS =====================

@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def create_review(
    review: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Create a new review"""
    
    # Verify place exists
    place = db.query(Place).filter(Place.id == review.place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    # Check if user already reviewed this place
    existing = db.query(Review).filter(
        (Review.place_id == review.place_id) &
        (Review.user_id == current_user)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already reviewed this place"
        )
    
    # Create review with current user
    db_review = Review(
        place_id=review.place_id,
        user_id=current_user,
        rating=review.rating,
        comment=review.comment
    )
    
    db.add(db_review)
    
    # Update place average rating and review count
    place.total_reviews += 1
    
    # Recalculate average rating
    all_reviews = db.query(Review).filter(Review.place_id == review.place_id).all()
    avg_rating = sum([float(r.rating) for r in all_reviews]) / len(all_reviews)
    place.average_rating = avg_rating
    
    db.commit()
    db.refresh(db_review)
    
    return db_review


# ===================== UPDATE ENDPOINTS =====================

@router.put("/{review_id}", response_model=ReviewResponse)
def update_review(
    review_id: int,
    review_update: ReviewUpdate,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Update a review (only by the author)"""
    db_review = db.query(Review).filter(Review.id == review_id).first()
    
    if not db_review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    # Verify ownership
    if db_review.user_id != current_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit your own reviews"
        )
    
    # Update fields
    update_data = review_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_review, field, value)
    
    # Recalculate place rating if rating changed
    if "rating" in update_data:
        place = db.query(Place).filter(Place.id == db_review.place_id).first()
        all_reviews = db.query(Review).filter(Review.place_id == db_review.place_id).all()
        avg_rating = sum([float(r.rating) for r in all_reviews]) / len(all_reviews)
        place.average_rating = avg_rating
    
    db.commit()
    db.refresh(db_review)
    
    return db_review


# ===================== DELETE ENDPOINTS =====================

@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Delete a review (only by the author)"""
    db_review = db.query(Review).filter(Review.id == review_id).first()
    
    if not db_review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    # Verify ownership
    if db_review.user_id != current_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own reviews"
        )
    
    # Update place stats
    place = db.query(Place).filter(Place.id == db_review.place_id).first()
    place.total_reviews -= 1
    
    # Recalculate average rating
    all_reviews = db.query(Review).filter(Review.place_id == db_review.place_id).all()
    if len(all_reviews) > 1:
        avg_rating = sum([float(r.rating) for r in all_reviews if r.id != review_id]) / (len(all_reviews) - 1)
        place.average_rating = avg_rating
    else:
        place.average_rating = 0
    
    db.delete(db_review)
    db.commit()
    
    return None


# ===================== HELPFUL ENDPOINTS =====================

@router.post("/{review_id}/helpful")
def mark_review_helpful(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Mark a review as helpful"""
    review = db.query(Review).filter(Review.id == review_id).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    review.helpful_count += 1
    db.commit()
    db.refresh(review)
    
    return {"message": "Marked as helpful", "helpful_count": review.helpful_count}