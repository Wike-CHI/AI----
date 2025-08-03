# -*- coding: utf-8 -*-
"""
AIterminal.cn - AI商机挖掘网站主应用
作者: 叶维哲
描述: Flask主应用文件，包含路由和基础配置
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os

# 创建Flask应用实例
app = Flask(__name__)

# 应用配置
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'  # 生产环境需要更改
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///aiterminal.db'  # 使用SQLite数据库
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化扩展
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'  # 未登录时重定向到登录页
login_manager.login_message = '请先登录以访问此页面'

# 用户模型
class User(UserMixin, db.Model):
    """用户数据模型"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    is_premium = db.Column(db.Boolean, default=False)  # 是否为付费会员
    premium_expires = db.Column(db.DateTime)  # 会员到期时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        """设置密码哈希"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def is_premium_active(self):
        """检查会员是否有效"""
        if not self.is_premium:
            return False
        if self.premium_expires and self.premium_expires < datetime.utcnow():
            return False
        return True

# 商机模型
class Opportunity(db.Model):
    """商机数据模型"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    tags = db.Column(db.String(200))  # 标签，逗号分隔
    market_size = db.Column(db.String(50))  # 市场规模
    investment_level = db.Column(db.String(20))  # 投资级别：低/中/高
    difficulty = db.Column(db.String(20))  # 难度等级：简单/中等/困难
    is_premium = db.Column(db.Boolean, default=False)  # 是否会员专享
    views = db.Column(db.Integer, default=0)  # 浏览量
    likes = db.Column(db.Integer, default=0)  # 点赞数
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# 分类模型
class Category(db.Model):
    """分类数据模型"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))
    icon = db.Column(db.String(50))  # 图标类名
    sort_order = db.Column(db.Integer, default=0)

@login_manager.user_loader
def load_user(user_id):
    """Flask-Login用户加载回调"""
    return User.query.get(int(user_id))

# 路由定义
@app.route('/')
def index():
    """首页"""
    # 获取热门商机（按浏览量排序）
    hot_opportunities = Opportunity.query.filter_by(is_premium=False).order_by(Opportunity.views.desc()).limit(6).all()
    
    # 获取分类信息
    categories = Category.query.order_by(Category.sort_order).all()
    
    # 统计数据
    stats = {
        'total_opportunities': Opportunity.query.count(),
        'total_users': User.query.count(),
        'premium_opportunities': Opportunity.query.filter_by(is_premium=True).count()
    }
    
    return render_template('index.html', 
                         opportunities=hot_opportunities, 
                         categories=categories, 
                         stats=stats)

@app.route('/opportunities')
def opportunities():
    """商机列表页"""
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    
    # 构建查询
    query = Opportunity.query
    
    # 非会员用户只能看到免费内容
    if not current_user.is_authenticated or not current_user.is_premium_active():
        query = query.filter_by(is_premium=False)
    
    # 分类筛选
    if category:
        query = query.filter_by(category=category)
    
    # 搜索功能
    if search:
        query = query.filter(Opportunity.title.contains(search) | 
                            Opportunity.description.contains(search))
    
    # 分页
    opportunities = query.order_by(Opportunity.created_at.desc()).paginate(
        page=page, per_page=12, error_out=False)
    
    categories = Category.query.all()
    
    return render_template('opportunities.html', 
                         opportunities=opportunities, 
                         categories=categories,
                         current_category=category,
                         search_query=search)

@app.route('/opportunity/<int:id>')
def opportunity_detail(id):
    """商机详情页"""
    opportunity = Opportunity.query.get_or_404(id)
    
    # 检查是否为会员专享内容
    if opportunity.is_premium:
        if not current_user.is_authenticated or not current_user.is_premium_active():
            flash('此内容为会员专享，请升级会员后查看', 'warning')
            return redirect(url_for('upgrade'))
    
    # 增加浏览量
    opportunity.views += 1
    db.session.commit()
    
    # 获取相关推荐
    related = Opportunity.query.filter(
        Opportunity.category == opportunity.category,
        Opportunity.id != opportunity.id
    ).limit(4).all()
    
    return render_template('opportunity_detail.html', 
                         opportunity=opportunity, 
                         related=related)

@app.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if request.method == 'POST':
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']
        
        # 检查用户是否已存在
        if User.query.filter_by(email=email).first():
            flash('邮箱已被注册', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(username=username).first():
            flash('用户名已被使用', 'error')
            return render_template('register.html')
        
        # 创建新用户
        user = User(email=email, username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('注册成功！请登录', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('邮箱或密码错误', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """用户登出"""
    logout_user()
    flash('已成功登出', 'info')
    return redirect(url_for('index'))

@app.route('/profile')
@login_required
def profile():
    """用户个人中心"""
    return render_template('profile.html')

@app.route('/upgrade')
def upgrade():
    """会员升级页面"""
    return render_template('upgrade.html')

@app.route('/member')
@login_required
def member_center():
    """会员中心"""
    if not current_user.is_premium_active():
        flash('请先升级为会员', 'warning')
        return redirect(url_for('upgrade'))
    
    # 获取会员专享商机
    premium_opportunities = Opportunity.query.filter_by(is_premium=True).limit(10).all()
    
    return render_template('member_center.html', 
                         opportunities=premium_opportunities)

# 初始化数据库和示例数据
def init_db():
    """初始化数据库"""
    db.create_all()
    
    # 创建示例分类
    if not Category.query.first():
        categories = [
            Category(name='AI工具', description='AI相关工具和平台', icon='fas fa-robot', sort_order=1),
            Category(name='电商零售', description='电商和零售相关商机', icon='fas fa-shopping-cart', sort_order=2),
            Category(name='教育培训', description='在线教育和培训', icon='fas fa-graduation-cap', sort_order=3),
            Category(name='健康医疗', description='健康和医疗服务', icon='fas fa-heartbeat', sort_order=4),
            Category(name='金融科技', description='金融科技创新', icon='fas fa-coins', sort_order=5),
        ]
        for category in categories:
            db.session.add(category)
    
    # 创建示例商机
    if not Opportunity.query.first():
        opportunities = [
            Opportunity(
                title='AI客服聊天机器人',
                description='基于大语言模型的智能客服系统，可以处理90%的常见客户咨询，大幅降低人工成本。',
                category='AI工具',
                tags='AI,客服,自动化',
                market_size='100亿+',
                investment_level='中',
                difficulty='中等',
                is_premium=False,
                views=156
            ),
            Opportunity(
                title='个性化AI健身教练',
                description='结合用户身体数据和运动偏好，提供个性化健身计划和实时指导的AI应用。',
                category='健康医疗',
                tags='AI,健身,个性化',
                market_size='50亿+',
                investment_level='高',
                difficulty='困难',
                is_premium=True,
                views=89
            ),
            Opportunity(
                title='AI内容创作平台',
                description='帮助自媒体创作者快速生成高质量内容的AI工具平台。',
                category='AI工具',
                tags='AI,内容创作,自媒体',
                market_size='30亿+',
                investment_level='中',
                difficulty='中等',
                is_premium=False,
                views=234
            )
        ]
        for opportunity in opportunities:
            db.session.add(opportunity)
    
    db.session.commit()
    print('数据库初始化完成！')

if __name__ == '__main__':
    # 初始化数据库
    with app.app_context():
        init_db()
    
    # 启动应用
    app.run(debug=True, host='0.0.0.0', port=5000)