from ..models import Book, BorrowRecord, DonationRecord, Review
BADGES = [(200, 'Book Champion'), (100, 'Knowledge Sharer'), (50, 'Active Contributor'), (10, 'First Steps')]
def ecopoints(uid):
    """Derived from existing records, so nothing is stored twice: lend 10, borrow+return 5, donate 20, receive 5, list 2, review 2."""
    parts = dict(lent=BorrowRecord.query.filter_by(lender_id=uid, status='returned').count(), borrowed=BorrowRecord.query.filter_by(borrower_id=uid, status='returned').count(),
                 donated=DonationRecord.query.filter_by(donor_id=uid).count(), received=DonationRecord.query.filter_by(recipient_id=uid).count(),
                 listed=Book.query.filter_by(owner_id=uid).count(), reviews=Review.query.filter_by(reviewer_id=uid).count())
    pts = 10 * parts['lent'] + 5 * parts['borrowed'] + 20 * parts['donated'] + 5 * parts['received'] + 2 * parts['listed'] + 2 * parts['reviews']
    return dict(points=pts, badge=next((n for t, n in BADGES if pts >= t), None), breakdown=parts)
