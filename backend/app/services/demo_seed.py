from flask import current_app
from ..extensions import db
from ..models import User, Book, BorrowRequest, ActivityLog, BorrowRecord, Notification, DonationRecord, DonationRequest, BookNeed, Wishlist, Group, GroupMember, Message, Review, Report
USERS = [('Aarav Sharma', 'demo@educycle.test'), ('Riya Verma', 'riya@educycle.test'), ('Neha Joshi', 'neha@educycle.test'), ('Karan Mehta', 'karan@educycle.test')]
BOOKS = [('Introduction to Algorithms', 'T. H. Cormen', 'Engineering', 'Borrow', 'Riya Verma'), ("Gray's Anatomy for Students", 'R. Drake', 'Medical', 'Lend', 'Karan Mehta'),
         ('Concepts of Physics', 'H. C. Verma', 'Science', 'Donate', 'Aarav Sharma'), ('Higher Engineering Mathematics', 'B. S. Grewal', 'Mathematics', 'Borrow', 'Neha Joshi'),
         ('Quantitative Aptitude', 'R. S. Aggarwal', 'Competitive Exams', 'Donate', 'Karan Mehta'), ('Wings of Fire', 'A. P. J. Abdul Kalam', 'Literature', 'Lend', 'Aarav Sharma')]
def reset_demo():
    """Deletes ONLY is_demo rows, then reloads the samples. Live rows are never touched."""
    for m in (Review, Message, Report, Notification, DonationRecord, DonationRequest, BookNeed): m.query.filter_by(is_demo=True).delete()
    GroupMember.query.filter(GroupMember.group_id.in_(db.session.query(Group.id).filter_by(is_demo=True))).delete(synchronize_session=False)
    Group.query.filter_by(is_demo=True).delete()
    Wishlist.query.filter(Wishlist.book_id.in_(db.session.query(Book.id).filter_by(is_demo=True))).delete(synchronize_session=False)
    for m in (ActivityLog, BorrowRecord, BorrowRequest, Book, User): m.query.filter_by(is_demo=True).delete()
    us = {}
    for n, e in USERS:
        u = User(name=n, email=e, location='Bhopal', is_demo=True); u.set_password(current_app.config['DEMO_PASSWORD']); db.session.add(u); us[n] = u
    db.session.flush(); bs = {}
    for t, a, c, ty, o in BOOKS:
        bs[t] = Book(owner_id=us[o].id, title=t, author=a, category=c, book_type=ty, book_condition='Good', location='Bhopal', description='DEMO DATA: sample listing of %s.' % t, is_demo=True); db.session.add(bs[t])
    db.session.flush()
    db.session.add(BorrowRequest(book_id=bs['Wings of Fire'].id, requester_id=us['Riya Verma'].id, owner_id=us['Aarav Sharma'].id, days=14, message='DEMO DATA: sample request', is_demo=True))
    db.session.add(DonationRequest(book_id=bs['Concepts of Physics'].id, requester_id=us['Neha Joshi'].id, owner_id=us['Aarav Sharma'].id, message='DEMO DATA: sample request', is_demo=True))
    db.session.add(BookNeed(requester_id=us['Neha Joshi'].id, title='Organic Chemistry', author='Morrison & Boyd', category='Science', reason='DEMO DATA: sample request for a book', is_demo=True))
    gp = Group(name='Bhopal Book Lovers', description='DEMO DATA: sample community group', location='Bhopal', creator_id=us['Aarav Sharma'].id, is_demo=True); db.session.add(gp); db.session.flush()
    db.session.add_all([GroupMember(group_id=gp.id, user_id=us['Aarav Sharma'].id, role='admin'), GroupMember(group_id=gp.id, user_id=us['Riya Verma'].id)])
    db.session.add(Message(sender_id=us['Riya Verma'].id, group_id=gp.id, body='DEMO DATA: welcome to the group!', is_demo=True))
    db.session.commit()
