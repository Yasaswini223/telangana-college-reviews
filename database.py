import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = "campus_reviews.db"

def get_db_path():
    if os.environ.get("VERCEL") or not os.access(".", os.W_OK):
        tmp_db = os.path.join("/tmp", "campus_reviews.db")
        if not os.path.exists(tmp_db) and os.path.exists(DB_PATH):
            import shutil
            try:
                shutil.copy(DB_PATH, tmp_db)
            except Exception:
                pass
        return tmp_db
    return DB_PATH

def get_db():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# List of 100 Telangana Engineering Colleges
TELANGANA_COLLEGES = [
    ("ACE Engineering College", "ACE", "Ankushapur, Ghatkesar, Medchal", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Civil, Mech", "https://aceec.ac.in"),
    ("Vignana Bharathi Institute of Technology (VBIT)", "VBIT", "Ghatkesar, Medchal-Malkajgiri", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, IT, EEE, AI & ML, Data Science", "https://vbit.edu.in"),
    ("KPRIT - KPR Institute of Technology", "KPRIT", "Ghanpur, Ghatkesar", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Civil, Mech", "https://kprit.ac.in"),
    ("MLR Institute of Technology", "MLRIT", "Dundigal, Hyderabad", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, Aeronautical, ECE, IT, AI & ML", "https://mlrit.ac.in"),
    ("CMR Engineering College", "CMREC", "Kandlakoya, Medchal", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, IT, AI & ML, Cyber Security", "https://cmrec.ac.in"),
    ("G. Narayanamma Institute of Technology and Science (GNITS)", "GNITS", "Shaikpet, Hyderabad", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, AI & ML (For Women)", "https://gnits.ac.in"),
    ("Gokaraju Rangaraju Institute of Engineering and Technology (GRIET)", "GRIET", "Bachupally, Hyderabad", "JNTUH (Autonomous)", "A++", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Civil, Mech", "https://griet.ac.in"),
    ("Chaitanya Bharathi Institute of Technology (CBIT)", "CBIT", "Gandipet, Hyderabad", "OU (Autonomous)", "A++", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Biotech, Mech, Civil", "https://cbit.ac.in"),
    ("Mahatma Gandhi Institute of Technology (MGIT)", "MGIT", "Gandipet, Hyderabad", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, Mechatronics, Metallurgy", "https://mgit.ac.in"),
    ("Vasavi College of Engineering", "VCE", "Ibrahimbagh, Hyderabad", "OU (Autonomous)", "A++", "Accredited", "CSE, ECE, EEE, IT, Civil, Mechanical", "https://vce.ac.in"),
    ("CVR College of Engineering", "CVR", "Vastunagar, Ibrahimpatnam", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Data Science", "https://cvr.ac.in"),
    ("VNR Vignana Jyothi Institute of Engineering & Tech (VNR VJIET)", "VNRVJIET", "Bachupally, Hyderabad", "JNTUH (Autonomous)", "A++", "Accredited", "CSE, ECE, EEE, IT, Automobile, AE, Civil, Mech", "https://vnrvjiet.ac.in"),
    ("Malla Reddy Engineering College (MREC)", "MREC", "Maisammaguda, Dhulapally", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, Mining, Civil, Mech, IT", "https://mrec.ac.in"),
    ("B.V. Raju Institute of Technology (BVRIT)", "BVRIT", "Narsapur, Medak", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, Chemical, Biomedical, IT", "https://bvrit.ac.in"),
    ("Sreenidhi Institute of Science and Technology (SNIST)", "SNIST", "Yamnampet, Ghatkesar", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, ECM, Civil, Mech", "https://sreenidhi.edu.in"),
    ("Anurag University", "AU", "Venkatapur, Ghatkesar", "Private University", "A+", "Accredited", "CSE, ECE, AI & ML, Data Science, Pharmacy, Civil", "https://anurag.edu.in"),
    ("Institute of Aeronautical Engineering (IARE)", "IARE", "Dundigal, Hyderabad", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, Aeronautical, ECE, EEE, IT, AI & ML", "https://iare.ac.in"),
    ("Geethanjali College of Engineering and Technology", "GCET", "Cheeryal, Keesara", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Civil, Mech", "https://geethanjaliinstitutions.com"),
    ("Maturi Venkata Subba Rao (MVSR) Engineering College", "MVSR", "Nadergul, Hyderabad", "OU (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, Automobile, Civil, Mech", "https://mvsrec.edu.in"),
    ("Methodist College of Engineering and Technology", "MCET", "Abids, Hyderabad", "OU (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, Civil, Mechanical", "https://methodist.edu.in"),
    ("Lords Institute of Engineering and Technology", "LIET", "Himayat Sagar, Hyderabad", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Civil, Mech", "https://lords.ac.in"),
    ("St. Martin's Engineering College", "SMEC", "Dhulapally, Secunderabad", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, IT, AI & ML, Data Science, Civil", "https://smec.ac.in"),
    ("Marri Laxman Reddy Institute of Technology & Management", "MLRTM", "Dundigal, Hyderabad", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mechanical", "https://mlrtm.ac.in"),
    ("TKR College of Engineering and Technology", "TKRCET", "Meerpet, Hyderabad", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mechanical", "https://tkrcet.ac.in"),
    ("JNTUH University College of Engineering Science & Tech", "JNTUH-UCE", "Kukatpally, Hyderabad", "JNTUH (Constituent)", "A+", "Accredited", "CSE, ECE, EEE, Chemical, Metallurgical, Civil, Mech", "https://jntuhceh.ac.in"),
    ("Stanley College of Engineering and Technology for Women", "STANLEY", "Abids, Hyderabad", "OU (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, AI & ML (For Women)", "https://stanley.edu.in"),
    ("Vardhaman College of Engineering", "VCE-HYD", "Kacharam, Shamshabad", "JNTUH (Autonomous)", "A++", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Mech, Civil", "https://vardhaman.org"),
    ("Kakatiya Institute of Technology and Science (KITS)", "KITSW", "Yerragattu Hillock, Warangal", "KU (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Civil, Mech", "https://kitsw.ac.in"),
    ("SR University", "SRU", "Ananthasagar, Warangal", "Private University", "A", "Accredited", "CSE, ECE, EEE, AI & ML, Civil, Mech", "https://sru.edu.in"),
    ("Matrusri Engineering College", "MEC", "Saidabad, Hyderabad", "OU (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, Civil, Mechanical", "https://matrusri.edu.in"),
    ("Neil Gogte Institute of Technology (NGIT)", "NGIT", "Kachawanisingaram, Uppal", "JNTUH", "A", "Applied", "CSE, IT, AI & ML, Data Science", "https://ngit.ac.in"),
    ("Sreyas Institute of Engineering and Technology", "SIET", "Nagole, Hyderabad", "JNTUH", "A", "Accredited", "CSE, ECE, IT, AI & ML, Mechanical", "https://sreyas.ac.in"),
    ("Malla Reddy College of Engineering for Women", "MRCEW", "Maisammaguda, Dhulapally", "JNTUH", "A", "Accredited", "CSE, ECE, IT, AI & ML (For Women)", "https://mrcew.ac.in"),
    ("CMR Technical Campus", "CMRTC", "Kandlakoya, Medchal", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, IT, AI & ML, Data Science", "https://cmrtc.ac.in"),
    ("CMR Institute of Technology", "CMRIT", "Kandlakoya, Medchal", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, IT, AI & ML, Civil, Mech", "https://cmritonline.ac.in"),
    ("Malla Reddy College of Engineering & Technology (MRCET)", "MRCET", "Maisammaguda, Dhulapally", "JNTUH (Autonomous)", "A+", "Accredited", "Aeronautical, CSE, ECE, IT, AI & ML", "https://mrcet.com"),
    ("BVRIT Hyderabad College of Engineering for Women", "BVRITH", "Nizampet, Bachupally", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, AI & ML (For Women)", "https://bvrithyderabad.edu.in"),
    ("University College of Engineering, Osmania University", "UCEOU", "Amberpet, Hyderabad", "OU (Constituent)", "A+", "Accredited", "CSE, ECE, EEE, Civil, Mech, Biomedical", "https://uceou.edu"),
    ("Keshav Memorial Institute of Technology (KMIT)", "KMIT", "Narayanguda, Hyderabad", "JNTUH (Autonomous)", "A", "Accredited", "CSE, IT, AI & ML, Data Science", "https://kmit.in"),
    ("KG Reddy College of Engineering and Technology", "KGRCET", "Moinabad, Ranga Reddy", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, AI & ML, Civil, Mech", "https://kgr.ac.in"),
    ("Guru Nanak Institutions Technical Campus", "GNITC", "Ibrahimpatnam, Ranga Reddy", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, Pharmacy, Mech", "https://gniindia.org"),
    ("Guru Nanak Institute of Technology (GNIT)", "GNIT", "Ibrahimpatnam, Ranga Reddy", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://gnithyd.ac.in"),
    ("Bharat Institute of Engineering and Technology", "BIET", "Ibrahimpatnam, Ranga Reddy", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://biet.ac.in"),
    ("TKR College of Engineering and Technology (Autonomous)", "TKRCET-A", "Meerpet, Saroornagar", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://tkrcet.ac.in"),
    ("Teegala Krishna Reddy Engineering College", "TKREC", "Meerpet, Hyderabad", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://tkrec.ac.in"),
    ("JNTUH University College of Engineering Sultanpur", "JNTUH-CES", "Sultanpur, Sangareddy", "JNTUH (Constituent)", "A", "Accredited", "CSE, ECE, Mechanical, Civil, Environmental", "https://jntuhces.ac.in"),
    ("JNTUH University College of Engineering Manthani", "JNTUH-CEM", "Manthani, Peddapalli", "JNTUH (Constituent)", "A", "Accredited", "CSE, ECE, EEE, Mining, Civil, Mech", "https://jntuhcem.ac.in"),
    ("JNTUH University College of Engineering Jagtial", "JNTUH-CEJ", "Nachupally, Jagtial", "JNTUH (Constituent)", "A", "Accredited", "CSE, ECE, EEE, IT, Mechanical", "https://jntuhcej.ac.in"),
    ("Nalla Malla Reddy Engineering College", "NMREC", "Divyanagar, Ghatkesar", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://nmrec.edu.in"),
    ("Sphoorthy Engineering College", "SPHN", "Nadergul, Saroornagar", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, AI & ML, Data Science", "https://sphoorthyengg.ac.in"),
    ("St. Peter's Engineering College", "SPEC", "Dundigal, Hyderabad", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://stpetershyd.com"),
    ("Bandari Srinivas Institute of Technology", "BSIT", "Chevella, Ranga Reddy", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://bsit.ac.in"),
    ("Holy Mary Institute of Technology and Science", "HITS", "Bogaram, Keesara", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Civil, Mech, Mining", "https://hits.ac.in"),
    ("JB Institute of Engineering and Technology (JBIET)", "JBIET", "Yenkapally, Moinabad", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, ECM, Civil, Mech", "https://jbiet.edu.in"),
    ("Joginpally B.R. Engineering College", "JBREC", "Yenkapally, Moinabad", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT, Mech", "https://jbrec.edu.in"),
    ("Bhaskar Engineering College", "BEC", "Yenkapally, Moinabad", "JNTUH", "B++", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://jbrec.edu.in"),
    ("Kasi Reddy Narayan Reddy College of Engineering", "KNRR", "Research Park, Abdullapurmet", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://knrcer.ac.in"),
    ("Visweswaraya College of Engineering and Technology", "VCET", "MP Patelguda, Ibrahimpatnam", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://vcethyd.ac.in"),
    ("AVN Institute of Engineering and Technology", "AVNIET", "Ibrahimpatnam, Ranga Reddy", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Civil, Mech", "https://avniet.ac.in"),
    ("Scientific Institute of Technology", "SIT", "Ibrahimpatnam, Ranga Reddy", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://scientific.ac.in"),
    ("Samskruti College of Engineering and Technology", "SCET", "Kondapur, Ghatkesar", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Civil, Mech", "https://samskruti.ac.in"),
    ("Global Institute of Engineering and Technology", "GIET", "Chilkur, Moinabad", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Civil, Mech", "https://giethyd.ac.in"),
    ("Ayyappa Institute of Computer Sciences", "AICS", "Damargidda, Chevella", "JNTUH", "B+", "Applied", "CSE, IT, MCA", "https://aics.ac.in"),
    ("Vidya Jyothi Institute of Technology (VJIT)", "VJIT", "Aziznagar, C.B. Post, Hyderabad", "JNTUH (Autonomous)", "A+", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Civil, Mech", "https://vjit.ac.in"),
    ("Princeton College of Engineering and Technology", "PCET", "Ankushapur, Ghatkesar", "JNTUH", "B", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://princeton.ac.in"),
    ("Kommuri Pratap Reddy Institute of Technology", "KPRIT-A", "Ghanpur, Ghatkesar", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Civil, Mech", "https://kprit.ac.in"),
    ("SLC's College of Engineering and Technology", "SLC", "Piglipur, Hayathnagar", "JNTUH", "B", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://slc.ac.in"),
    ("Vijay Rural Engineering College", "VREC", "Manikbhandar, Nizamabad", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://vrec.ac.in"),
    ("Kshatriya College of Engineering", "KCEA", "Armoor, Nizamabad", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://kcea.ac.in"),
    ("Shadan College of Engineering and Technology", "SCET-HYD", "Peerancheru, Hyderabad", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Mech", "https://scet.in"),
    ("Deccan College of Engineering and Technology", "DCET", "Darussalam, Aghapura", "OU", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://deccancollege.ac.in"),
    ("ISL Engineering College", "ISLEC", "Bandlaguda, Chandrayangutta", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://islecache.ac.in"),
    ("Nawab Shah Alam Khan College of Engineering", "NSAKCET", "Malakpet, Hyderabad", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://nsakcet.ac.in"),
    ("DCET - Deccan College of Engineering (Autonomous)", "DCET-A", "Darussalam, Hyderabad", "OU", "A+", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://deccancollege.ac.in"),
    ("Mumtaz College of Engineering and Technology", "MCET-HYD", "Malakpet, Hyderabad", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://mumtaz.ac.in"),
    ("Royal Institute of Technology and Science", "RITS", "Damargidda, Chevella", "JNTUH", "B", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://rits.ac.in"),
    ("Mina Institute of Engineering and Technology for Women", "MINA", "Miryalguda, Nalgonda", "JNTUH", "B+", "Applied", "CSE, ECE, EEE (For Women)", "https://mina.ac.in"),
    ("Ramananda Tirtha Engineering College", "RTEC", "Nalgonda", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://rtec.ac.in"),
    ("KITS Warangal (Singapur)", "KITSS", "Singapur, Huzurabad, Karimnagar", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Civil, Mech", "https://kitssingapuram.ac.in"),
    ("Jyothishmathi Institute of Technology and Science", "JITS", "Ramakrishna Colony, Karimnagar", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://jits.ac.in"),
    ("Trinity College of Engineering and Technology", "TCET", "Peddapalli Road, Karimnagar", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://trinity.ac.in"),
    ("Vagdevi College of Engineering", "VCEW", "Bollikunta, Warangal", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://vaagdevi.edu.in"),
    ("Vaagdevi Engineering College", "VECW", "Bollikunta, Warangal", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, AI & ML, Mech", "https://vecw.edu.in"),
    ("Jayamukhi Institute of Technological Sciences", "JITS-WGL", "Narsampet, Warangal", "JNTUH (Autonomous)", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://jayamukhi.ac.in"),
    ("Sumathi Reddy Institute of Technology for Women", "SRITW", "Ananthasagar, Warangal", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT (For Women)", "https://sritw.org"),
    ("Balaji Institute of Technology and Science", "BITS-WGL", "Laknepally, Narsampet", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Civil, Mech", "https://bitswgl.ac.in"),
    ("Talla Padmavathi College of Engineering", "TPCE", "Kazipet, Warangal", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://tpce.ac.in"),
    ("Vinuthna Institute of Technology and Science", "VITS-WGL", "Hasanparthy, Warangal", "JNTUH", "B", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://vitswgl.ac.in"),
    ("Anusuya Devi Institute of Technology", "ADIT", "Jangaon, Warangal", "JNTUH", "B", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://adit.ac.in"),
    ("Khammam Institute of Technology and Sciences", "KITS-KMM", "Ponnekal, Khammam", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://kitskhammam.ac.in"),
    ("Swarna Bharathi Institute of Science and Technology", "SBIT", "Pakabanda Bazar, Khammam", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT, Civil, Mech", "https://sbit.ac.in"),
    ("Vijaya Engineering College", "VEC-KMM", "Ammapalem, Khammam", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://vijayacolleges.ac.in"),
    ("Mother Teresa Institute of Science and Technology", "MIST", "Sathupally, Khammam", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Mining, Civil, Mech", "https://mist.in"),
    ("Adams Engineering College", "ADAMS", "Palwancha, Bhadradri Kothagudem", "JNTUH", "B", "Applied", "CSE, ECE, EEE, Mining, Mech", "https://adams.ac.in"),
    ("Abdul Kalam Institute of Technological Sciences", "AKITS", "Vepalagadda, Kothagudem", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Mining, Mech", "https://akits.ac.in"),
    ("Katuri Medical & Engineering Institute", "KMEI", "Mahabubnagar", "JNTUH", "B", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://katuri.ac.in"),
    ("Jayaprakash Narayan College of Engineering", "JPNCE", "Dharmapur, Mahabubnagar", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, Civil, Mech", "https://jpnce.ac.in"),
    ("Sree Visvesvaraya Institute of Technology and Science", "SVITS-MBNR", "Chowderpally, Mahabubnagar", "JNTUH", "B+", "Applied", "CSE, ECE, EEE, Civil, Mech", "https://svitsmbnr.ac.in"),
    ("Dr. VRK Women's College of Engineering and Technology", "VRK", "Aziznagar, Moinabad", "JNTUH", "A", "Accredited", "CSE, ECE, EEE, IT (For Women)", "https://drvrkwomensengg.com")
]

def init_db():
    try:
        conn = get_db()
        cursor = conn.cursor()

        # Users Table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            mobile TEXT,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')

        # Colleges Table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS colleges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            code TEXT NOT NULL,
            location TEXT NOT NULL,
            university TEXT NOT NULL,
            naac_grade TEXT DEFAULT 'A',
            nba_status TEXT DEFAULT 'Accredited',
            courses TEXT NOT NULL,
            website TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')

        # Reviews Table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            college_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            title TEXT NOT NULL,
            raw_review TEXT NOT NULL,
            corrected_review TEXT NOT NULL,
            faculty_rating INTEGER DEFAULT 4,
            placement_rating INTEGER DEFAULT 4,
            infra_rating INTEGER DEFAULT 4,
            campus_rating INTEGER DEFAULT 4,
            hostel_rating INTEGER DEFAULT 4,
            sports_rating INTEGER DEFAULT 4,
            labs_rating INTEGER DEFAULT 4,
            library_rating INTEGER DEFAULT 4,
            transport_rating INTEGER DEFAULT 4,
            sentiment TEXT NOT NULL,
            pos_score REAL DEFAULT 0.0,
            neg_score REAL DEFAULT 0.0,
            neu_score REAL DEFAULT 0.0,
            confidence REAL DEFAULT 0.0,
            status TEXT DEFAULT 'approved',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (college_id) REFERENCES colleges (id)
        )
        ''')

        # Helpful votes table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS review_votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            review_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            vote_type TEXT CHECK(vote_type IN ('helpful', 'unhelpful')),
            UNIQUE(review_id, user_id),
            FOREIGN KEY (review_id) REFERENCES reviews (id),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        ''')

        # Seed Admin User if not existing
        cursor.execute("SELECT id FROM users WHERE email = 'admin@campusreviews.com'")
        if not cursor.fetchone():
            admin_pass = generate_password_hash("admin123")
            cursor.execute(
                "INSERT INTO users (name, email, mobile, password_hash, role) VALUES (?, ?, ?, ?, ?)",
                ("System Admin", "admin@campusreviews.com", "9876543210", admin_pass, "admin")
            )

        # Seed Student User if not existing
        cursor.execute("SELECT id FROM users WHERE email = 'student@example.com'")
        if not cursor.fetchone():
            student_pass = generate_password_hash("student123")
            cursor.execute(
                "INSERT INTO users (name, email, mobile, password_hash, role) VALUES (?, ?, ?, ?, ?)",
                ("Telangana Student", "student@example.com", "9123456789", student_pass, "user")
            )

        # Seed Colleges
        cursor.execute("SELECT COUNT(*) as count FROM colleges")
        if cursor.fetchone()['count'] == 0:
            cursor.executemany('''
                INSERT INTO colleges (name, code, location, university, naac_grade, nba_status, courses, website)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', TELANGANA_COLLEGES)
            print(f"Seeded {len(TELANGANA_COLLEGES)} Telangana Engineering Colleges.")

        # Seed Sample Reviews if reviews table is empty
        cursor.execute("SELECT COUNT(*) as count FROM reviews")
        if cursor.fetchone()['count'] == 0:
            sample_reviews = [
                (2, 8, 5, "Outstanding Academics and Placements", 
                 "The faculty members at CBIT are exceptionally supportive, qualified, and always encourage research projects. Placements have been outstanding with top IT tier companies.",
                 "The faculty members at CBIT are exceptionally supportive, qualified, and always encourage research projects. Placements have been outstanding with top IT tier companies.",
                 5, 5, 5, 4, 4, 4, 5, 5, 4, "Positive", 94.5, 2.1, 3.4, 94.5),
                
                (2, 12, 5, "Best Campus Life and Tech Exposure",
                 "Infrastructure is state of the art with well equipped computer labs, high speed Wi-Fi, and a vast digital library. VNR VJIET provides top notch placement training.",
                 "Infrastructure is state of the art with well equipped computer labs, high speed Wi-Fi, and a vast digital library. VNR VJIET provides top notch placement training.",
                 5, 5, 5, 5, 4, 5, 5, 5, 5, "Positive", 96.8, 1.2, 2.0, 96.8),
                
                (2, 10, 4, "Great Faculty and Strong Placement Cell",
                 "Vasavi College of Engineering has experienced professors. Placements in CSE and ECE branches are very good.",
                 "Vasavi College of Engineering has experienced professors. Placements in CSE and ECE branches are very good.",
                 5, 4, 4, 4, 3, 4, 4, 4, 4, "Positive", 88.2, 4.5, 7.3, 88.2),

                (2, 1, 3, "Decent College with Scope for Improvement",
                 "Infrastructure is decent but the laboratories require modernization and upgraded equipment. Faculty members are friendly.",
                 "Infrastructure is decent but the laboratories require modernization and upgraded equipment. Faculty members are friendly.",
                 4, 3, 3, 3, 3, 3, 3, 4, 4, "Neutral", 25.0, 20.0, 55.0, 55.0),

                (2, 2, 4, "VBIT - Good Environment and Active Clubs",
                 "The college encourages active participation in hackathons, project expos, and national level technical contests. Faculty is helpful.",
                 "The college encourages active participation in hackathons, project expos, and national level technical contests. Faculty is helpful.",
                 4, 4, 4, 5, 4, 4, 4, 4, 4, "Positive", 91.0, 3.0, 6.0, 91.0),

                (2, 4, 2, "Poor Wi-Fi and Outdated Lab Systems",
                 "Infrastructure is poorly maintained, computer systems in labs are outdated, and Wi-Fi rarely works. Placements are average.",
                 "Infrastructure is poorly maintained, computer systems in labs are outdated, and Wi-Fi rarely works. Placements are average.",
                 2, 2, 1, 2, 2, 2, 1, 3, 3, "Negative", 5.0, 89.0, 6.0, 89.0)
            ]

            cursor.executemany('''
                INSERT INTO reviews (
                    user_id, college_id, rating, title, raw_review, corrected_review,
                    faculty_rating, placement_rating, infra_rating, campus_rating, hostel_rating,
                    sports_rating, labs_rating, library_rating, transport_rating,
                    sentiment, pos_score, neg_score, neu_score, confidence, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'approved')
            ''', sample_reviews)
            print("Seeded sample reviews.")

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"init_db notice: {e}")


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
