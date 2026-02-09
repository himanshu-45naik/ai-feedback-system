from sqlalchemy.orm import Session

from ..models import Review
from .llm import analyze_review


def create_review(db: Session, rating: int, review_text: str) -> Review:
    """Run the AI analysis for a review and store both together."""
    review_text = review_text or ""
    analysis = analyze_review(rating, review_text)

    review = Review(
        rating=rating,
        review_text=review_text,
        ai_user_response=analysis["user_response"],
        ai_conclusion=analysis["conclusion"],
        ai_summary=analysis["summary"],
        ai_actions=analysis["actions"],
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


def list_reviews(db: Session) -> list[Review]:
    """All reviews, most recent first."""
    return db.query(Review).order_by(Review.created_at.desc()).all()
