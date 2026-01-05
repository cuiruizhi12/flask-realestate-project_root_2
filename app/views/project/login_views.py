# ===============================================
# File: app/views/project/login_views.py
# Description:
# - 회원가입 / 로그인 View
# - Blueprint: login
# - URL prefix: /auth
# ===============================================

from flask import Blueprint, render_template, request, redirect, url_for, flash
from datetime import date
from werkzeug.security import generate_password_hash, check_password_hash

from app.forms import SignupForm, LoginForm
from app.models import User
from app.db import db

bp = Blueprint("login", __name__, url_prefix="/auth")


# ===============================================
# 🔹 회원가입
# URL: /auth/signup
# ===============================================
@bp.route("/signup", methods=["GET", "POST"])
def signup():
    form = SignupForm()
    current_date = date.today().strftime("%Y-%m-%d")

    if form.validate_on_submit():
        username = form.username.data
        email = form.email.data
        password = form.password.data

        # 기존 사용자 확인
        existing_user = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()

        if existing_user:
            flash("이미 존재하는 사용자 또는 이메일입니다.", "danger")
            return redirect(url_for("login.signup"))

        # 비밀번호 해싱
        hashed_pw = generate_password_hash(password)

        # DB 저장
        new_user = User(
            username=username,
            email=email,
            password=hashed_pw
        )
        db.session.add(new_user)
        db.session.commit()

        flash("회원가입이 완료되었습니다. 로그인해주세요.", "success")
        return redirect(url_for("login.login"))

    return render_template(
        "project/login/signup.html",
        form=form,
        current_date=current_date
    )


# ===============================================
# 🔹 로그인
# URL: /auth/login
# ===============================================
@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    current_date = date.today().strftime("%Y-%m-%d")

    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        user = User.query.filter_by(username=username).first()

        if not user:
            flash("존재하지 않는 사용자입니다.", "danger")
            return redirect(url_for("login.login"))

        if not check_password_hash(user.password, password):
            flash("비밀번호가 일치하지 않습니다.", "danger")
            return redirect(url_for("login.login"))

        flash("로그인 성공!", "success")
        return redirect(url_for("main.index"))

    return render_template(
        "project/login/login.html",
        form=form,
        current_date=current_date
    )
