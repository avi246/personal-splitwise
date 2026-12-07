from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_user
from exceptions.user_exceptions import (UserAlreadyExistsError, InvalidCredentialsError)

auth_routes = Blueprint("auth", __name__)
user_service = None

def register_routes(service):
    global user_service
    user_service = service

@auth_routes.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        try:
            user = user_service.register_user(name, email, password)
            login_user(user)
            return redirect(url_for("groups.home"))
        except UserAlreadyExistsError as e:
            error = str(e)
    return render_template("signup.html", error=error)

@auth_routes.route("/login", methods = ["GET", "POST"])
def login():
    print("LOGIN ROUTE HIT:", request.method)
    error = None

    if request.method == "POST":
        #Read the cred submitted through the login form
        email = request.form["email"]
        password = request.form["password"]

        try:
            #Verify that the email exists and the password is correct.
            #A successful call returns the corresponding User obj
            
            user = user_service.authenticate_user(email, password)
            login_user(user)
            return redirect(url_for("groups.home"))
        except InvalidCredentialsError as e:
            error = str(e)

        #GET request or failed POST request
    return render_template("login.html", error=error)