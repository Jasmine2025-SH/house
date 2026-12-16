import time
from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for

from models import House, Recommend
from settings import db

# 创建房源蓝图，统一使用 /house 前缀
house_page = Blueprint('house_page', __name__)

# 与 seed_data.py 的取值池保持一致，保证列表与详情页的图标、统计口径统一
ROOMS = ['1室1厅', '2室1厅', '2室2厅', '3室2厅']
DIRECTIONS = ['朝南', '朝北', '朝东', '朝西', '南北通透', '东南向', '西南向']
RENT_TYPES = ['整租', '合租', '主卧', '次卧', '单间']
FACILITIES = ['床', '宽带', '洗衣机', '空调', '热水器', '暖气', '天然气', '电视', '冰箱', '电梯']

# 直接取自表单的文本字段
TEXT_FIELDS = ['title', 'rooms', 'area', 'price', 'direction', 'rent_type', 'region',
               'block', 'address', 'traffic', 'highlights', 'matching', 'travel',
               'landlord', 'phone_num', 'house_num']


def parse_publish_time(value):
    """发布时间支持三种写法：时间戳、'YYYY-MM-DD HH:MM'、'YYYY-MM-DD'，留空则取当前时间"""
    value = (value or '').strip()
    if value.isdigit():
        return int(value)
    for fmt in ('%Y-%m-%d %H:%M', '%Y-%m-%d'):
        try:
            return int(datetime.strptime(value, fmt).timestamp())
        except ValueError:
            continue
    return int(time.time())


def read_form():
    """把表单数据整理成模型字段字典"""
    data = {field: request.form.get(field, '').strip() for field in TEXT_FIELDS}
    # 配套设施以复选框提交，按固定顺序用 '-' 拼接，详情页据此点亮图标
    checked = request.form.getlist('facilities')
    data['facilities'] = '-'.join([f for f in FACILITIES if f in checked])
    data['publish_time'] = parse_publish_time(request.form.get('publish_time'))
    data['page_views'] = int(request.form.get('page_views') or 0)
    return data


def form_time(house):
    """回填表单时把时间戳还原成可读日期"""
    if not house or not house.publish_time:
        return ''
    return datetime.fromtimestamp(int(house.publish_time)).strftime('%Y-%m-%d %H:%M')


@house_page.route('/add', methods=['GET', 'POST'])
def add():
    """房源列表 -> 新增"""
    if request.method == 'POST':
        house = House(**read_form())
        db.session.add(house)
        db.session.commit()
        return redirect(url_for('index_page.index', msg='房源新增成功！'))
    return render_template('house_form.html', title='新增房源',
                           house=None, facilities=[], publish_time='',
                           rooms=ROOMS, directions=DIRECTIONS,
                           rent_types=RENT_TYPES, facility_pool=FACILITIES)


@house_page.route('/edit/<int:hid>', methods=['GET', 'POST'])
def edit(hid):
    """房源列表每一行 -> 修改"""
    house = House.query.get_or_404(hid)
    if request.method == 'POST':
        for field, value in read_form().items():
            setattr(house, field, value)
        db.session.commit()
        return redirect(url_for('index_page.index', msg='房源修改成功！'))
    return render_template('house_form.html', title='修改房源',
                           house=house,
                           facilities=house.facilities.split('-') if house.facilities else [],
                           publish_time=form_time(house),
                           rooms=ROOMS, directions=DIRECTIONS,
                           rent_types=RENT_TYPES, facility_pool=FACILITIES)


@house_page.route('/view/<int:hid>')
def view(hid):
    """房源列表每一行 -> 查看，展示房源的完整信息"""
    house = House.query.get_or_404(hid)
    facilities = house.facilities.split('-') if house.facilities else []
    return render_template('house_view.html', house=house, facilities=facilities)


@house_page.route('/delete/<int:hid>', methods=['POST'])
def delete(hid):
    """房源列表每一行 -> 删除，同时清理该房源的推荐记录，避免留下孤立数据"""
    house = House.query.get_or_404(hid)
    Recommend.query.filter(Recommend.house_id == house.id).delete()
    db.session.delete(house)
    db.session.commit()
    return redirect(url_for('index_page.index', msg='房源删除成功！'))
