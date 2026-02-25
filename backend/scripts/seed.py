"""Seed the database with sample reviews, each run through the real AI pipeline.

Run from backend/:
    python -m scripts.seed            # add the samples
    python -m scripts.seed --reset    # delete all reviews (local DB only), then add the samples
"""
import argparse
import sys

from sqlalchemy import text

from app import models  # noqa: F401  (registers tables on Base)
from app.db import Base, SessionLocal, engine
from app.services.reviews import create_review

LOCAL_HOSTS = {None, "", "localhost", "127.0.0.1", "::1"}

SAMPLES = [
    (5, "Absolutely love the shirt. Fabric is soft, stitching is clean and it arrived two days early."),
    (4, "Good quality for the price, but the sizing runs a bit small. Had to exchange for a larger size."),
    (3, "Product is okay. Colour looked brighter on the website than in person. Checkout was smooth though."),
    (2, "Shirt shrank noticeably after the first wash even though I followed the care label instructions."),
    (1, "Terrible experience. Package arrived torn, shirt had a stain, and support never replied to my email."),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reset", action="store_true", help="delete all reviews and restart ids before seeding")
    args = parser.parse_args()

    if args.reset and engine.url.host not in LOCAL_HOSTS:
        print(f"Refusing --reset: DATABASE_URL points at '{engine.url.host}', not a local database.")
        return 1

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if args.reset:
            db.execute(text("TRUNCATE reviews RESTART IDENTITY"))
            db.commit()
            print("Cleared reviews table.")

        for rating, review_text in SAMPLES:
            review = create_review(db, rating, review_text)
            print(f"#{review.id}  rating={review.rating}  ->  {review.ai_conclusion}")
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
