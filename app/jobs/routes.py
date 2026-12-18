
import os
import uuid
import sqlite3

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
    current_app,
    send_from_directory
)

from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app.database import get_db_connection

jobs = Blueprint("jobs", __name__)


# ==========================================
# 1. DISPLAY AND SEARCH JOBS
# ==========================================

@jobs.route("/")
def index():
    keyword = request.args.get("keyword", "").strip()
    location = request.args.get("location", "").strip()
    category = request.args.get("category", "").strip()

    connection = get_db_connection()

    query = "SELECT * FROM jobs WHERE 1=1"
    params = []

    if keyword:
        query += " AND (title LIKE ? OR company LIKE ? OR description LIKE ?)"
        search = f"%{keyword}%"
        params.extend([search, search, search])

    if location:
        query += " AND location LIKE ?"
        params.append(f"%{location}%")

    if category:
        query += " AND category LIKE ?"
        params.append(f"%{category}%")

    query += " ORDER BY created_at DESC"

    try:
        job_list = connection.execute(query, params).fetchall()
    finally:
        connection.close()

    return render_template("jobs.html", jobs=job_list)


# ==========================================
# 2. EMPLOYER: CREATE JOB
# ==========================================

@jobs.route("/create", methods=["GET", "POST"])
@login_required
def create_job():
    if current_user.role != "employer":
        abort(403)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        salary = request.form.get("salary", "").strip()
        location = request.form.get("location", "").strip()
        category = request.form.get("category", "").strip()
        company = request.form.get("company", "").strip()

        if not all([title, description, location, category]):
            flash("Please complete all required fields.", "danger")
            return redirect(url_for("jobs.create_job"))

        try:
            salary_value = float(salary) if salary else None

            if salary_value is not None and salary_value < 0:
                raise ValueError

        except ValueError:
            flash("Please enter a valid salary.", "danger")
            return redirect(url_for("jobs.create_job"))

        connection = get_db_connection()

        try:
            connection.execute(
                """
                INSERT INTO jobs
                (employer_id, title, description, salary,
                 location, category, company)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    current_user.id,
                    title,
                    description,
                    salary_value,
                    location,
                    category,
                    company
                )
            )

            connection.commit()
            flash("Job posted successfully!", "success")

        finally:
            connection.close()

        return redirect(url_for("auth.dashboard"))

    return render_template("create_job.html")


# ==========================================
# 3. VIEW JOB DETAILS
# ==========================================

@jobs.route("/<int:job_id>")
def job_details(job_id):
    connection = get_db_connection()

    try:
        job = connection.execute(
            "SELECT * FROM jobs WHERE id = ?",
            (job_id,)
        ).fetchone()
    finally:
        connection.close()

    if not job:
        abort(404)

    return render_template("job_details.html", job=job)


# ==========================================
# 4. EMPLOYER: EDIT JOB
# ==========================================

@jobs.route("/<int:job_id>/edit", methods=["GET", "POST"])
@login_required
def edit_job(job_id):
    if current_user.role != "employer":
        abort(403)

    connection = get_db_connection()

    try:
        job = connection.execute(
            """
            SELECT * FROM jobs
            WHERE id = ? AND employer_id = ?
            """,
            (job_id, current_user.id)
        ).fetchone()

        if not job:
            abort(404)

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            salary = request.form.get("salary", "").strip()
            location = request.form.get("location", "").strip()
            category = request.form.get("category", "").strip()
            company = request.form.get("company", "").strip()

            if not all([title, description, location, category]):
                flash("Please complete all required fields.", "danger")
                return redirect(url_for("jobs.edit_job", job_id=job_id))

            try:
                salary_value = float(salary) if salary else None

                if salary_value is not None and salary_value < 0:
                    raise ValueError

            except ValueError:
                flash("Please enter a valid salary.", "danger")
                return redirect(url_for("jobs.edit_job", job_id=job_id))

            connection.execute(
                """
                UPDATE jobs
                SET title = ?, description = ?, salary = ?,
                    location = ?, category = ?, company = ?
                WHERE id = ? AND employer_id = ?
                """,
                (
                    title, description, salary_value,
                    location, category, company,
                    job_id, current_user.id
                )
            )

            connection.commit()
            flash("Job updated successfully!", "success")

            return redirect(url_for("auth.dashboard"))

    finally:
        connection.close()

    return render_template("edit_job.html", job=job)


# ==========================================
# 5. EMPLOYER: DELETE JOB
# ==========================================

@jobs.route("/<int:job_id>/delete", methods=["POST"])
@login_required
def delete_job(job_id):
    if current_user.role != "employer":
        abort(403)

    connection = get_db_connection()

    try:
        result = connection.execute(
            """
            DELETE FROM jobs
            WHERE id = ? AND employer_id = ?
            """,
            (job_id, current_user.id)
        )

        if result.rowcount == 0:
            abort(404)

        connection.commit()
        flash("Job deleted successfully.", "success")

    finally:
        connection.close()

    return redirect(url_for("auth.dashboard"))


# ==========================================
# 6. JOB SEEKER: APPLY WITH PDF RESUME
# ==========================================

@jobs.route("/<int:job_id>/apply", methods=["POST"])
@login_required
def apply_job(job_id):
    if current_user.role != "seeker":
        abort(403)

    resume = request.files.get("resume")

    if not resume or not resume.filename:
        flash("Please upload your resume in PDF format.", "danger")
        return redirect(url_for("jobs.job_details", job_id=job_id))

    original_name = secure_filename(resume.filename)

    if not original_name or not original_name.lower().endswith(".pdf"):
        flash("Only PDF resumes are allowed.", "danger")
        return redirect(url_for("jobs.job_details", job_id=job_id))

    # Read the file and validate its size and PDF signature.
    resume_data = resume.read()

    if len(resume_data) == 0:
        flash("The uploaded file is empty.", "danger")
        return redirect(url_for("jobs.job_details", job_id=job_id))

    if len(resume_data) > current_app.config["MAX_CONTENT_LENGTH"]:
        flash("Resume must be smaller than 5 MB.", "danger")
        return redirect(url_for("jobs.job_details", job_id=job_id))

    if not resume_data.startswith(b"%PDF-"):
        flash("The uploaded file is not a valid PDF.", "danger")
        return redirect(url_for("jobs.job_details", job_id=job_id))

    connection = get_db_connection()
    saved_filename = None
    file_path = None

    try:
        job = connection.execute(
            "SELECT id FROM jobs WHERE id = ?",
            (job_id,)
        ).fetchone()

        if not job:
            abort(404)

        # Generate a unique name instead of trusting the uploaded name.
        saved_filename = f"{uuid.uuid4().hex}.pdf"

        upload_folder = current_app.config["RESUME_UPLOAD_FOLDER"]
        os.makedirs(upload_folder, exist_ok=True)

        file_path = os.path.join(upload_folder, saved_filename)

        with open(file_path, "xb") as uploaded_file:
            uploaded_file.write(resume_data)

        connection.execute(
            """
            INSERT INTO applications (job_id, applicant_id, resume)
            VALUES (?, ?, ?)
            """,
            (job_id, current_user.id, saved_filename)
        )

        connection.commit()

        flash(
            "Your application and resume were submitted successfully!",
            "success"
        )

    except sqlite3.IntegrityError:
        connection.rollback()

        if file_path and os.path.exists(file_path):
            os.remove(file_path)

        flash("You have already applied for this job.", "warning")

    except Exception:
        connection.rollback()

        if file_path and os.path.exists(file_path):
            os.remove(file_path)

        current_app.logger.exception("Resume application failed.")
        flash("Unable to submit your application. Please try again.", "danger")

    finally:
        connection.close()

    return redirect(url_for("jobs.job_details", job_id=job_id))


# ==========================================
# 7. JOB SEEKER: SAVE JOB
# ==========================================

@jobs.route("/<int:job_id>/save", methods=["POST"])
@login_required
def save_job(job_id):
    if current_user.role != "seeker":
        abort(403)

    connection = get_db_connection()

    try:
        job = connection.execute(
            "SELECT id FROM jobs WHERE id = ?",
            (job_id,)
        ).fetchone()

        if not job:
            abort(404)

        existing = connection.execute(
            """
            SELECT id FROM saved_jobs
            WHERE user_id = ? AND job_id = ?
            """,
            (current_user.id, job_id)
        ).fetchone()

        if existing:
            flash("This job is already in your saved jobs.", "info")
        else:
            connection.execute(
                """
                INSERT INTO saved_jobs (user_id, job_id)
                VALUES (?, ?)
                """,
                (current_user.id, job_id)
            )

            connection.commit()
            flash("Job saved successfully!", "success")

    finally:
        connection.close()

    return redirect(url_for("jobs.index"))


# ==========================================
# 8. JOB SEEKER: VIEW SAVED JOBS
# ==========================================

@jobs.route("/saved")
@login_required
def saved_jobs():
    if current_user.role != "seeker":
        abort(403)

    connection = get_db_connection()

    try:
        saved_job_list = connection.execute(
            """
            SELECT jobs.*, saved_jobs.id AS saved_id
            FROM saved_jobs
            JOIN jobs ON saved_jobs.job_id = jobs.id
            WHERE saved_jobs.user_id = ?
            ORDER BY saved_jobs.id DESC
            """,
            (current_user.id,)
        ).fetchall()

    finally:
        connection.close()

    return render_template("saved_jobs.html", jobs=saved_job_list)


# ==========================================
# 9. JOB SEEKER: REMOVE SAVED JOB
# ==========================================

@jobs.route("/<int:job_id>/unsave", methods=["POST"])
@login_required
def remove_saved_job(job_id):
    if current_user.role != "seeker":
        abort(403)

    connection = get_db_connection()

    try:
        connection.execute(
            """
            DELETE FROM saved_jobs
            WHERE user_id = ? AND job_id = ?
            """,
            (current_user.id, job_id)
        )

        connection.commit()
        flash("Job removed from your saved jobs.", "success")

    finally:
        connection.close()

    return redirect(url_for("jobs.saved_jobs"))


# ==========================================
# 10. EMPLOYER: VIEW ALL APPLICANTS
# ==========================================

@jobs.route("/employer/applications")
@login_required
def employer_applications():
    if current_user.role != "employer":
        abort(403)

    connection = get_db_connection()

    try:
        applications = connection.execute(
            """
            SELECT
                applications.id,
                applications.status,
                applications.applied_at,
                applications.resume,
                jobs.title,
                users.name AS applicant_name,
                users.email AS applicant_email
            FROM applications
            JOIN jobs ON applications.job_id = jobs.id
            JOIN users ON applications.applicant_id = users.id
            WHERE jobs.employer_id = ?
            ORDER BY applications.applied_at DESC
            """,
            (current_user.id,)
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "employer_applications.html",
        applications=applications
    )


# ==========================================
# 11. EMPLOYER: UPDATE APPLICATION STATUS
# ==========================================

@jobs.route(
    "/employer/application/<int:application_id>/status",
    methods=["POST"]
)
@login_required
def update_application_status(application_id):
    if current_user.role != "employer":
        abort(403)

    status = request.form.get("status")

    allowed_statuses = [
        "Applied",
        "Shortlisted",
        "Accepted",
        "Rejected"
    ]

    if status not in allowed_statuses:
        abort(400)

    connection = get_db_connection()

    try:
        result = connection.execute(
            """
            UPDATE applications
            SET status = ?
            WHERE id = ?
            AND job_id IN (
                SELECT id FROM jobs WHERE employer_id = ?
            )
            """,
            (status, application_id, current_user.id)
        )

        if result.rowcount == 0:
            abort(404)

        connection.commit()
        flash("Application status updated successfully!", "success")

    finally:
        connection.close()

    return redirect(url_for("jobs.employer_applications"))


# ==========================================
# 12. EMPLOYER: SECURE RESUME DOWNLOAD
# ==========================================

@jobs.route("/employer/application/<int:application_id>/resume")
@login_required
def download_resume(application_id):
    if current_user.role != "employer":
        abort(403)

    connection = get_db_connection()

    try:
        application = connection.execute(
            """
            SELECT applications.resume
            FROM applications
            JOIN jobs ON applications.job_id = jobs.id
            WHERE applications.id = ?
            AND jobs.employer_id = ?
            """,
            (application_id, current_user.id)
        ).fetchone()

    finally:
        connection.close()

    if not application or not application["resume"]:
        abort(404)

    filename = application["resume"]

    return send_from_directory(
        current_app.config["RESUME_UPLOAD_FOLDER"],
        filename,
        as_attachment=True,
        download_name="applicant_resume.pdf"
    )
