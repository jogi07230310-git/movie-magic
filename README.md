# Movie Magic

A beginner-friendly movie ticket booking project built with **Python Flask** (backend) and **HTML, CSS, JavaScript** (frontend).

## Features
- Telugu and English movie catalogue
- Movie search and language filter
- User registration and login
- Demo ticket booking flow
- Booking history
- Optional Amazon SNS booking notification integration
- SQLite database for local development

## 1. Run locally

Install Python 3.10 or newer.

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install packages and run:
```bash
pip install -r requirements.txt
copy .env.example .env
python app.py
```

On macOS/Linux, use `cp .env.example .env` instead of `copy`.

Open http://127.0.0.1:5000

Register an account, then select a movie and create a demo booking.

## 2. AWS SNS setup (optional)

1. Create an SNS Standard topic in your AWS account.
2. Add and confirm an email subscription.
3. Set `AWS_REGION` and `SNS_TOPIC_ARN` in `.env`.
4. For local development, configure AWS credentials using the AWS CLI (`aws configure`).
5. On EC2, attach an IAM instance role that allows `sns:Publish` only to your Movie Magic topic. Do not put access keys in code or in the frontend.

The app publishes a notification after a demo booking is saved.

## 3. EC2 deployment outline

1. Launch an Amazon Linux EC2 instance.
2. Attach a least-privilege EC2 IAM role for the SNS topic.
3. Install Python 3, Git, and a web server/reverse proxy.
4. Copy this project to EC2 and install `requirements.txt`.
5. Set a strong `SECRET_KEY`, `PORT`, and SNS settings in the server environment.
6. Run Flask behind Gunicorn and Nginx with HTTPS. Do not use Flask's development server in production.

Example:
```bash
pip install gunicorn
gunicorn --bind 127.0.0.1:8000 app:app
```

## Important project notes

- This starter uses SQLite locally so it can run immediately without AWS setup.
- SNS integration is real when `SNS_TOPIC_ARN` and valid AWS permissions are configured.
- DynamoDB is **not yet wired into this starter**. The database calls currently use SQLite. For an AWS submission, implement and test a DynamoDB repository with conditional writes/transactions for seat inventory before claiming DynamoDB integration.
- Booking is a demonstration only: no real theatre inventory, payment gateway, QR validation, or live showtime feed is connected.
- Poster panels use designed text placeholders. Replace with verified, licensed poster image URLs before public launch.
- Do not use this demo to collect real customer payment or sensitive data.
