from datetime import datetime

from flask import Flask, request, url_for

from settings import Config, db
from index_page import index_page
from house import house_page
from recommend import recommend_page
from user import user_page

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# 将蓝图注册到app中
# index_page：首页（房源列表 / 推荐列表 / 用户列表）
# house_page：房源的增删改查
# recommend_page：推荐记录的增删改查
# user_page：登录、注册、退出，以及用户的改查删
app.register_blueprint(index_page, url_prefix='/')
app.register_blueprint(house_page, url_prefix='/house')
app.register_blueprint(recommend_page, url_prefix='/recommend')
app.register_blueprint(user_page, url_prefix='/')


# ------------------------- 公共模板过滤器 -------------------------
@app.template_filter('dealover')
def deal_title_over(word):
    """房源标题过长时用省略号截断，保证列表排版整齐"""
    if not word:
        return ''
    return word[:15] + '...' if len(word) > 15 else word


@app.template_filter('dealNone')
def deal_none(word):
    """字段为空时显示占位文案"""
    if word is None or len(str(word)) == 0:
        return '暂无信息！'
    return word


@app.template_filter('ts2str')
def ts_to_str(stamp):
    """把发布时间的时间戳转换成可读日期"""
    if not stamp:
        return '暂无信息！'
    try:
        return datetime.fromtimestamp(int(stamp)).strftime('%Y-%m-%d %H:%M')
    except (TypeError, ValueError, OSError):
        return str(stamp)


@app.context_processor
def inject_page_url():
    """翻页时保留其它列表当前页码，三个分页互不干扰"""

    def page_url(param, value):
        args = request.args.to_dict()
        args[param] = value
        args.pop('msg', None)
        return url_for('index_page.index', **args)

    return dict(page_url=page_url)


if __name__ == '__main__':
    app.run(debug=True)
