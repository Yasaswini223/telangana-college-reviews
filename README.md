# Engineering College Review and Sentiment Analysis System

A comprehensive web application designed for students to register, log in, write genuine reviews, browse existing reviews, and automatically analyze overall sentiment (Positive, Negative, Neutral) for **Engineering Colleges in Telangana, India** using Machine Learning and Natural Language Processing (NLP).

Deployed : https://telangana-college-reviews.vercel.app/
---

## Key Features

- **Exclusive Focus on Telangana Engineering Colleges**: Pre-loaded catalog containing **100 Telangana Engineering Colleges** (CBIT, Vasavi, VNR VJIET, GRIET, MGIT, CVR, SNIST, Anurag University, BVRIT, IARE, MLRIT, ACE, VBIT, KPRIT, JNTUH UCE, GNITS, Stanley, etc.).
- **Searchable Autocomplete Dropdown**: Real-time college search bar and dropdown support.
- **Auto Spell Correction & Grammar Improvement**: Detects and fixes typos (`facalty` -> `faculty`, `plcement` -> `placement`, `campuus` -> `campus`, `goodd` -> `good`) before storage.
- **Fake Review & Spam Detection**: Automatically flags keyboard smashing (`AAAAAA`, `asdfghjkl`), repeated word spam (`Good Good Good`), and short reviews with *"Please write a genuine review."*
- **Machine Learning Sentiment Engine**:
  - Trains and compares 4 Machine Learning classifiers: **Logistic Regression, Multinomial Naive Bayes, Support Vector Machine (Linear SVC), and Random Forest**.
  - Feature extraction using **TF-IDF Vectorizer**.
  - Automatically evaluates Accuracy, Precision, Recall, F1 Score, Confusion Matrix and selects the best model.
  - Generates prediction scores (Positive %, Negative %, Neutral %), Confidence %, and Emojis (😊 Positive, 😐 Neutral, 😞 Negative).
- **College Profile & Analytics**:
  - Interactive **Chart.js Sentiment Pie Chart**.
  - Category performance ratings (Faculty, Placements, Infrastructure, Campus Life, Hostel, Sports, Labs, Library, Transport).
  - AI Recommendation Prediction (**Highly Recommended**, **Recommended**, **Average**, **Not Recommended**).
- **User Dashboard & Authentication**:
  - Register, Login, Remember Me, Password Recovery.
  - User Dashboard to manage, edit, and delete personal reviews.
  - Helpful voting system for community reviews.
- **Admin Moderator Panel**:
  - Admin login (`admin@campusreviews.com` / `admin123`).
  - Manage users, moderate/approve flagged spam reviews, add/edit colleges, export dataset as CSV.

---

## Project Structure

```
telangana_college_reviews/
├── app.py                      # Flask Application Entry Point & Web Server
├── database.py                 # SQLite database schema, 100 Telangana colleges & review seeder
├── train_model.py              # ML classifier comparison, evaluation & serialization script
├── text_processor.py           # Auto spell/grammar correction & fake review detector
├── dataset_generator.py        # Generates sample review training dataset
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation & execution guide
├── static/
│   ├── css/
│   │   └── style.css           # Bootstrap 5 extension, glassmorphism, responsive styles
│   ├── js/
│   │   ├── main.js             # Autocomplete search, star rating input, live preview
│   │   └── charts.js           # Chart.js pie & bar chart rendering
│   └── models/
│       ├── model.pkl           # Trained best ML classifier
│       ├── vectorizer.pkl      # Saved TF-IDF Vectorizer
│       └── metrics.json        # Saved evaluation & comparison metrics
└── templates/
    ├── base.html               # Base layout (Navbar & Footer)
    ├── index.html              # Home Page (Hero, Search, Top Colleges, Stats)
    ├── login.html              # Login Page & Forgot Password modal
    ├── register.html           # Student Registration
    ├── dashboard.html          # User Dashboard
    ├── write_review.html       # Review Submission & Real-time Spellcheck Preview
    ├── edit_review.html        # Review Edit Form
    ├── read_reviews.html       # Browse & Filter Reviews
    ├── college_profile.html    # College Profile page & Sentiment Pie Chart
    ├── ml_metrics.html         # ML Model Comparison & Accuracy Metrics
    └── admin/
        ├── admin_login.html    # Admin Login
        ├── admin_dashboard.html# Admin Dashboard & Statistics
        ├── manage_reviews.html # Spam Review Moderation
        ├── manage_users.html   # User Account Management
        └── manage_colleges.html# College Directory Management
```

---

## Installation & Setup Instructions

### Prerequisites
- Python 3.8+ or Anaconda / Spyder 3 environment.

### 1. Install Dependencies
Navigate to the project folder and run:
```bash
pip install -r requirements.txt
```

### 2. Initialize Database & Seed Colleges
Run the database script to set up SQLite and populate 100 Telangana engineering colleges along with initial sample reviews:
```bash
python database.py
```

### 3. Train Machine Learning Models
Execute the training script to evaluate all 4 ML algorithms (Logistic Regression, Naive Bayes, SVM, Random Forest) and automatically save the best performing model:
```bash
python train_model.py
```

### 4. Run the Web Application
Start the Flask web server:
```bash
python app.py
```
Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

---

## Running in Spyder 3 / Anaconda

1. Open **Spyder 3**.
2. Set the working directory to `telangana_college_reviews`.
3. Open `train_model.py` and click **Run** (`F5`) to generate models.
4. Open `app.py` and click **Run** (`F5`).
5. Access the application in your browser at `http://127.0.0.1:5000`.

---

