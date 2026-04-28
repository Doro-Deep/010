from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50), nullable=False)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    role = db.Column(db.Enum('admin', 'club_leader', 'student'), default='student')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    club_memberships = db.relationship('ClubMember', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    club_applications = db.relationship('ClubApplication', backref='applicant', lazy='dynamic', foreign_keys='ClubApplication.applicant_id')
    reviewed_applications = db.relationship('ClubApplication', backref='reviewer', lazy='dynamic', foreign_keys='ClubApplication.reviewed_by')
    created_activities = db.relationship('Activity', backref='creator', lazy='dynamic')
    activity_registrations = db.relationship('ActivityRegistration', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    created_announcements = db.relationship('Announcement', backref='creator', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_club_leader(self):
        return self.role == 'club_leader'
    
    def is_student(self):
        return self.role == 'student'
    
    def get_club(self):
        membership = ClubMember.query.filter_by(user_id=self.id, status='active').first()
        if membership:
            return membership.club
        return None

class Club(db.Model):
    __tablename__ = 'clubs'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50), nullable=False)
    logo_url = db.Column(db.String(255))
    president_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    status = db.Column(db.Enum('pending', 'active', 'inactive', 'rejected'), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    president = db.relationship('User', backref='president_club', uselist=False)
    members = db.relationship('ClubMember', backref='club', lazy='dynamic', cascade='all, delete-orphan')
    activities = db.relationship('Activity', backref='club', lazy='dynamic', cascade='all, delete-orphan')
    announcements = db.relationship('Announcement', backref='club', lazy='dynamic', cascade='all, delete-orphan')
    
    def get_active_members(self):
        return self.members.filter_by(status='active').all()
    
    def get_member_count(self):
        return self.members.filter_by(status='active').count()

class ClubApplication(db.Model):
    __tablename__ = 'club_applications'
    
    id = db.Column(db.Integer, primary_key=True)
    club_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50), nullable=False)
    applicant_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    applicant_name = db.Column(db.String(50), nullable=False)
    student_id = db.Column(db.String(20), nullable=False)
    contact_phone = db.Column(db.String(20))
    status = db.Column(db.Enum('pending', 'approved', 'rejected'), default='pending')
    review_comment = db.Column(db.Text)
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    reviewed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ClubMember(db.Model):
    __tablename__ = 'club_members'
    
    id = db.Column(db.Integer, primary_key=True)
    club_id = db.Column(db.Integer, db.ForeignKey('clubs.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    role = db.Column(db.Enum('president', 'vice_president', 'member'), default='member')
    join_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.Enum('active', 'inactive', 'removed'), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('club_id', 'user_id', name='unique_club_user'),
    )

class Activity(db.Model):
    __tablename__ = 'activities'
    
    id = db.Column(db.Integer, primary_key=True)
    club_id = db.Column(db.Integer, db.ForeignKey('clubs.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    max_participants = db.Column(db.Integer, default=100)
    current_participants = db.Column(db.Integer, default=0)
    status = db.Column(db.Enum('draft', 'published', 'ongoing', 'ended'), default='draft')
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    registrations = db.relationship('ActivityRegistration', backref='activity', lazy='dynamic', cascade='all, delete-orphan')
    
    def get_available_spots(self):
        return self.max_participants - self.current_participants
    
    def is_user_registered(self, user_id):
        return ActivityRegistration.query.filter_by(
            activity_id=self.id, 
            user_id=user_id,
            status='registered'
        ).first() is not None

class ActivityRegistration(db.Model):
    __tablename__ = 'activity_registrations'
    
    id = db.Column(db.Integer, primary_key=True)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    registration_time = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum('registered', 'attended', 'cancelled'), default='registered')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('activity_id', 'user_id', name='unique_activity_user'),
    )

class Announcement(db.Model):
    __tablename__ = 'announcements'
    
    id = db.Column(db.Integer, primary_key=True)
    club_id = db.Column(db.Integer, db.ForeignKey('clubs.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_pinned = db.Column(db.Boolean, default=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
