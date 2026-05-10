const API_URL = 'http://127.0.0.1:5000';

// ─── Show Message Helper ───────────────────────────────────

function showMessage(elementId, text, isSuccess) {
    const el = document.getElementById(elementId);
    el.textContent = text;
    el.style.color = isSuccess ? '#4caf50' : '#ff5252';
}

// ─── DOM Ready ─────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {

    // ── Login Form (on login.html) ──
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async (event) => {
            event.preventDefault();

            const email = document.getElementById('loginEmail').value;
            const password = document.getElementById('loginPassword').value;

            try {
                const res = await fetch(`${API_URL}/login`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });
                const data = await res.json();
                showMessage('loginMessage', data.message, data.success);
            } catch (err) {
                showMessage('loginMessage', 'Could not connect to server. Is the Flask backend running?', false);
            }
        });
    }

    // ── Signup Form (on signup.html) ──
    const signupForm = document.getElementById('signupForm');
    if (signupForm) {
        signupForm.addEventListener('submit', async (event) => {
            event.preventDefault();

            const email = document.getElementById('signupEmail').value;
            const password = document.getElementById('signupPassword').value;
            const confirm = document.getElementById('signupConfirm').value;

            if (password !== confirm) {
                showMessage('signupMessage', 'Passwords do not match.', false);
                return;
            }

            // Check reCAPTCHA
            const recaptchaResponse = grecaptcha.getResponse();
            if (!recaptchaResponse) {
                showMessage('signupMessage', 'Please complete the CAPTCHA.', false);
                return;
            }

            try {
                const res = await fetch(`${API_URL}/signup`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password, recaptcha_token: recaptchaResponse })
                });
                const data = await res.json();
                showMessage('signupMessage', data.message, data.success);

                // Redirect to login page after successful signup
                if (data.success) {
                    setTimeout(() => { window.location.href = 'login.html'; }, 2000);
                }
            } catch (err) {
                showMessage('signupMessage', 'Could not connect to server. Is the Flask backend running?', false);
            }

            // Reset reCAPTCHA after each attempt
            grecaptcha.reset();
        });
    }

    // ── Forgot Password Form (on forgot_password.html) ──
    const forgotForm = document.getElementById('forgotForm');
    if (forgotForm) {
        forgotForm.addEventListener('submit', async (event) => {
            event.preventDefault();
            const email = document.getElementById('forgotEmail').value;
            const btn = document.getElementById('forgotBtn');
            btn.disabled = true;
            btn.textContent = 'Sending...';

            try {
                const res = await fetch(`${API_URL}/forgot-password`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email })
                });
                const data = await res.json();
                showMessage('forgotMessage', data.message, data.success);
            } catch (err) {
                showMessage('forgotMessage', 'Could not connect to server.', false);
            } finally {
                btn.disabled = false;
                btn.textContent = 'Send Reset Link';
            }
        });
    }

    // ── Reset Password Form (on reset_password.html) ──
    const resetForm = document.getElementById('resetForm');
    if (resetForm) {
        resetForm.addEventListener('submit', async (event) => {
            event.preventDefault();
            const password = document.getElementById('resetPassword').value;
            const confirm = document.getElementById('resetConfirm').value;
            
            if (password !== confirm) {
                showMessage('resetMessage', 'Passwords do not match.', false);
                return;
            }

            // Get token from URL
            const urlParams = new URLSearchParams(window.location.search);
            const token = urlParams.get('token');

            if (!token) {
                showMessage('resetMessage', 'Invalid or missing reset token.', false);
                return;
            }

            const btn = document.getElementById('resetBtn');
            btn.disabled = true;
            btn.textContent = 'Updating...';

            try {
                const res = await fetch(`${API_URL}/reset-password`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ token, new_password: password })
                });
                const data = await res.json();
                showMessage('resetMessage', data.message, data.success);
                
                if (data.success) {
                    setTimeout(() => { window.location.href = 'login.html'; }, 3000);
                }
            } catch (err) {
                showMessage('resetMessage', 'Could not connect to server.', false);
            } finally {
                btn.disabled = false;
                btn.textContent = 'Change Password';
            }
        });
    }

});