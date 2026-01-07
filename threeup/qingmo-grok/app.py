from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db, User, Zitie
import os
import random

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = None  # 不显示默认消息


@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))


# 创建文件夹
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

import routes

with app.app_context():
    db.create_all()

    if Zitie.query.count() == 0:
        zitie_data = [
            # 先秦
            ("石鼓文", "未知", "先秦", "shiguwen.jpg"),
            ("峄山刻石", "李斯", "先秦", "yishan.jpg"),
            # 秦汉
            ("泰山刻石", "李斯", "秦汉", "taishan.jpg"),
            ("隶书曹全碑", "未知", "秦汉", "caoquan.jpg"),
            # 魏晋
            ("兰亭序", "王羲之", "魏晋", "lantingshu.jpg"),
            ("洛神赋", "王献之", "魏晋", "luoshen.jpg"),
            # 隋唐
            ("九成宫醴泉铭", "欧阳询", "隋唐", "jiuchenggong.jpg"),
            ("多宝塔碑", "颜真卿", "隋唐", "duobaota.jpg"),
            ("颜勤礼碑", "颜真卿", "隋唐", "yanqinli.jpg"),
            # 宋元
            ("松风阁诗帖", "黄庭坚", "宋元", "huangtingjian.jpg"),
            ("赤壁赋", "苏轼", "宋元", "chibi.jpg"),
            # 明清
            ("落花诗册", "郑板桥", "明清", "zhengbanqiao.jpg"),
            ("八大山人画竹", "朱耷", "明清", "zhuda.jpg"),
        ]
        for t, a, d, i in zitie_data:
            db.session.add(Zitie(title=t, author=a, dynasty=d, image=i))
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True)