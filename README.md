## Live Demo

[Visit CareerConnect](https://dikshitadutta21.pythonanywhere.com)

# CareerConnect – Job Portal

A web-based job portal built using **Python, Flask, SQLite, HTML, CSS, and Bootstrap**. CareerConnect connects job seekers with employers through a simple platform where users can explore opportunities, apply for jobs, and manage applications.

## Overview

CareerConnect provides separate functionalities for job seekers, employers, and administrators. It aims to simplify the recruitment process by bringing job listings, applications, and user management together in one application.

## Application Screenshots

### 1. Homepage
![CareerConnect Homepage](screenshots/homepage.png)

### 2. Job Details
![Job Details](screenshots/job-details.png)

### 3. Employer Dashboard
![Employer Dashboard](screenshots/employer-dashboard.png)

### 4. Admin Dashboard
![Admin Dashboard](screenshots/admin-dashboard.png)

### 5. Application Management
![Application Management](screenshots/applications.png)

## Features

### Job Seekers
- Register and log in securely.
- Browse available job opportunities.
- Search and filter jobs.
- View detailed job information.
- Save jobs for later.
- Apply for jobs by uploading a PDF resume.
- Track application status.
- Manage profile information.

### Employers
- Register and log in.
- Create and publish job listings.
- Edit and manage posted jobs.
- View applications received for their jobs.
- Download applicants' resumes.
- Update application statuses, including shortlisted applications.

### Administrator
- Access the admin dashboard.
- View registered users.
- Manage user accounts.
- View and manage job listings.
- Monitor job applications.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, Bootstrap |
| Database | SQLite |
| Authentication | Flask-Login |
| Form Security | Flask-WTF, CSRF Protection |
| File Handling | Werkzeug |
| Environment Configuration | python-dotenv |
| Version Control | Git and GitHub |

## Project Structure

```text
CareerConnect/
│
├── app/
│   ├── admin/
│   ├── applications/
│   ├── auth/
│   ├── jobs/
│   ├── static/
│   │   └── css/
│   ├── templates/
│   ├── __init__.py
│   ├── database.py
│   ├── extensions.py
│   └── models.py
│
├── instance/
│   └── careerconnect.db
│
├── config.py
├── requirements.txt
├── run.py
├── .env
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/d-ai-kshita/CareerConnect.git
cd CareerConnect
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add:

```env
SECRET_KEY=your_generated_secret_key
```

Generate a secure key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Keep your actual `.env` file private. Never upload it to GitHub.

### 5. Run the application

```bash
python run.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## Database

CareerConnect uses SQLite for storing application data, including users, jobs, applications, and saved jobs.

The database is initialized by the application when it starts.

## Security

- Password-based authentication.
- Role-based access for job seekers, employers, and administrators.
- CSRF protection for forms.
- Secure filename handling for uploaded resumes.
- PDF file validation and upload size restrictions.
- Employer authorization checks before downloading applicant resumes.
- Environment-based secret key configuration.

## Future Improvements

- Email notifications for application updates.
- Advanced job recommendation system.
- Resume parsing and skill extraction.
- Improved analytics dashboard.
- Cloud deployment and online database integration.

## Author

**Dikshita Dutta**

CSE – Artificial Intelligence and Machine Learning

GitHub: [d-ai-kshita](https://github.com/d-ai-kshita)

---

*CareerConnect is developed as a Python web development project to demonstrate practical skills in backend development, database management, authentication, and full-stack application development.*
