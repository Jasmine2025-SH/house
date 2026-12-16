from flask import Blueprint, render_template, request, redirect, url_for

from models import House, User, Recommend
from settings import db

# 创建推荐列表（用户浏览记录）蓝图，统一使用 /recommend 前缀
recommend_page = Blueprint('recommend_page', __name__)


def options():
    """新增/修改表单需要的下拉选项：全部用户 + 全部房源"""
    users = User.query.order_by(User.id).all()
    houses = House.query.order_by(House.id).all()
    return users, houses


def read_form():
    """
    推荐记录只需填写 用户 / 房源 / 浏览次数，
    title、address、block 依据所选房源自动回填，保证与房源表口径一致。
    """
    house = House.query.get(request.form.get('house_id', type=int))
    return {
        'user_id': request.form.get('user_id', type=int),
        'house_id': house.id if house else None,
        'title': house.title if house else '',
        'address': house.address if house else '',
        'block': house.block if house else '',
        'score': request.form.get('score', type=int) or 1,
    }


@recommend_page.route('/add', methods=['GET', 'POST'])
def add():
    """推荐列表 -> 新增"""
    if request.method == 'POST':
        data = read_form()
        if data['user_id'] is None or data['house_id'] is None:
            users, houses = options()
            return render_template('recommend_form.html', title='新增推荐记录',
                                   record=None, users=users, houses=houses,
                                   err='请选择用户和房源！')
        db.session.add(Recommend(**data))
        db.session.commit()
        return redirect(url_for('index_page.index', msg='推荐记录新增成功！'))
    users, houses = options()
    return render_template('recommend_form.html', title='新增推荐记录',
                           record=None, users=users, houses=houses, err='')


@recommend_page.route('/edit/<int:rid>', methods=['GET', 'POST'])
def edit(rid):
    """推荐列表每一行 -> 修改"""
    record = Recommend.query.get_or_404(rid)
    if request.method == 'POST':
        data = read_form()
        if data['user_id'] is None or data['house_id'] is None:
            users, houses = options()
            return render_template('recommend_form.html', title='修改推荐记录',
                                   record=record, users=users, houses=houses,
                                   err='请选择用户和房源！')
        for field, value in data.items():
            setattr(record, field, value)
        db.session.commit()
        return redirect(url_for('index_page.index', msg='推荐记录修改成功！'))
    users, houses = options()
    return render_template('recommend_form.html', title='修改推荐记录',
                           record=record, users=users, houses=houses, err='')


@recommend_page.route('/view/<int:rid>')
def view(rid):
    """推荐列表每一行 -> 查看"""
    record = Recommend.query.get_or_404(rid)
    house = House.query.get(record.house_id) if record.house_id else None
    user = User.query.get(record.user_id) if record.user_id else None
    return render_template('recommend_view.html', record=record, house=house, user=user)


@recommend_page.route('/delete/<int:rid>', methods=['POST'])
def delete(rid):
    """推荐列表每一行 -> 删除"""
    record = Recommend.query.get_or_404(rid)
    db.session.delete(record)
    db.session.commit()
    return redirect(url_for('index_page.index', msg='推荐记录删除成功！'))
