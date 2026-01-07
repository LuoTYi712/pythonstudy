from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db
from models import User, Zitie
from forms import RegisterForm, LoginForm, UploadForm
import os
from werkzeug.utils import secure_filename
import requests
import base64
import random

# 豆包API Key（去https://platform.volcengine.com/ark注册获取，免费额度够用）
DOUBAO_API_KEY = "sk-your-api-key-here"  # <--- 替换成你的Key
DOUBAO_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
@login_required
def index():
    dynasties = ['先秦', '秦汉', '魏晋', '隋唐', '宋元', '明清']
    return render_template('index.html', dynasties=dynasties)


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('用户名已存在')
        else:
            user = User(username=form.username.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('注册成功，请登录')
            return redirect(url_for('login'))
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('index'))
        flash('用户名或密码错误')
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


@app.route('/dynasty/<dynasty>')
@login_required
def dynasty(dynasty):
    zitie_list = Zitie.query.filter_by(dynasty=dynasty).all()
    return render_template('dynasty.html', dynasty=dynasty, zitie_list=zitie_list)


@app.route('/daily')
@login_required
def daily():
    poems = [
        ("王安石 《元日》", "爆竹声中一岁除，春风送暖入屠苏。千门万户曈曈日，总把新桃换旧符。", "daily_yuanri.jpg"),
        ("杜甫 《春夜喜雨》", "好雨知时节，当春乃发生。随风潜入夜，润物细无声。", "daily_chunyu.jpg"),
        ("苏轼 《水调歌头》", "明月几时有？把酒问青天。", "daily_shuitiao.jpg"),
    ]
    poem = random.choice(poems)
    return render_template('daily.html', title=poem[0], content=poem[1], image=poem[2])


@app.route('/ai', methods=['GET', 'POST'])
@login_required
def ai():
    form = UploadForm()
    result = None
    if form.validate_on_submit():
        file = form.photo.data
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # 真实豆包视觉API调用
            with open(filepath, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')

            headers = {
                "Authorization": f"Bearer {DOUBAO_API_KEY}",
                "Content-Type": "application/json"
            }

            # 先识景作诗
            payload_poem = {
                "model": "doubao-1-5-vision-lite-preview-1129",  # 视觉模型
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "请描述这张图片的场景，并根据场景生成一首七言绝句古诗。"},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                        ]
                    }
                ]
            }

            try:
                response = requests.post(DOUBAO_URL, headers=headers, json=payload_poem)
                poem = response.json()['choices'][0]['message']['content']
            except:
                poem = "AI生成失败（检查API Key或网络）"

            # 书法打分（如果文件名含“书法”或手动判断，这里简化）
            payload_score = {
                "model": "doubao-1-5-lite-preview-1129",
                "messages": [{"role": "user",
                              "content": f"这是一张书法作品照片，请打分（满分10）并给出改进建议。图片base64: {base64_image[:100]}..."}]
            }
            try:
                response = requests.post(DOUBAO_URL, headers=headers, json=payload_score)
                score = response.json()['choices'][0]['message']['content']
            except:
                score = "AI打分失败"

            result = f"AI识景古诗：{poem}<hr>AI书法评测：{score}"
            flash('上传成功！')

    return render_template('ai.html', form=form, result=result)