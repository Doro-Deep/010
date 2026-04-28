from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from datetime import date
from app import db
from app.models import Club, ClubApplication, ClubMember, User

clubs = Blueprint('clubs', __name__)

def get_club_categories():
    return [
        '学术科技', '文化艺术', '体育运动', '志愿服务',
        '创新创业', '兴趣爱好', '社会公益', '其他'
    ]

@clubs.route('/')
def list_all():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    
    clubs = Club.query.filter_by(status='active').paginate(page=page, per_page=per_page, error_out=False)
    return render_template('clubs/list.html', clubs=clubs, categories=get_club_categories())

@clubs.route('/<int:club_id>')
def detail(club_id):
    club = Club.query.get_or_404(club_id)
    
    if club.status != 'active' and not current_user.is_authenticated:
        flash('该社团不存在或尚未审核通过', 'warning')
        return redirect(url_for('clubs.list_all'))
    
    members = club.get_active_members()
    return render_template('clubs/detail.html', club=club, members=members)

@clubs.route('/apply', methods=['GET', 'POST'])
@login_required
def apply():
    if ClubApplication.query.filter_by(applicant_id=current_user.id, status='pending').first():
        flash('您已有一个待审核的社团申请', 'warning')
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        club_name = request.form.get('club_name')
        description = request.form.get('description')
        category = request.form.get('category')
        contact_phone = request.form.get('contact_phone')
        
        if Club.query.filter_by(name=club_name).first():
            flash('该社团名称已被使用', 'danger')
            return redirect(url_for('clubs.apply'))
        
        if ClubApplication.query.filter_by(club_name=club_name, status='pending').first():
            flash('该社团名称已有待审核的申请', 'danger')
            return redirect(url_for('clubs.apply'))
        
        application = ClubApplication(
            club_name=club_name,
            description=description,
            category=category,
            applicant_id=current_user.id,
            applicant_name=current_user.real_name,
            student_id=current_user.student_id,
            contact_phone=contact_phone,
            status='pending'
        )
        
        db.session.add(application)
        db.session.commit()
        
        flash('社团申请已提交，请等待管理员审核', 'success')
        return redirect(url_for('main.dashboard'))
    
    return render_template('clubs/apply.html', categories=get_club_categories())

@clubs.route('/my-club')
@login_required
def my_club():
    membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    if not membership:
        flash('您尚未加入任何社团', 'warning')
        return redirect(url_for('clubs.list_all'))
    
    club = membership.club
    members = club.get_active_members()
    return render_template('clubs/manage.html', club=club, membership=membership, members=members)

@clubs.route('/join/<int:club_id>', methods=['POST'])
@login_required
def join(club_id):
    club = Club.query.get_or_404(club_id)
    
    if club.status != 'active':
        flash('该社团尚未审核通过，无法加入', 'warning')
        return redirect(url_for('clubs.list_all'))
    
    if ClubMember.query.filter_by(club_id=club_id, user_id=current_user.id).first():
        flash('您已是该社团成员', 'info')
        return redirect(url_for('clubs.detail', club_id=club_id))
    
    membership = ClubMember(
        club_id=club_id,
        user_id=current_user.id,
        role='member',
        join_date=date.today(),
        status='active'
    )
    
    db.session.add(membership)
    db.session.commit()
    
    flash('成功加入社团！', 'success')
    return redirect(url_for('clubs.detail', club_id=club_id))

@clubs.route('/leave/<int:club_id>', methods=['POST'])
@login_required
def leave(club_id):
    membership = ClubMember.query.filter_by(club_id=club_id, user_id=current_user.id, status='active').first()
    
    if not membership:
        flash('您不是该社团成员', 'warning')
        return redirect(url_for('clubs.list_all'))
    
    if membership.role == 'president':
        flash('社长不能退出社团，请先转让社长职位', 'danger')
        return redirect(url_for('clubs.my_club'))
    
    membership.status = 'inactive'
    db.session.commit()
    
    flash('您已退出该社团', 'info')
    return redirect(url_for('clubs.list_all'))

@clubs.route('/members')
@login_required
def members():
    membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    if not membership:
        flash('您尚未加入任何社团', 'warning')
        return redirect(url_for('clubs.list_all'))
    
    club = membership.club
    members = ClubMember.query.filter_by(club_id=club.id, status='active').all()
    
    return render_template('clubs/members.html', club=club, members=members, current_membership=membership)

@clubs.route('/members/<int:member_id>/update-role', methods=['POST'])
@login_required
def update_member_role(member_id):
    current_membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    if not current_membership or current_membership.role != 'president':
        flash('只有社长才能修改成员职位', 'danger')
        return redirect(url_for('clubs.members'))
    
    target_membership = ClubMember.query.get_or_404(member_id)
    
    if target_membership.club_id != current_membership.club_id:
        flash('您无权修改其他社团的成员', 'danger')
        return redirect(url_for('clubs.members'))
    
    new_role = request.form.get('role')
    if new_role not in ['vice_president', 'member']:
        flash('无效的职位', 'danger')
        return redirect(url_for('clubs.members'))
    
    target_membership.role = new_role
    db.session.commit()
    
    flash('成员职位已更新', 'success')
    return redirect(url_for('clubs.members'))

@clubs.route('/members/<int:member_id>/remove', methods=['POST'])
@login_required
def remove_member(member_id):
    current_membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    if not current_membership or current_membership.role != 'president':
        flash('只有社长才能移除成员', 'danger')
        return redirect(url_for('clubs.members'))
    
    target_membership = ClubMember.query.get_or_404(member_id)
    
    if target_membership.club_id != current_membership.club_id:
        flash('您无权移除其他社团的成员', 'danger')
        return redirect(url_for('clubs.members'))
    
    if target_membership.role == 'president':
        flash('不能移除社长', 'danger')
        return redirect(url_for('clubs.members'))
    
    target_membership.status = 'removed'
    db.session.commit()
    
    flash('成员已从社团移除', 'success')
    return redirect(url_for('clubs.members'))
