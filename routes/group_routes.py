from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from flask_login import current_user, login_required
from exceptions.group_exceptions import AlreadyMemberError

group_routes = Blueprint("groups", __name__)

group_service = None  # This will be set in the app.py file
user_service = None  # This will be set in the app.py file

def register_routes(group_service_instance, user_service_instance):
    global group_service, user_service
    group_service = group_service_instance
    user_service = user_service_instance

@group_routes.route("/")
@login_required
def home():
    groups = group_service.get_groups_for_user(current_user.id)
    return render_template("index.html", groups=groups)

@group_routes.route("/groups", methods = ["POST"])
@login_required
def create_group():
    group_name = request.form["group_name"]
    group_service.create_group(group_name, current_user.id)
    return redirect(url_for("groups.home"))

@group_routes.route("/groups/<int:group_id>")
@login_required
def group_details(group_id):
    group = group_service.get_group_by_id(group_id)
    members = group_service.get_group_members(group_id)
    members_for_js = [dict(member) for member in members]  # Convert to list of dicts for JSON serialization
    return render_template("group.html", group = group, members = members, members_for_js = members_for_js)
@group_routes.route("/groups/<int:group_id>/members", methods=["POST"])
@login_required
def add_member(group_id):
    member_email = request.form["member_email"]

    user = user_service.get_user_by_email(member_email)

    if user is None:
        return jsonify({"error": "User does not exist"}), 404

    try:
        group_service.add_member(group_id, user.id)
    except AlreadyMemberError:
        return jsonify({"error": "User is already a member of this group"}), 409

    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email
    }), 200
