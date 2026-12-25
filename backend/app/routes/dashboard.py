from flask import Blueprint, jsonify, g
from ..models import Book, BorrowRequest, BorrowRecord, DonationRequest, DonationRecord, BookNeed, Wishlist, Notification, User
from ..utils import in_demo, auth_required
bp = Blueprint('dashboard', __name__, url_prefix='/api')

@bp.get('/dashboard')
@auth_required(write=False)
def dashboard():
    uid, d = g.user.id, in_demo()
    borrowing = BorrowRecord.query.filter_by(borrower_id=uid, status='active', is_demo=d).order_by(BorrowRecord.due_date).all()
    lent = BorrowRecord.query.filter_by(lender_id=uid, status='active', is_demo=d).order_by(BorrowRecord.due_date).all()
    return jsonify(user=g.user.to_dict(), books_listed=Book.query.filter_by(owner_id=uid, is_demo=d).count(),
        pending_borrow_requests=BorrowRequest.query.filter_by(owner_id=uid, status='pending', is_demo=d).count(),
        pending_donation_requests=DonationRequest.query.filter_by(owner_id=uid, status='pending', is_demo=d).count(),
        active_borrowings=[r.to_dict() for r in borrowing], lent=[r.to_dict() for r in lent],
        upcoming_returns=[r.to_dict() for r in sorted(borrowing + lent, key=lambda r: r.due_date)[:5]],
        donations_given=DonationRecord.query.filter_by(donor_id=uid, is_demo=d).count(), donations_received=DonationRecord.query.filter_by(recipient_id=uid, is_demo=d).count(),
        wishlist_count=Wishlist.query.join(Book).filter(Wishlist.user_id == uid, Book.is_demo == d).count(),
        unread_notifications=Notification.query.filter_by(user_id=uid, is_demo=d, is_read=False).count())

@bp.get('/impact')  # public social-impact numbers for the current mode only
def impact():
    d = in_demo()
    return jsonify(books_listed=Book.query.filter_by(is_demo=d).count(), members=User.query.filter_by(is_demo=d).count(),
        borrowings_completed=BorrowRecord.query.filter_by(is_demo=d, status='returned').count(), donations_completed=DonationRecord.query.filter_by(is_demo=d).count(),
        open_book_requests=BookNeed.query.filter_by(is_demo=d, status='open').count())
