from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models import Activity, ActivityRegistration, Club, ClubMember

activities = Blueprint('activities', __name__)

@activities.route('/')
def list_all():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    activities = Activity.query.filter_by(status='published').order_by(
        Activity.start_time.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('activities/list.html', activities=activities)

@activities.route('/<int:activity_id>')
def detail(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    
    if activity.status != 'published' and not current_user.is_authenticated:
        flash('该活动不存在或尚未发布', 'warning')
        return redirect(url_for('activities.list_all'))
    
    is_registered = False
    if current_user.is_authenticated:
        is_registered = activity.is_user_registered(current_user.id)
    
    registrations = ActivityRegistration.query.filter_by(
        activity_id=activity_id,
        status='registered'
    ).all()
    
    return render_template('activities/detail.html', 
                          activity=activity, 
                          is_registered=is_registered,
                          registrations=registrations)

@activities.route('/my')
@login_required
def my_activities():
    membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    my_registrations = ActivityRegistration.query.filter_by(
        user_id=current_user.id,
        status='registered'
    ).all()
    
    managed_activities = []
    if membership and membership.role in ['president', 'vice_president']:
        managed_activities = Activity.query.filter_by(
            club_id=membership.club_id
        ).order_by(Activity.created_at.desc()).all()
    
    return render_template('activities/my.html', 
                          my_registrations=my_registrations,
                          managed_activities=managed_activities)

@activities.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    if not membership or membership.role not in ['president', 'vice_president']:
        flash('只有社团干部才能发布活动', 'danger')
        return redirect(url_for('activities.list_all'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        location = request.form.get('location')
        start_time = request.form.get('start_time')
        end_time = request.form.get('end_time')
        max_participants = request.form.get('max_participants', 100, type=int)
        status = request.form.get('status', 'draft')
        
        try:
            start_time_obj = datetime.strptime(start_time, '%Y-%m-%dT%H:%M')
            end_time_obj = datetime.strptime(end_time, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('时间格式错误', 'danger')
            return redirect(url_for('activities.create'))
        
        if end_time_obj <= start_time_obj:
            flash('结束时间必须晚于开始时间', 'danger')
            return redirect(url_for('activities.create'))
        
        activity = Activity(
            club_id=membership.club_id,
            title=title,
            description=description,
            location=location,
            start_time=start_time_obj,
            end_time=end_time_obj,
            max_participants=max_participants,
            current_participants=0,
            status=status,
            created_by=current_user.id
        )
        
        db.session.add(activity)
        db.session.commit()
        
        if status == 'published':
            flash('活动已发布成功！', 'success')
        else:
            flash('活动已保存为草稿', 'success')
        
        return redirect(url_for('activities.my_activities'))
    
    return render_template('activities/create.html', club=membership.club)

@activities.route('/<int:activity_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    if not membership or membership.club_id != activity.club_id:
        flash('您无权编辑此活动', 'danger')
        return redirect(url_for('activities.list_all'))
    
    if membership.role not in ['president', 'vice_president']:
        flash('只有社团干部才能编辑活动', 'danger')
        return redirect(url_for('activities.list_all'))
    
    if request.method == 'POST':
        activity.title = request.form.get('title')
        activity.description = request.form.get('description')
        activity.location = request.form.get('location')
        
        try:
            activity.start_time = datetime.strptime(request.form.get('start_time'), '%Y-%m-%dT%H:%M')
            activity.end_time = datetime.strptime(request.form.get('end_time'), '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('时间格式错误', 'danger')
            return redirect(url_for('activities.edit', activity_id=activity_id))
        
        activity.max_participants = request.form.get('max_participants', 100, type=int)
        activity.status = request.form.get('status', 'draft')
        
        db.session.commit()
        flash('活动已更新', 'success')
        return redirect(url_for('activities.my_activities'))
    
    return render_template('activities/edit.html', activity=activity)

@activities.route('/<int:activity_id>/register', methods=['POST'])
@login_required
def register(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    
    if activity.status != 'published':
        flash('该活动尚未发布，无法报名', 'warning')
        return redirect(url_for('activities.list_all'))
    
    if activity.is_user_registered(current_user.id):
        flash('您已报名此活动', 'info')
        return redirect(url_for('activities.detail', activity_id=activity_id))
    
    if activity.get_available_spots() <= 0:
        flash('活动名额已满', 'warning')
        return redirect(url_for('activities.detail', activity_id=activity_id))
    
    registration = ActivityRegistration(
        activity_id=activity_id,
        user_id=current_user.id,
        status='registered'
    )
    
    activity.current_participants += 1
    
    db.session.add(registration)
    db.session.commit()
    
    flash('报名成功！', 'success')
    return redirect(url_for('activities.detail', activity_id=activity_id))

@activities.route('/<int:activity_id>/cancel', methods=['POST'])
@login_required
def cancel_registration(activity_id):
    registration = ActivityRegistration.query.filter_by(
        activity_id=activity_id,
        user_id=current_user.id,
        status='registered'
    ).first()
    
    if not registration:
        flash('您未报名此活动', 'warning')
        return redirect(url_for('activities.list_all'))
    
    activity = Activity.query.get_or_404(activity_id)
    registration.status = 'cancelled'
    activity.current_participants -= 1
    
    db.session.commit()
    
    flash('已取消报名', 'info')
    return redirect(url_for('activities.my_activities'))
