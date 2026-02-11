from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..db import get_db
from ..schemas import ReviewCreate, ReviewResponse
from ..services.reviews import create_review, list_reviews

router = APIRouter()


@router.post("/submit-review", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def submit_review(data: ReviewCreate, db: Session = Depends(get_db)):
    """
    Submit a customer review with AI-powered analysis

    - **rating**: Integer between 1-5
    - **review_text**: Optional text (10-5000 characters if provided)
    """
    try:
        return create_review(db, data.rating, data.review_text)
    except Exception as e:
        db.rollback()
        print(f"ERROR in submit_review: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process review. Please try again later.",
        )


@router.get("/admin/reviews")
def get_reviews(db: Session = Depends(get_db)):
    """
    Retrieve all reviews for admin dashboard

    Returns reviews ordered by most recent first
    """
    try:
        return list_reviews(db)
    except Exception as e:
        print(f"ERROR in get_reviews: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve reviews",
        )
