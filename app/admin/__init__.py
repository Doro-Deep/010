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
        
        from app.models import ClubMember
        
        applicant = application.applicant
        
        if applicant.is_admin():
            flash('申请人已是系统管理员，保持其管理员角色', 'info')
        
        active_presidency = ClubMember.query.filter_by(
            user_id=applicant.id, 
            role='president', 
            status='active'
        ).first()
        
        if active_presidency and not applicant.is_admin():
            flash('申请人 {} 已是社团「{}」的社长，一人不能同时担任多个社团的社长'.format(
                applicant.real_name, 
                active_presidency.club.name
            ), 'danger')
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
        
        from datetime import date
        
        membership = ClubMember(
            club_id=new_club.id,
            user_id=application.applicant_id,
            role='president',
            join_date=date.today(),
            status='active'
        )
        db.session.add(membership)
        
        if not applicant.is_admin():
            applicant.role = 'club_leader'
        
        application.status = 'approved'
        application.review_comment = review_comment
        application.reviewed_by = current_user.id
        application.reviewed_at = datetime.utcnow()
        
        flash('社团申请已通过，社团「{}」已创建'.format(new_club.name), 'success')
        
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
    if status in ['pending', 'active', 'inactive', 'rejected']:
        query = query.filter_by(status=status)
    
    clubs = query.order_by(Club.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('admin/clubs.html', clubs=clubs)

@admin.route('/clubs/<int:club_id>/toggle-status', methods=['POST'])
def toggle_club_status(club_id):
    club = Club.query.get_or_404(club_id)
    new_status = request.form.get('status')
    
    if club.status == 'pending':
        flash('待审核的社团请在「社团申请审核」中处理', 'warning')
        return redirect(url_for('admin.clubs'))
    
    if club.status == 'rejected':
        flash('已拒绝的社团无法恢复，请重新申请', 'warning')
        return redirect(url_for('admin.clubs'))
    
    if new_status == 'active' and club.status == 'inactive':
        club.status = 'active'
        flash('社团「{}」已恢复活跃状态'.format(club.name), 'success')
        db.session.commit()
    elif new_status == 'inactive' and club.status == 'active':
        club.status = 'inactive'
        flash('社团「{}」已停用'.format(club.name), 'info')
        db.session.commit()
    else:
        flash('无效的状态转换', 'danger')
    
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
    
    if user.role == 'admin':
        flash('无法修改管理员「{}」的角色'.format(user.real_name), 'danger')
        return redirect(url_for('admin.users'))
    
    if new_role == 'admin':
        flash('无法将用户提升为管理员角色，请在数据库中手动设置', 'danger')
        return redirect(url_for('admin.users'))
    
    allowed_roles = ['student', 'club_leader']
    if new_role in allowed_roles and new_role != user.role:
        old_role_name = '学生' if user.role == 'student' else '社团负责人'
        new_role_name = '学生' if new_role == 'student' else '社团负责人'
        
        user.role = new_role
        db.session.commit()
        flash('用户「{}」的角色已从「{}」更新为「{}」'.format(
            user.real_name, old_role_name, new_role_name
        ), 'success')
    
    return redirect(url_for('admin.users'))
