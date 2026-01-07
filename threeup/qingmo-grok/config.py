import os

class Config:
    SECRET_KEY = 'qingmo-secret-key-2026'
    # 先用SQLite本地测试，后面改MySQL
    SQLALCHEMY_DATABASE_URI = 'sqlite:///qingmo.db'  # 直接放在项目根目录
    # 下面这行是部署到云端后改成MySQL时用的（先注释掉）
    # SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:你的密码@127.0.0.1/qingmo'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join('static', 'uploads')