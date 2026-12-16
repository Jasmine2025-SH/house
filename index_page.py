from flask import Blueprint, render_template, request
from models import House, Recommend, User

# 创建蓝图，蓝图的名称为包的名称index_page
index_page = Blueprint('index_page', __name__)

# 首页每个列表每页展示的记录数
PER_PAGE = 10


@index_page.route('/')
def index():
    """
    首页只保留四件事：登录、注册（导航栏）+ 房源列表、推荐列表、用户列表
    三个列表各自分页，每一行提供 查看 / 修改 / 删除 操作，
    房源列表与推荐列表额外提供 新增 入口。
    """
    house_p = House.query.order_by(House.publish_time.desc()).paginate(
        page=request.args.get('hp', 1, type=int),
        per_page=PER_PAGE, error_out=False)
    recommend_p = Recommend.query.order_by(Recommend.id).paginate(
        page=request.args.get('rp', 1, type=int),
        per_page=PER_PAGE, error_out=False)
    user_p = User.query.order_by(User.id).paginate(
        page=request.args.get('up', 1, type=int),
        per_page=PER_PAGE, error_out=False)

    return render_template('index.html',
                           num=House.query.count(),
                           house_page=house_p,
                           recommend_page=recommend_p,
                           user_page=user_p,
                           msg=request.args.get('msg', ''))
