
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from app.database import get_db_connection

admin = Blueprint("admin", __name__)


def check_admin():
    if not current_user.is_authenticated or current_user.role != "admin":
        abort(403)


# ---------------- ADMIN DASHBOARD ----------------

@admin.route("/dashboard")
@login_required
def dashboard():
    check_admin()

    connection = get_db_connection()

    total_users = connection.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    total_seekers = connection.execute(
        "SELECT COUNT(*) FROM users WHERE role = 'seeker'"
    ).fetchone()[0]

    total_employers = connection.execute(
        "SELECT COUNT(*) FROM users WHERE role = 'employer'"
    ).fetchone()[0]

    total_jobs = connection.execute(
        "SELECT COUNT(*) FROM jobs"
    ).fetchone()[0]

    total_applications = connection.execute(
        "SELECT COUNT(*) FROM applications"
    ).fetchone()[0]

    recent_users = connection.execute("""
        SELECT id, name, email, role, created_at
        FROM users
        ORDER BY id DESC
        LIMIT 5
    """).fetchall()

    connection.close()

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_seekers=total_seekers,
        total_employers=total_employers,
        total_jobs=total_jobs,
        total_applications=total_applications,
        recent_users=recent_users
    )


# ---------------- MANAGE USERS ----------------

@admin.route("/users")
@login_required
def users():
    check_admin()

    connection = get_db_connection()

    all_users = connection.execute("""
        SELECT id, name, email, role, created_at
        FROM users
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return render_template(
        "admin_users.html",
        users=all_users
    )


@admin.route("/users/delete/<int:user_id>", methods=["POST"])
@login_required
def delete_user(user_id):
    check_admin()

    if user_id == current_user.id:
        flash("You cannot delete your own admin account.", "danger")
        return redirect(url_for("admin.users"))

    connection = get_db_connection()

    user = connection.execute(
        "SELECT id FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    if not user:
        connection.close()
        flash("User not found.", "danger")
        return redirect(url_for("admin.users"))

    connection.execute(
        "DELETE FROM users WHERE id = ?",
        (user_id,)
    )

    connection.commit()
    connection.close()

    flash("User deleted successfully.", "success")

    return redirect(url_for("admin.users"))


# ---------------- MANAGE JOBS ----------------

@admin.route("/jobs")
@login_required
def jobs():
    check_admin()

    connection = get_db_connection()

    all_jobs = connection.execute("""
        SELECT jobs.*, users.name AS employer_name
        FROM jobs
        JOIN users ON jobs.employer_id = users.id
        ORDER BY jobs.id DESC
    """).fetchall()

    connection.close()

    return render_template(
        "admin_jobs.html",
        jobs=all_jobs
    )


@admin.route("/jobs/delete/<int:job_id>", methods=["POST"])
@login_required
def delete_job(job_id):
    check_admin()

    connection = get_db_connection()

    job = connection.execute(
        "SELECT id FROM jobs WHERE id = ?",
        (job_id,)
    ).fetchone()

    if not job:
        connection.close()
        flash("Job not found.", "danger")
        return redirect(url_for("admin.jobs"))

    connection.execute(
        "DELETE FROM jobs WHERE id = ?",
        (job_id,)
    )

    connection.commit()
    connection.close()

    flash("Job deleted successfully.", "success")

    return redirect(url_for("admin.jobs"))


# ---------------- MANAGE APPLICATIONS ----------------

@admin.route("/applications")
@login_required
def applications():
    check_admin()

    connection = get_db_connection()

    all_applications = connection.execute("""
        SELECT
            applications.id,
            applications.status,
            applications.applied_at,
            users.name AS applicant_name,
            users.email AS applicant_email,
            jobs.title AS job_title,
            jobs.company AS company
        FROM applications
        JOIN users ON applications.applicant_id = users.id
        JOIN jobs ON applications.job_id = jobs.id
        ORDER BY applications.applied_at DESC
    """).fetchall()

    connection.close()

    return render_template(
        "admin_applications.html",
        applications=all_applications
    )
