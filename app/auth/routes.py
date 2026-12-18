
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)

from flask_login import (
    UserMixin, login_user, logout_user,
    login_required, current_user
)

from werkzeug.security import (
    generate_password_hash, check_password_hash
)

from app.database import get_db_connection
from app.extensions import login_manager


# Create authentication blueprint
auth = Blueprint("auth", __name__)


# User model for Flask-Login
class User(UserMixin):

    def __init__(self, id, name, email, password_hash, role):
        self.id = id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.role = role


# Load user from database
@login_manager.user_loader
def load_user(user_id):

    connection = get_db_connection()

    try:
        user_data = connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if user_data:
            return User(
                user_data["id"],
                user_data["name"],
                user_data["email"],
                user_data["password_hash"],
                user_data["role"]
            )

        return None

    finally:
        connection.close()


# User registration
@auth.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")

        if not name or not email or not password:
            flash("Please fill in all required fields.", "danger")
            return redirect(url_for("auth.register"))

        if role not in ("seeker", "employer"):
            flash("Please select a valid account type.", "danger")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for("auth.register"))

        password_hash = generate_password_hash(password)

        connection = get_db_connection()

        try:
            connection.execute(
                """
                INSERT INTO users
                (name, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (name, email, password_hash, role)
            )

            connection.commit()

            flash(
                "Registration successful! Please log in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except Exception:
            connection.rollback()
            flash(
                "This email may already be registered.",
                "danger"
            )

        finally:
            connection.close()

    return render_template("register.html")


# User login
@auth.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        try:
            user_data = connection.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        finally:
            connection.close()

        if user_data and check_password_hash(
            user_data["password_hash"], password
        ):

            user = User(
                user_data["id"],
                user_data["name"],
                user_data["email"],
                user_data["password_hash"],
                user_data["role"]
            )

            login_user(user)

            flash("Login successful! Welcome to CareerConnect.", "success")

            return redirect(url_for("auth.dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


# User logout
@auth.route("/logout")
@login_required
def logout():

    logout_user()

    flash("You have been logged out successfully.", "success")

    return redirect(url_for("auth.login"))


# Role-based dashboard
@auth.route("/dashboard")
@login_required
def dashboard():

    # Job Seeker Dashboard
    if current_user.role == "seeker":

        connection = get_db_connection()

        try:
            applications = connection.execute(
                """
                SELECT applications.*, jobs.title, jobs.company
                FROM applications
                JOIN jobs ON applications.job_id = jobs.id
                WHERE applications.applicant_id = ?
                ORDER BY applications.applied_at DESC
                """,
                (current_user.id,)
            ).fetchall()

        finally:
            connection.close()

        return render_template(
            "seeker_dashboard.html",
            applications=applications
        )

    # Employer Dashboard
    elif current_user.role == "employer":

        connection = get_db_connection()

        try:
            jobs = connection.execute(
                """
                SELECT *
                FROM jobs
                WHERE employer_id = ?
                ORDER BY created_at DESC
                """,
                (current_user.id,)
            ).fetchall()

        finally:
            connection.close()

        return render_template(
            "employer_dashboard.html",
            jobs=jobs
        )

    # Admin Dashboard: use the dedicated admin route so every statistic
    # and the recent-users table receive the same complete data.
    elif current_user.role == "admin":
        return redirect(url_for("admin.dashboard"))

    return "Unauthorized user role", 403


# User profile
@auth.route("/profile")
@login_required
def profile():

    return render_template(
        "profile.html",
        user=current_user
    )
