from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import current_user, login_required

group_routes = Blueprint("groups", __name__)

group_service = None  # This will be set in the app.py file

def register_routes(service):
    global group_service
    group_service = service

@group_routes.route("/")
@login_required
def home():
    groups = group_service.get_all_groups()
    return render_template("index.html", groups=groups)

@group_routes.route("/groups", methods = ["POST"])
def create_group():
    group_name = request.form["group_name"]
    group_service.create_group(group_name)
    return redirect(url_for("groups.home"))

@group_routes.route("/groups/<int:group_id>")
def group_details(group_id):
    group = group_service.get_group_by_id(group_id)
    return render_template("group.html", group = group)