from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models import Announcement, ClubMember, Club

admin = Blueprint('admin', __name__)

@admin.before_request
@login_required
def require_admin():
    if not current_user.is_admin():
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))

@admin.route('/')
def index():
    from app.models import User, ClubApplication
    
    total_users = User.query.count()
    active_clubs = Club.query.filter_by(status='active').count()
    pending_applications = ClubApplication.query.filter_by(status='pending').count()
    
    recent_clubs = Club.query.order_by(Club.created_at.desc()).limit(5).all()
    recent_applications = ClubApplication.query.order_by(ClubApplication.created_at.desc()).limit(5).all()
    
    return render_template('admin/index.html',
                          total_users=total_users,
                          active_clubs=active_clubs,
                          pending_applications=pending_applications,
                          recent_clubs=recent_clubs,
                          recent_applications=recent_applications)

@admin.route('/applications')
def applications():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    status = request.args.get('status', 'pending')
    
    query = ClubApplication.query
    if status in ['pending', 'approved', 'rejected']:
        query = query.filter_by(status=status)
    
    applications = query.order_by(ClubApplication.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('admin/applications.html', applications=applications, current_status=status)

@admin.route('/applications/<int:application_id>/review', methods=['POST'])
def review_application(application_id):
    application = ClubApplication.query.get_or_404(application_id)
    
    if application.status != 'pending':
        flash('该申请已被审核', 'warning')
        return redirect(url_for('admin.applications'))
    
    action = request.form.get('action')
    review_comment = request.form.get('review_comment', '')
    
    if action == 'approve':
        existing_club = Club.query.filter_by(name=application.club_name).first()
        if existing_club:
            flash('该社团名称已被使用', 'danger')
            return redirect(url_for('admin.applications'))
        
        new_club = Club(
            name=application.club_name,
            description=application.description,
            category=application.category,
            president_id=application.applicant_id,
            status='active'
        )
        
        db.session.add(new_club)
        db.session.flush()
        
        from app.models import ClubMember
        from datetime import date
        
        membership = ClubMember(
            club_id=new_club.id,
            user_id=application.applicant_id,
            role='president',
            join_date=date.today(),
            status='active'
        )
        db.session.add(membership)
        
        user = application.applicant
        user.role = 'club_leader'
        
        application.status = 'approved'
        application.review_comment = review_comment
        application.reviewed_by = current_user.id
        application.reviewed_at = datetime.utcnow()
        
        flash('社团申请已通过，社团已创建', 'success')
        
    elif action == 'reject':
        application.status = 'rejected'
        application.review_comment = review_comment
        application.reviewed_by = current_user.id
        application.reviewed_at = datetime.utcnow()
        
        flash('社团申请已拒绝', 'info')
    
    db.session.commit()
    return redirect(url_for('admin.applications'))

@admin.route('/clubs')
def clubs():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    status = request.args.get('status')
    
    query = Club.query
    if status in ['pending', 'active', 'rejected']:
        query = query.filter_by(status=status)
    
    clubs = query.order_by(Club.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('admin/clubs.html', clubs=clubs)

@admin.route('/clubs/<int:club_id>/toggle-status', methods=['POST'])
def toggle_club_status(club_id):
    club = Club.query.get_or_404(club_id)
    new_status = request.form.get('status')
    
    if new_status in ['active', 'inactive']:
        if new_status == 'inactive':
            club.status = 'rejected'
        else:
            club.status = 'active'
        
        db.session.commit()
        flash('社团状态已更新', 'success')
    
    return redirect(url_for('admin.clubs'))

@admin.route('/users')
def users():
    page = request.args.get('page', 1, type=int)
    per_page = 15
    
    from app.models import User
    users = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('admin/users.html', users=users)

@admin.route('/users/<int:user_id>/update-role', methods=['POST'])
def update_user_role(user_id):
    from app.models import User
    
    user = User.query.get_or_404(user_id)
    new_role = request.form.get('role')
    
    if new_role in ['admin', 'club_leader', 'student'] and new_role != user.role:
        user.role = new_role
        db.session.commit()
        flash('用户角色已更新', 'success')
    
    return redirect(url_for('admin.users'))
