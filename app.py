from flask import Flask, render_template, request, redirect, url_for, session, flash
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Dummy user storage (temporary — use DB later)
users = {}

# ----------------------------
# HOME / INDEX ROUTE (Fix BuildError)
# ----------------------------
@app.route('/')
def index():
    # Redirect logged-in users to detection, others to login
    if 'username' in session:
        return redirect(url_for('detection'))
    return redirect(url_for('login'))

# ----------------------------
# REGISTER ROUTE
# ----------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users:
            flash("Username already exists! Please login.")
            return redirect(url_for('login'))

        users[username] = password
        flash("Registration successful! Please login now.")
        return redirect(url_for('login'))

    return render_template('register.html')

# ----------------------------
# LOGIN ROUTE
# ----------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users and users[username] == password:
            session['username'] = username
            flash("Login successful!")
            return redirect(url_for('detection'))
        else:
            flash('Invalid username or password!')
            return render_template('login.html')

    return render_template('login.html')

# ----------------------------
# DETECTION ROUTE (UPLOAD PAGE)
# ----------------------------
@app.route('/detection', methods=['GET', 'POST'])
def detection():
    if 'username' not in session:
        flash("Please log in first!")
        return redirect(url_for('login'))

    if request.method == 'POST':
        if 'video' not in request.files:
            flash('No file part in request')
            return redirect(url_for('detection'))

        video = request.files['video']
        if video.filename == '':
            flash('No file selected')
            return redirect(url_for('detection'))

        # Save uploaded video
        upload_folder = os.path.join('static', 'uploads')
        os.makedirs(upload_folder, exist_ok=True)
        video_path = os.path.join(upload_folder, video.filename)
        video.save(video_path)

        # ---- Model Placeholder ----
        result = "✅ Real Video Detected!"  # You can replace this with model output

        return render_template('result.html', result=result, video_path=video_path)

    return render_template('detection.html')

# ----------------------------
# LOGOUT ROUTE
# ----------------------------
@app.route('/logout')
def logout():
    session.pop('username', None)
    flash("You have been logged out.")
    return redirect(url_for('login'))

# ----------------------------
# ABOUT / CONTACT (OPTIONAL)
# ----------------------------
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# ----------------------------
# MAIN
# ----------------------------
if __name__ == '__main__':
    os.makedirs(os.path.join('static', 'uploads'), exist_ok=True)
    app.run(debug=True)
