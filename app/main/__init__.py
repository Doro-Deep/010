from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.models import Club, Activity, Announcement

main = Blueprint('main', __name__)

@main.route('/')
def index():
    active_clubs = Club.query.filter_by(status='active').limit(6).all()
    published_activities = Activity.query.filter_by(status='published').order_by(Activity.start_time.desc()).limit(6).all()
    
    pinned_announcements = Announcement.query.filter_by(is_pinned=True).order_by(Announcement.created_at.desc()).limit(5).all()
    
    return render_template('index.html', 
                          clubs=active_clubs, 
                          activities=published_activities,
                          announcements=pinned_announcements)

@main.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_admin():
        return redirect(url_for('admin.index'))
    elif current_user.is_club_leader():
        return redirect(url_for('clubs.my_club'))
    else:
        return redirect(url_for('clubs.list_all'))
