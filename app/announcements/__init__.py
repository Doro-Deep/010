from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Announcement, ClubMember

announcements = Blueprint('announcements', __name__)

@announcements.route('/')
def list_all():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    from app.models import Club, User
    
    query = db.session.query(
        Announcement,
        Club.name.label('club_name'),
        User.real_name.label('creator_name')
    ).join(Club, Announcement.club_id == Club.id).join(User, Announcement.created_by == User.id)
    
    query = query.filter(Club.status == 'active').order_by(
        Announcement.is_pinned.desc(),
        Announcement.created_at.desc()
    )
    
    announcements = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('announcements/list.html', announcements=announcements)

@announcements.route('/<int:announcement_id>')
def detail(announcement_id):
    from app.models import Club, User
    
    result = db.session.query(
        Announcement,
        Club.name.label('club_name'),
        User.real_name.label('creator_name')
    ).join(Club, Announcement.club_id == Club.id).join(User, Announcement.created_by == User.id).filter(
        Announcement.id == announcement_id
    ).first()
    
    if not result:
        flash('公告不存在', 'warning')
        return redirect(url_for('announcements.list_all'))
    
    announcement, club_name, creator_name = result
    
    return render_template('announcements/detail.html', 
                          announcement=announcement,
                          club_name=club_name,
                          creator_name=creator_name)

@announcements.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    if not membership or membership.role not in ['president', 'vice_president']:
        flash('只有社团干部才能发布公告', 'danger')
        return redirect(url_for('announcements.list_all'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        is_pinned = request.form.get('is_pinned') == 'on'
        
        if not title or not content:
            flash('标题和内容不能为空', 'danger')
            return redirect(url_for('announcements.create'))
        
        announcement = Announcement(
            club_id=membership.club_id,
            title=title,
            content=content,
            is_pinned=is_pinned,
            created_by=current_user.id
        )
        
        db.session.add(announcement)
        db.session.commit()
        
        flash('公告发布成功！', 'success')
        return redirect(url_for('clubs.my_club'))
    
    return render_template('announcements/create.html', club=membership.club)

@announcements.route('/<int:announcement_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(announcement_id):
    announcement = Announcement.query.get_or_404(announcement_id)
    membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    if not membership or membership.club_id != announcement.club_id:
        flash('您无权编辑此公告', 'danger')
        return redirect(url_for('announcements.list_all'))
    
    if membership.role not in ['president', 'vice_president']:
        flash('只有社团干部才能编辑公告', 'danger')
        return redirect(url_for('announcements.list_all'))
    
    if request.method == 'POST':
        announcement.title = request.form.get('title')
        announcement.content = request.form.get('content')
        announcement.is_pinned = request.form.get('is_pinned') == 'on'
        
        db.session.commit()
        flash('公告已更新', 'success')
        return redirect(url_for('clubs.my_club'))
    
    return render_template('announcements/edit.html', announcement=announcement)

@announcements.route('/<int:announcement_id>/delete', methods=['POST'])
@login_required
def delete(announcement_id):
    announcement = Announcement.query.get_or_404(announcement_id)
    membership = ClubMember.query.filter_by(user_id=current_user.id, status='active').first()
    
    if not membership or membership.club_id != announcement.club_id:
        flash('您无权删除此公告', 'danger')
        return redirect(url_for('announcements.list_all'))
    
    if membership.role not in ['president', 'vice_president']:
        flash('只有社团干部才能删除公告', 'danger')
        return redirect(url_for('announcements.list_all'))
    
    db.session.delete(announcement)
    db.session.commit()
    
    flash('公告已删除', 'info')
    return redirect(url_for('clubs.my_club'))
