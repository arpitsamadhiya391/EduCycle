from datetime import datetime, timedelta, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db

def now():  # naive UTC, matches MySQL DATETIME
    return datetime.now(timezone.utc).replace(tzinfo=None)
iso = lambda d: d.isoformat() if d else None

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(190), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False, default='user')
    user_type = db.Column(db.String(20), default='Student')
    location = db.Column(db.String(100))
    about = db.Column(db.Text)
    status = db.Column(db.String(12), nullable=False, default='active')
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    __table_args__ = (db.CheckConstraint("role in ('user','admin')", name='ck_user_role'),)
    def set_password(self, p): self.password_hash = generate_password_hash(p)
    def check_password(self, p): return check_password_hash(self.password_hash, p)
    def to_dict(self):
        return dict(id=self.id, name=self.name, email=self.email, role=self.role, type=self.user_type, loc=self.location, about=self.about or '', status=self.status, demo=self.is_demo)

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    author = db.Column(db.String(150), nullable=False)
    isbn = db.Column(db.String(20), index=True)
    category = db.Column(db.String(40), nullable=False, index=True)
    description = db.Column(db.Text)
    book_condition = db.Column(db.String(20), nullable=False)
    book_type = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(12), nullable=False, default='available', index=True)
    location = db.Column(db.String(100), nullable=False, index=True)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    owner = db.relationship('User')
    __table_args__ = (db.CheckConstraint("status in ('available','reserved','borrowed','unavailable')", name='ck_book_status'),
                      db.CheckConstraint("book_type in ('Borrow','Lend','Donate')", name='ck_book_type'))
    def to_dict(self):  # keys match the existing frontend book objects
        return dict(id=self.id, title=self.title, author=self.author, isbn=self.isbn, cat=self.category, desc=self.description or '', cond=self.book_condition,
                    type=self.book_type, status=self.status, avail=self.status == 'available', loc=self.location, owner=self.owner.name, ownerId=self.owner_id, demo=self.is_demo, added=iso(self.created_at))

class BorrowRequest(db.Model):
    __tablename__ = 'borrow_requests'
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    days = db.Column(db.Integer, nullable=False)
    message = db.Column(db.Text)
    status = db.Column(db.String(10), nullable=False, default='pending')
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    book = db.relationship('Book')
    requester = db.relationship('User', foreign_keys=[requester_id])
    __table_args__ = (db.Index('ix_req_book_status', 'book_id', 'status'), db.CheckConstraint('days between 1 and 90', name='ck_req_days'))
    def to_dict(self):
        return dict(id=self.id, bookId=self.book_id, title=self.book.title, kind='borrow', **{'from': self.requester.name}, days=self.days, status=self.status, msg=self.message or '', date=iso(self.created_at), demo=self.is_demo)

class BorrowRecord(db.Model):
    __tablename__ = 'borrow_records'
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('borrow_requests.id'), unique=True, nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False, index=True)
    borrower_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    lender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    borrowed_at = db.Column(db.DateTime, nullable=False, default=now)
    due_date = db.Column(db.DateTime, nullable=False)
    returned_at = db.Column(db.DateTime)
    status = db.Column(db.String(10), nullable=False, default='active', index=True)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    book = db.relationship('Book')
    def to_dict(self):
        return dict(id=self.id, bookId=self.book_id, title=self.book.title, borrowerId=self.borrower_id, lenderId=self.lender_id, borrowedAt=iso(self.borrowed_at), due=iso(self.due_date),
                    returnedAt=iso(self.returned_at), status=self.status, overdue=self.status == 'active' and self.due_date < now(), demo=self.is_demo)

class PlatformSetting(db.Model):
    __tablename__ = 'platform_settings'
    key = db.Column(db.String(50), primary_key=True)
    value = db.Column(db.String(200), nullable=False)
    updated_at = db.Column(db.DateTime, default=now, onupdate=now)

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True)
    action = db.Column(db.String(60), nullable=False)
    detail = db.Column(db.String(250))
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)

class TokenBlocklist(db.Model):
    __tablename__ = 'token_blocklist'
    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(64), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)

class Wishlist(db.Model):
    __tablename__ = 'wishlists'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    book = db.relationship('Book')
    __table_args__ = (db.UniqueConstraint('user_id', 'book_id', name='uq_wish'),)

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    message = db.Column(db.String(250), nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    def to_dict(self): return dict(id=self.id, message=self.message, read=self.is_read, date=iso(self.created_at), demo=self.is_demo)

class DonationRequest(db.Model):
    __tablename__ = 'donation_requests'
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    message = db.Column(db.Text)
    status = db.Column(db.String(10), nullable=False, default='pending')
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    book = db.relationship('Book')
    requester = db.relationship('User', foreign_keys=[requester_id])
    __table_args__ = (db.Index('ix_don_book_status', 'book_id', 'status'),)
    def to_dict(self):
        return dict(id=self.id, bookId=self.book_id, title=self.book.title, kind='donate', **{'from': self.requester.name}, status=self.status, msg=self.message or '', date=iso(self.created_at), demo=self.is_demo)

class BookNeed(db.Model):
    __tablename__ = 'book_needs'
    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    author = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(40), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(10), nullable=False, default='open', index=True)
    offered_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    offered_book_id = db.Column(db.Integer, db.ForeignKey('books.id'))
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    requester = db.relationship('User', foreign_keys=[requester_id])
    offered_by = db.relationship('User', foreign_keys=[offered_by_id])
    offered_book = db.relationship('Book')
    def to_dict(self):
        return dict(id=self.id, title=self.title, author=self.author, cat=self.category, reason=self.reason, by=self.requester.name, status=self.status,
                    donor=self.offered_by.name if self.offered_by else None, offer=self.offered_book.title if self.offered_book else None, demo=self.is_demo)

class DonationRecord(db.Model):
    __tablename__ = 'donation_records'
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('donation_requests.id'), unique=True)
    need_id = db.Column(db.Integer, db.ForeignKey('book_needs.id'), unique=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    donor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    source = db.Column(db.String(10), nullable=False)
    completed_at = db.Column(db.DateTime, nullable=False, default=now)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)

class Group(db.Model):  # table is not called "groups": GROUPS is a reserved word in MySQL 8+
    __tablename__ = 'community_groups'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    location = db.Column(db.String(100), nullable=False, index=True)
    creator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    __table_args__ = (db.UniqueConstraint('is_demo', 'name', name='uq_group_name'),)

class GroupMember(db.Model):
    __tablename__ = 'group_members'
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('community_groups.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    role = db.Column(db.String(10), nullable=False, default='member')
    joined_at = db.Column(db.DateTime, nullable=False, default=now)
    user = db.relationship('User')
    __table_args__ = (db.UniqueConstraint('group_id', 'user_id', name='uq_member'),)

class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True)
    group_id = db.Column(db.Integer, db.ForeignKey('community_groups.id'), index=True)
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    sender = db.relationship('User', foreign_keys=[sender_id])
    __table_args__ = (db.CheckConstraint('(recipient_id IS NULL AND group_id IS NOT NULL) OR (recipient_id IS NOT NULL AND group_id IS NULL)', name='ck_msg_target'),)
    def to_dict(self): return {'id': self.id, 'from': self.sender.name, 'fromId': self.sender_id, 'toId': self.recipient_id, 'groupId': self.group_id, 'body': self.body, 'read': self.is_read, 'date': iso(self.created_at), 'demo': self.is_demo}

class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    reviewee_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    borrow_record_id = db.Column(db.Integer, db.ForeignKey('borrow_records.id'))
    donation_record_id = db.Column(db.Integer, db.ForeignKey('donation_records.id'))
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.String(500))
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    reviewer = db.relationship('User', foreign_keys=[reviewer_id])
    __table_args__ = (db.UniqueConstraint('reviewer_id', 'borrow_record_id', name='uq_rev_borrow'), db.UniqueConstraint('reviewer_id', 'donation_record_id', name='uq_rev_don'), db.CheckConstraint('rating BETWEEN 1 AND 5', name='ck_rating'))
    def to_dict(self): return {'id': self.id, 'by': self.reviewer.name, 'rating': self.rating, 'comment': self.comment or '', 'date': iso(self.created_at), 'demo': self.is_demo}

class Report(db.Model):
    __tablename__ = 'reports'
    id = db.Column(db.Integer, primary_key=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    target_type = db.Column(db.String(10), nullable=False)
    target_id = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(500), nullable=False)
    status = db.Column(db.String(10), nullable=False, default='open', index=True)
    resolved_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=now)
    reporter = db.relationship('User', foreign_keys=[reporter_id])
    __table_args__ = (db.CheckConstraint("target_type IN ('book','user')", name='ck_report_type'),)
    def to_dict(self): return {'id': self.id, 'kind': self.target_type, 'targetId': self.target_id, 'reason': self.reason, 'status': self.status, 'by': self.reporter.name, 'date': iso(self.created_at), 'demo': self.is_demo}
