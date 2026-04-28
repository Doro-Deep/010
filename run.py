from app import create_app, db
from app.models import User, Club, Activity, Announcement, ClubApplication, ClubMember, ActivityRegistration
from flask_migrate import Migrate
import os

app = create_app(os.getenv('FLASK_ENV', 'default'))
migrate = Migrate(app, db)

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Club': Club,
        'Activity': Activity,
        'Announcement': Announcement,
        'ClubApplication': ClubApplication,
        'ClubMember': ClubMember,
        'ActivityRegistration': ActivityRegistration
    }

@app.cli.command()
def init_db():
    """初始化数据库"""
    db.create_all()
    print('数据库初始化完成！')

@app.cli.command()
def create_admin():
    """创建管理员用户"""
    from werkzeug.security import generate_password_hash
    
    admin = User(
        username='admin',
        password_hash=generate_password_hash('admin123'),
        real_name='系统管理员',
        student_id='ADMIN001',
        email='admin@club.edu',
        role='admin'
    )
    
    db.session.add(admin)
    db.session.commit()
    print('管理员用户创建成功！')
    print('用户名: admin')
    print('密码: admin123')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
