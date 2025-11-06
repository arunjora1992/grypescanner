from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_user, logout_user, login_required
from . import User
from . import models

bp = Blueprint("auth", __name__)

@bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username","").strip()
        p = request.form.get("password","")
        if models.verify_password(current_app.config["DB_PATH"], u, p):
            row = models.get_user(current_app.config["DB_PATH"], u)
            login_user(User(row["username"], row["role"]))
            return redirect(url_for("views.dashboard"))
        flash("Invalid credentials")
    return render_template("login.html")

@bp.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
