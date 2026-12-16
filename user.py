import json

from flask import Blueprint, request, Response, jsonify, render_template, redirect, url_for
from models import User, Recommend
from settings import db

user_page = Blueprint('user_page', __name__)

# Cookie 有效期：2 小时
COOKIE_MAX_AGE = 3600 * 2


@user_page.route('/register', methods=["POST"])
def register():
    """注册：用户名唯一，注册成功即写入登录 Cookie"""
    name = request.form['username']
    password = request.form['password']
    email = request.form['email']
    if User.query.filter(User.name == name).first():
        return jsonify({'valid': '0', 'msg': '用户已注册！'})

    user = User(name=name, password=password, email=email)
    db.session.add(user)
    db.session.commit()

    res = Response(json.dumps({'valid': '1', 'msg': user.name}))
    res.set_cookie('name', user.name, COOKIE_MAX_AGE)
    return res


@user_page.route('/login', methods=['POST'])
def login():
    """登录：校验用户名与密码"""
    name = request.form['username']
    password = request.form['password']
    user = User.query.filter(User.name == name).first()
    if not user:
        return jsonify({'valid': '0', 'msg': '用户名不正确！'})
    if user.password != password:
        return jsonify({'valid': '0', 'msg': '密码不正确！'})

    res = Response(json.dumps({'valid': '1', 'msg': user.name}))
    res.set_cookie('name', user.name, COOKIE_MAX_AGE)
    return res


@user_page.route('/logout')
def logout():
    """退出登录：清除 Cookie"""
    if request.cookies.get('name'):
        res = Response(json.dumps({'valid': '1', 'msg': '退出登录成功！'}))
        res.delete_cookie('name')
        return res
    return jsonify({'valid': '0', 'msg': '未登录！'})


@user_page.route('/user/<name>')
def profile(name):
    """登录成功后跳转的个人主页，等同于用户列表中的“查看”"""
    user = User.query.filter(User.name == name).first()
    if not user:
        return redirect(url_for('index_page.index'))
    return render_template('user_view.html', user=user, records=records_of(user))


@user_page.route('/user/view/<int:uid>')
def view(uid):
    """用户列表每一行 -> 查看"""
    user = User.query.get_or_404(uid)
    return render_template('user_view.html', user=user, records=records_of(user))


@user_page.route('/user/edit/<int:uid>', methods=['GET', 'POST'])
def edit(uid):
    """用户列表每一行 -> 修改"""
    user = User.query.get_or_404(uid)
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        # 昵称不能为空，也不能与其它账号重复
        if not name or User.query.filter(User.name == name, User.id != user.id).first():
            return render_template('user_form.html', user=user,
                                   err='用户名不能为空，且不能与其他用户重复！')
        user.name = name
        user.password = request.form.get('password', '').strip() or user.password
        user.email = request.form.get('email', '').strip()
        user.addr = request.form.get('addr', '').strip()
        db.session.commit()
        return redirect(url_for('index_page.index', msg='用户信息修改成功！'))
    return render_template('user_form.html', user=user, err='')


@user_page.route('/user/delete/<int:uid>', methods=['POST'])
def delete(uid):
    """用户列表每一行 -> 删除，同时清理该用户的推荐记录"""
    user = User.query.get_or_404(uid)
    Recommend.query.filter(Recommend.user_id == user.id).delete()
    db.session.delete(user)
    db.session.commit()
    return redirect(url_for('index_page.index', msg='用户删除成功！'))


def records_of(user):
    """该用户名下的推荐记录，用于用户详情页展示"""
    return Recommend.query.filter(Recommend.user_id == user.id).all()
