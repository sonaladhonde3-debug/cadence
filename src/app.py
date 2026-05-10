from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
import requests
from datetime import datetime, timedelta
import smtplib
from email.message import EmailMessage
import secrets
from email_validator import validate_email, EmailNotValidError

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

USERS_FILE = 'users.json'
RECAPTCHA_SECRET_KEY = '6LdZPXcsAAAAAMOEqa_PGhOjNzauBB6wBVnuB1VH'

RESET_TOKENS = {}
VERIFICATION_TOKENS = {}

# Email Configuration (Set these variables in your environment for a real deployment)
# Since you wanted real-time email, you will need an App Password if using Gmail.
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 465))
SENDER_EMAIL = os.getenv('SENDER_EMAIL', '')
SENDER_PASSWORD = os.getenv('SENDER_PASSWORD', '')

def send_email(to_email, subject, body, fallback_text):
    """Send an email using SMTP."""
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print(f"\\nWARNING: Email not sent to {to_email}. SENDER_EMAIL and SENDER_PASSWORD are not set.\\n{fallback_text}\\n")
        return False
        
    try:
        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = subject
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_email

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

def load_users():
    """Load users from JSON file."""
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, 'r') as f:
        return json.load(f)


def save_users(users):
    """Save users to JSON file."""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)


# ─── Serve Pages ───────────────────────────────────────────

@app.route('/')
def home():
    return send_from_directory('.', 'index.html')


@app.route('/login.html')
def login_page():
    return send_from_directory('.', 'login.html')


@app.route('/signup.html')
def signup_page():
    return send_from_directory('.', 'signup.html')


@app.route('/forgot_password.html')
def forgot_password_page():
    return send_from_directory('.', 'forgot_password.html')


@app.route('/reset_password.html')
def reset_password_page():
    return send_from_directory('.', 'reset_password.html')


# ─── API Routes ────────────────────────────────────────────

@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password are required.'}), 400

    try:
        # Validate email syntax and domain deliverability (MX records)
        validation = validate_email(email, check_deliverability=True)
        email = validation.normalized
    except EmailNotValidError as e:
        return jsonify({'success': False, 'message': str(e)}), 400

    # Verify reCAPTCHA
    recaptcha_token = data.get('recaptcha_token', '')
    if not recaptcha_token:
        return jsonify({'success': False, 'message': 'Please complete the CAPTCHA.'}), 400

    recaptcha_response = requests.post(
        'https://www.google.com/recaptcha/api/siteverify',
        data={'secret': RECAPTCHA_SECRET_KEY, 'response': recaptcha_token}
    ).json()

    if not recaptcha_response.get('success'):
        return jsonify({'success': False, 'message': 'CAPTCHA verification failed. Please try again.'}), 400

    users = load_users()

    # Check if email already exists
    for user in users:
        if user['email'] == email:
            return jsonify({'success': False, 'message': 'This email is already registered.'}), 409

    # Create new user
    new_user = {
        'email': email,
        'password_hash': generate_password_hash(password),
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'is_verified': True
    }
    users.append(new_user)
    save_users(users)

    return jsonify({'success': True, 'message': 'Account created successfully! You can now sign in.'}), 201


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password are required.'}), 400

    users = load_users()

    # Find user by email
    for user in users:
        if user['email'] == email:
            if check_password_hash(user['password_hash'], password):
                return jsonify({'success': True, 'message': 'Login successful! Welcome back.'}), 200
            else:
                return jsonify({'success': False, 'message': 'Invalid password. Please try again.'}), 401

    return jsonify({'success': False, 'message': 'Email not found. Please sign up first.'}), 404


@app.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()
    email = data.get('email', '').strip().lower()

    if not email:
        return jsonify({'success': False, 'message': 'Email is required.'}), 400

    users = load_users()
    user_exists = any(u['email'] == email for u in users)

    if not user_exists:
        # We still return success to prevent email enumeration, but we don't send an email
        return jsonify({'success': True, 'message': 'If an account exists, a reset link was sent.'}), 200

    # Generate token and save it
    token = secrets.token_urlsafe(32)
    RESET_TOKENS[token] = {
        'email': email,
        'expires': datetime.now() + timedelta(hours=1)
    }

    # Generate the link (using localhost for local dev, replace with actual domain in production)
    reset_link = f"http://127.0.0.1:5000/reset_password.html?token={token}"

    body = f"Hello,\\n\\nYou requested a password reset. Please click the link below to set a new password:\\n\\n{reset_link}\\n\\nIf you did not request this, please ignore this email."
    fallback = f"Reset link is: {reset_link}"

    email_sent = send_email(email, "Password Reset - Cadence", body, fallback)

    if email_sent:
        return jsonify({'success': True, 'message': 'Reset link sent to your email.'}), 200
    else:
        # For local development where SMTP isn't set up yet, we'll still show the link just in case
        return jsonify({'success': True, 'message': f'SMTP not configured. Link printed in console.'}), 200


@app.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json()
    token = data.get('token', '')
    new_password = data.get('new_password', '')

    if not token or not new_password:
        return jsonify({'success': False, 'message': 'Token and new password are required.'}), 400

    token_data = RESET_TOKENS.get(token)

    if not token_data:
        return jsonify({'success': False, 'message': 'Invalid or expired token.'}), 400

    if datetime.now() > token_data['expires']:
        del RESET_TOKENS[token]
        return jsonify({'success': False, 'message': 'Token has expired.'}), 400

    email = token_data['email']
    users = load_users()

    # Update password
    updated = False
    for user in users:
        if user['email'] == email:
            user['password_hash'] = generate_password_hash(new_password)
            updated = True
            break

    if updated:
        save_users(users)
        del RESET_TOKENS[token] # Remove token after use
        return jsonify({'success': True, 'message': 'Password successfully reset.'}), 200
    else:
        return jsonify({'success': False, 'message': 'User not found.'}), 404

@app.route('/verify-email', methods=['GET'])
def verify_email():
    token = request.args.get('token', '')
    if not token:
        return "Invalid or missing token.", 400
        
    token_data = VERIFICATION_TOKENS.get(token)
    if not token_data:
        return "Invalid or expired verification token.", 400
        
    if datetime.now() > token_data['expires']:
        del VERIFICATION_TOKENS[token]
        return "The verification link has expired. Please sign up again.", 400
        
    email = token_data['email']
    users = load_users()
    
    updated = False
    for user in users:
        if user['email'] == email:
            user['is_verified'] = True
            updated = True
            break
            
    if updated:
        save_users(users)
        del VERIFICATION_TOKENS[token]
        return """
        <html>
            <body style="font-family: sans-serif; text-align: center; margin-top: 50px; background-color: #0f1f0f; color: #d4af37;">
                <h2>Email Verified Successfully!</h2>
                <p>Your account is now active. You may now close this window and log in.</p>
                <br>
                <a href="/login.html" style="color: white; text-decoration: none; border: 1px solid #d4af37; padding: 10px 20px;">Return to Login</a>
            </body>
        </html>
        """
    else:
        return "User not found.", 404

# ─── Run Server ────────────────────────────────────────────

if __name__ == '__main__':
    print('\n  * Cadence Backend Running at http://127.0.0.1:5000\n')
    app.run(debug=True, port=5000)
