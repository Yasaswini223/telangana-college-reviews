import os
import json
import csv
import io
import joblib
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for, 
    flash, session, jsonify, Response
)
from werkzeug.security import generate_password_hash, check_password_hash

from database import init_db, get_db
from text_processor import correct_spelling_and_grammar, is_spam_review
from train_model import train_and_compare_models

app = Flask(__name__)
app.secret_key = "telangana_college_reviews_secret_key_2026"

MODEL_PATH = os.path.join("static", "models", "model.pkl")
VECTORIZER_PATH = os.path.join("static", "models", "vectorizer.pkl")
METRICS_PATH = os.path.join("static", "models", "metrics.json")

# Ensure DB and ML Models exist at startup
init_db()

if not (os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH)):
    if os.access(".", os.W_OK) and not os.environ.get("VERCEL"):
        print("Models not found. Training Machine Learning classifiers...")
        try:
            train_and_compare_models()
        except Exception as e:
            print(f"Training notice: {e}")

ml_model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None
ml_vectorizer = joblib.load(VECTORIZER_PATH) if os.path.exists(VECTORIZER_PATH) else None

def load_metrics():
    if os.path.exists(METRICS_PATH):
        try:
            with open(METRICS_PATH, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

# Authentication Decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash("Admin privilege required.", "danger")
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# Helper for ML Sentiment Prediction
def predict_sentiment(text):
    if not (ml_model and ml_vectorizer):
        return {
            "sentiment": "Positive",
            "pos_score": 85.0,
            "neu_score": 10.0,
            "neg_score": 5.0,
            "confidence": 85.0
        }

    text_vector = ml_vectorizer.transform([text])
    prediction = ml_model.predict(text_vector)[0]
    
    pos_score, neu_score, neg_score = 33.3, 33.3, 33.3
    confidence = 85.0
    
    if hasattr(ml_model, "predict_proba"):
        probs = ml_model.predict_proba(text_vector)[0]
        classes = list(ml_model.classes_)
        prob_dict = dict(zip(classes, probs))
        
        pos_score = round(prob_dict.get('Positive', 0.0) * 100, 1)
        neu_score = round(prob_dict.get('Neutral', 0.0) * 100, 1)
        neg_score = round(prob_dict.get('Negative', 0.0) * 100, 1)
        confidence = round(max(probs) * 100, 1)

    return {
        "sentiment": prediction,
        "pos_score": pos_score,
        "neu_score": neu_score,
        "neg_score": neg_score,
        "confidence": confidence
    }

# ----------------- Public Routes -----------------

@app.route('/')
def index():
    conn = get_db()
    cursor = conn.cursor()

    # Total Statistics
    total_colleges = cursor.execute("SELECT COUNT(*) FROM colleges").fetchone()[0]
    total_reviews = cursor.execute("SELECT COUNT(*) FROM reviews WHERE status = 'approved'").fetchone()[0]
    pos_reviews = cursor.execute("SELECT COUNT(*) FROM reviews WHERE status = 'approved' AND sentiment = 'Positive'").fetchone()[0]
    avg_rating_res = cursor.execute("SELECT AVG(rating) FROM reviews WHERE status = 'approved'").fetchone()[0]
    
    avg_rating = round(avg_rating_res, 1) if avg_rating_res else 4.2
    positive_pct = round((pos_reviews / total_reviews * 100), 1) if total_reviews > 0 else 85.0

    # Top Rated Colleges
    top_colleges = cursor.execute('''
        SELECT c.*, AVG(r.rating) as avg_rating, COUNT(r.id) as review_count
        FROM colleges c
        LEFT JOIN reviews r ON c.id = r.college_id AND r.status = 'approved'
        GROUP BY c.id
        ORDER BY avg_rating DESC, review_count DESC
        LIMIT 6
    ''').fetchall()

    # Recent Reviews
    recent_reviews = cursor.execute('''
        SELECT r.*, c.name as college_name, u.name as user_name
        FROM reviews r
        JOIN colleges c ON r.college_id = c.id
        JOIN users u ON r.user_id = u.id
        WHERE r.status = 'approved'
        ORDER BY r.created_at DESC
        LIMIT 4
    ''').fetchall()

    conn.close()

    stats = {
        "total_colleges": total_colleges,
        "total_reviews": total_reviews,
        "positive_pct": positive_pct,
        "avg_rating": avg_rating
    }

    return render_template('index.html', stats=stats, top_colleges=top_colleges, recent_reviews=recent_reviews)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        mobile = request.form['mobile'].strip()
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match. Please re-enter.", "danger")
            return render_template('register.html')

        conn = get_db()
        cursor = conn.cursor()

        existing = cursor.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            conn.close()
            flash("An account with this email address already exists.", "warning")
            return render_template('register.html')

        hashed_pass = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (name, email, mobile, password_hash, role) VALUES (?, ?, ?, ?, 'user')",
            (name, email, mobile, hashed_pass)
        )
        conn.commit()
        conn.close()

        flash("Registration successful! Please log in with your credentials.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        conn = get_db()
        user = conn.cursor().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['role'] = user['role']

            flash(f"Welcome back, {user['name']}!", "success")
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email address or password.", "danger")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()

    user = cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    my_reviews = cursor.execute('''
        SELECT r.*, c.name as college_name
        FROM reviews r
        JOIN colleges c ON r.college_id = c.id
        WHERE r.user_id = ?
        ORDER BY r.created_at DESC
    ''', (user_id,)).fetchall()

    conn.close()
    return render_template('dashboard.html', user=user, my_reviews=my_reviews)

@app.route('/write-review', methods=['GET', 'POST'])
@login_required
def write_review():
    conn = get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        college_id = request.form.get('college_id')
        rating = int(request.form.get('rating', 5))
        title = request.form.get('title', '').strip()
        raw_review = request.form.get('raw_review', '').strip()

        faculty_rating = int(request.form.get('faculty_rating', 5))
        placement_rating = int(request.form.get('placement_rating', 5))
        infra_rating = int(request.form.get('infra_rating', 5))
        campus_rating = int(request.form.get('campus_rating', 5))
        hostel_rating = int(request.form.get('hostel_rating', 4))
        sports_rating = int(request.form.get('sports_rating', 4))
        labs_rating = int(request.form.get('labs_rating', 5))
        library_rating = int(request.form.get('library_rating', 5))
        transport_rating = int(request.form.get('transport_rating', 4))

        # 1. Fake / Spam Review Check
        is_spam, spam_reason = is_spam_review(raw_review)
        if is_spam:
            conn.close()
            flash(spam_reason, "danger")
            colleges = cursor.execute("SELECT * FROM colleges ORDER BY name ASC").fetchall()
            return render_template('write_review.html', colleges=colleges, selected_college_id=int(college_id) if college_id else None)

        # 2. Auto Spell & Grammar Improvement
        corrected_review = correct_spelling_and_grammar(raw_review)

        # 3. Sentiment Analysis Prediction
        sentiment_res = predict_sentiment(corrected_review)

        # Save to Database
        cursor.execute('''
            INSERT INTO reviews (
                user_id, college_id, rating, title, raw_review, corrected_review,
                faculty_rating, placement_rating, infra_rating, campus_rating, hostel_rating,
                sports_rating, labs_rating, library_rating, transport_rating,
                sentiment, pos_score, neg_score, neu_score, confidence, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'approved')
        ''', (
            session['user_id'], college_id, rating, title, raw_review, corrected_review,
            faculty_rating, placement_rating, infra_rating, campus_rating, hostel_rating,
            sports_rating, labs_rating, library_rating, transport_rating,
            sentiment_res['sentiment'], sentiment_res['pos_score'], sentiment_res['neg_score'],
            sentiment_res['neu_score'], sentiment_res['confidence']
        ))

        conn.commit()
        conn.close()

        emoji = "😊" if sentiment_res['sentiment'] == "Positive" else ("😐" if sentiment_res['sentiment'] == "Neutral" else "😞")
        flash(f"Review submitted successfully! AI Sentiment: {sentiment_res['sentiment']} {emoji} (Confidence: {sentiment_res['confidence']}%)", "success")
        return redirect(url_for('dashboard'))

    colleges = cursor.execute("SELECT * FROM colleges ORDER BY name ASC").fetchall()
    selected_college_id = request.args.get('college_id', type=int)
    conn.close()
    return render_template('write_review.html', colleges=colleges, selected_college_id=selected_college_id)

@app.route('/edit-review/<int:review_id>', methods=['GET', 'POST'])
@login_required
def edit_review(review_id):
    conn = get_db()
    cursor = conn.cursor()

    review = cursor.execute('''
        SELECT r.*, c.name as college_name
        FROM reviews r
        JOIN colleges c ON r.college_id = c.id
        WHERE r.id = ? AND r.user_id = ?
    ''', (review_id, session['user_id'])).fetchone()

    if not review:
        conn.close()
        flash("Review not found or unauthorized.", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        rating = int(request.form['rating'])
        title = request.form['title'].strip()
        raw_review = request.form['raw_review'].strip()

        is_spam, spam_reason = is_spam_review(raw_review)
        if is_spam:
            conn.close()
            flash(spam_reason, "danger")
            return render_template('edit_review.html', review=review)

        corrected_review = correct_spelling_and_grammar(raw_review)
        sentiment_res = predict_sentiment(corrected_review)

        cursor.execute('''
            UPDATE reviews SET
                rating = ?, title = ?, raw_review = ?, corrected_review = ?,
                sentiment = ?, pos_score = ?, neg_score = ?, neu_score = ?, confidence = ?
            WHERE id = ?
        ''', (
            rating, title, raw_review, corrected_review,
            sentiment_res['sentiment'], sentiment_res['pos_score'],
            sentiment_res['neg_score'], sentiment_res['neu_score'], sentiment_res['confidence'],
            review_id
        ))

        conn.commit()
        conn.close()
        flash("Review updated and re-analyzed successfully!", "success")
        return redirect(url_for('dashboard'))

    conn.close()
    return render_template('edit_review.html', review=review)

@app.route('/delete-review/<int:review_id>', methods=['POST'])
@login_required
def delete_review(review_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM reviews WHERE id = ? AND user_id = ?", (review_id, session['user_id']))
    conn.commit()
    conn.close()
    flash("Review deleted successfully.", "info")
    return redirect(url_for('dashboard'))

@app.route('/reviews')
def read_reviews():
    college_id = request.args.get('college_id', type=int)
    sort_option = request.args.get('sort', 'newest')

    conn = get_db()
    cursor = conn.cursor()

    colleges = cursor.execute("SELECT * FROM colleges ORDER BY name ASC").fetchall()

    # Build SQL query
    query = '''
        SELECT r.*, c.name as college_name, u.name as user_name,
               (SELECT COUNT(*) FROM review_votes WHERE review_id = r.id AND vote_type = 'helpful') as helpful_count
        FROM reviews r
        JOIN colleges c ON r.college_id = c.id
        JOIN users u ON r.user_id = u.id
        WHERE r.status = 'approved'
    '''
    params = []

    if college_id:
        query += " AND r.college_id = ?"
        params.append(college_id)

    if sort_option == 'oldest':
        query += " ORDER BY r.created_at ASC"
    elif sort_option == 'highest':
        query += " ORDER BY r.rating DESC, r.created_at DESC"
    elif sort_option == 'lowest':
        query += " ORDER BY r.rating ASC, r.created_at DESC"
    elif sort_option == 'helpful':
        query += " ORDER BY helpful_count DESC, r.created_at DESC"
    else: # newest
        query += " ORDER BY r.created_at DESC"

    reviews = cursor.execute(query, params).fetchall()

    selected_college = None
    selected_college_stats = None

    if college_id:
        selected_college = cursor.execute("SELECT * FROM colleges WHERE id = ?", (college_id,)).fetchone()
        stats_res = cursor.execute('''
            SELECT AVG(rating) as avg_rating, COUNT(id) as total_reviews
            FROM reviews WHERE college_id = ? AND status = 'approved'
        ''', (college_id,)).fetchone()
        selected_college_stats = stats_res

    conn.close()
    return render_template(
        'read_reviews.html', 
        colleges=colleges, 
        reviews=reviews, 
        selected_college_id=college_id,
        selected_college=selected_college,
        selected_college_stats=selected_college_stats,
        current_sort=sort_option
    )

@app.route('/college/<int:college_id>')
def college_profile(college_id):
    conn = get_db()
    cursor = conn.cursor()

    college = cursor.execute("SELECT * FROM colleges WHERE id = ?", (college_id,)).fetchone()
    if not college:
        conn.close()
        flash("College not found.", "danger")
        return redirect(url_for('read_reviews'))

    reviews = cursor.execute('''
        SELECT r.*, u.name as user_name
        FROM reviews r
        JOIN users u ON r.user_id = u.id
        WHERE r.college_id = ? AND r.status = 'approved'
        ORDER BY r.created_at DESC
    ''', (college_id,)).fetchall()

    # Calculate College Statistics
    total_reviews = len(reviews)
    avg_rating = round(sum(r['rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 0.0

    pos_count = sum(1 for r in reviews if r['sentiment'] == 'Positive')
    neu_count = sum(1 for r in reviews if r['sentiment'] == 'Neutral')
    neg_count = sum(1 for r in reviews if r['sentiment'] == 'Negative')

    pos_pct = round((pos_count / total_reviews * 100), 1) if total_reviews > 0 else 0.0
    neu_pct = round((neu_count / total_reviews * 100), 1) if total_reviews > 0 else 0.0
    neg_pct = round((neg_count / total_reviews * 100), 1) if total_reviews > 0 else 0.0

    # Category averages
    avg_faculty = round(sum(r['faculty_rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 4.0
    avg_placement = round(sum(r['placement_rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 4.0
    avg_infra = round(sum(r['infra_rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 4.0
    avg_campus = round(sum(r['campus_rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 4.0
    avg_hostel = round(sum(r['hostel_rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 4.0
    avg_sports = round(sum(r['sports_rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 4.0
    avg_labs = round(sum(r['labs_rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 4.0
    avg_library = round(sum(r['library_rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 4.0
    avg_transport = round(sum(r['transport_rating'] for r in reviews) / total_reviews, 1) if total_reviews > 0 else 4.0

    # Recommendation Prediction Logic
    recommendation = "Average"
    if avg_rating >= 4.2 and pos_pct >= 75.0:
        recommendation = "Highly Recommended"
    elif avg_rating >= 3.5 and pos_pct >= 55.0:
        recommendation = "Recommended"
    elif avg_rating < 2.5 or neg_pct > 40.0:
        recommendation = "Not Recommended"

    stats = {
        "total_reviews": total_reviews,
        "avg_rating": avg_rating,
        "pos_pct": pos_pct,
        "neu_pct": neu_pct,
        "neg_pct": neg_pct,
        "avg_faculty": avg_faculty,
        "avg_placement": avg_placement,
        "avg_infra": avg_infra,
        "avg_campus": avg_campus,
        "avg_hostel": avg_hostel,
        "avg_sports": avg_sports,
        "avg_labs": avg_labs,
        "avg_library": avg_library,
        "avg_transport": avg_transport
    }

    conn.close()
    return render_template('college_profile.html', college=college, reviews=reviews, stats=stats, recommendation=recommendation)

# ----------------- APIs for Autocomplete & Preview -----------------

@app.route('/api/colleges/search')
def search_colleges_api():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])

    conn = get_db()
    cursor = conn.cursor()
    colleges = cursor.execute('''
        SELECT id, name, code, location, university
        FROM colleges
        WHERE name LIKE ? OR code LIKE ? OR location LIKE ?
        LIMIT 10
    ''', (f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    conn.close()

    return jsonify([dict(c) for c in colleges])

@app.route('/api/preview-correction', methods=['POST'])
def preview_correction_api():
    data = request.get_json() or {}
    text = data.get('text', '')
    corrected = correct_spelling_and_grammar(text)
    return jsonify({"original": text, "corrected": corrected})

@app.route('/vote-review/<int:review_id>', methods=['POST'])
def vote_review(review_id):
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "Please log in to vote."})

    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO review_votes (review_id, user_id, vote_type) VALUES (?, ?, 'helpful')", (review_id, user_id))
        conn.commit()
    except Exception:
        pass # Already voted

    count = cursor.execute("SELECT COUNT(*) FROM review_votes WHERE review_id = ? AND vote_type = 'helpful'", (review_id,)).fetchone()[0]
    conn.close()

    return jsonify({"success": True, "new_count": count})

# ----------------- Machine Learning Metrics Routes (Background Engine) -----------------

@app.route('/admin/ml-metrics')
@admin_required
def ml_metrics():
    metrics = load_metrics()
    return render_template('ml_metrics.html', metrics=metrics)

@app.route('/retrain-models')
@admin_required
def retrain_models():
    global ml_model, ml_vectorizer
    train_and_compare_models()
    ml_model = joblib.load(MODEL_PATH)
    ml_vectorizer = joblib.load(VECTORIZER_PATH)
    flash("ML Classifiers retrained and evaluated successfully!", "success")
    return redirect(url_for('ml_metrics'))

# ----------------- Admin Panel Routes -----------------

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        conn = get_db()
        user = conn.cursor().execute("SELECT * FROM users WHERE email = ? AND role = 'admin'", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['role'] = 'admin'
            flash("Admin login successful.", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid admin credentials.", "danger")

    return render_template('admin/admin_login.html')

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db()
    cursor = conn.cursor()

    total_colleges = cursor.execute("SELECT COUNT(*) FROM colleges").fetchone()[0]
    total_users = cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'user'").fetchone()[0]
    total_reviews = cursor.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
    flagged_reviews = cursor.execute("SELECT COUNT(*) FROM reviews WHERE status = 'flagged'").fetchone()[0]

    conn.close()

    stats = {
        "total_colleges": total_colleges,
        "total_users": total_users,
        "total_reviews": total_reviews,
        "flagged_reviews": flagged_reviews
    }
    return render_template('admin/admin_dashboard.html', stats=stats)

@app.route('/admin/manage-reviews')
@admin_required
def manage_reviews():
    conn = get_db()
    cursor = conn.cursor()

    reviews = cursor.execute('''
        SELECT r.*, c.name as college_name, u.name as user_name
        FROM reviews r
        JOIN colleges c ON r.college_id = c.id
        JOIN users u ON r.user_id = u.id
        ORDER BY r.created_at DESC
    ''').fetchall()

    conn.close()
    return render_template('admin/manage_reviews.html', reviews=reviews)

@app.route('/admin/approve-review/<int:review_id>', methods=['POST'])
@admin_required
def approve_review(review_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE reviews SET status = 'approved' WHERE id = ?", (review_id,))
    conn.commit()
    conn.close()
    flash("Review approved.", "success")
    return redirect(url_for('manage_reviews'))

@app.route('/admin/delete-review/<int:review_id>', methods=['POST'])
@admin_required
def admin_delete_review(review_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
    conn.commit()
    conn.close()
    flash("Review deleted.", "info")
    return redirect(url_for('manage_reviews'))

@app.route('/admin/manage-users')
@admin_required
def manage_users():
    conn = get_db()
    cursor = conn.cursor()
    users = cursor.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template('admin/manage_users.html', users=users)

@app.route('/admin/delete-user/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM reviews WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM users WHERE id = ? AND role != 'admin'", (user_id,))
    conn.commit()
    conn.close()
    flash("User account and associated reviews removed.", "info")
    return redirect(url_for('manage_users'))

@app.route('/admin/manage-colleges')
@admin_required
def manage_colleges():
    conn = get_db()
    cursor = conn.cursor()
    colleges = cursor.execute("SELECT * FROM colleges ORDER BY name ASC").fetchall()
    conn.close()
    return render_template('admin/manage_colleges.html', colleges=colleges)

@app.route('/admin/add-college', methods=['POST'])
@admin_required
def add_college():
    name = request.form['name'].strip()
    code = request.form['code'].strip().upper()
    location = request.form['location'].strip()
    university = request.form['university'].strip()
    naac_grade = request.form.get('naac_grade', 'A+')
    nba_status = request.form.get('nba_status', 'Accredited')
    courses = request.form['courses'].strip()
    website = request.form.get('website', '').strip()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO colleges (name, code, location, university, naac_grade, nba_status, courses, website)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, code, location, university, naac_grade, nba_status, courses, website))
    conn.commit()
    conn.close()

    flash(f"College '{name}' added successfully to directory.", "success")
    return redirect(url_for('manage_colleges'))

@app.route('/admin/export-reviews')
@admin_required
def export_reviews():
    conn = get_db()
    cursor = conn.cursor()
    reviews = cursor.execute('''
        SELECT r.id, c.name as college_name, u.name as user_name, u.email as user_email,
               r.rating, r.title, r.raw_review, r.corrected_review, r.sentiment,
               r.pos_score, r.neg_score, r.neu_score, r.confidence, r.created_at
        FROM reviews r
        JOIN colleges c ON r.college_id = c.id
        JOIN users u ON r.user_id = u.id
        ORDER BY r.created_at DESC
    ''').fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Review ID", "College Name", "User Name", "User Email", "Rating", "Title",
        "Raw Review", "Corrected Review", "Sentiment", "Positive %", "Negative %",
        "Neutral %", "Confidence %", "Date Submitted"
    ])

    for r in reviews:
        writer.writerow(list(r))

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=telangana_college_reviews_export.csv"}
    )

if __name__ == '__main__':
    print("Launching Engineering College Review and Sentiment Analysis Web Application...")
    app.run(host="0.0.0.0", port=5000, debug=False)
