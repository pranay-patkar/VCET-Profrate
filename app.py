from flask import Flask, request, render_template_string, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'vcet_production_secret_key'
DB_FILE = 'professors.db'

# ==========================================
# DATABASE SETUP AND SEEDING
# ==========================================
def init_db():
    """Initializes the database and creates tables if they don't exist.
       Seeds the database with mock data if it is empty."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Table for Professors
    c.execute('''
        CREATE TABLE IF NOT EXISTS professors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            bio TEXT
        )
    ''')
    # Table for Reviews (Updated with 'faculty_reply' column)
    c.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            professor_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            qualities TEXT,
            faculty_reply TEXT,
            FOREIGN KEY (professor_id) REFERENCES professors (id)
        )
    ''')
    
    # Check if we need to seed the database with mock data
    c.execute('SELECT COUNT(*) FROM professors')
    if c.fetchone()[0] == 0:
        print("Seeding database with mock professors, bios, and reviews...")
        
        mock_professors = [
            ('Prachee Shah', 'Python / FE', 'A passionate software engineer turned educator, Prachee specializes in Python programming and modern frontend frameworks, bringing industry-standard coding practices into the classroom.'),
            ('Anahita Pereira', 'Engg Math / FE', 'With a master\'s degree in Applied Mathematics, Anahita focuses on making complex calculus and linear algebra accessible to first-year engineering students.'),
            ('Beauty Ansari', 'Chemistry / FE', 'An expert in organic chemistry, Beauty combines theoretical knowledge with rigorous laboratory practices to give students a strong foundation in chemical engineering principles.'),
            ('Kavita Churi', 'Physics / FE', 'Kavita brings the fascinating world of quantum mechanics and classical physics to life through practical demonstrations and real-world engineering applications.'),
            ('Dipak Chaudari', 'Engg Graphics / FE', 'A veteran in mechanical drafting, Dipak helps students develop essential spatial visualization skills using both traditional drafting techniques and modern CAD software.'),
            ('Raunak Joshi', 'Program Core Course / FE', 'Dedicated to building strong foundational programming skills, Raunak emphasizes logical thinking and algorithmic problem-solving for incoming computer science students.'),
            ('Aashi Cynth', 'IKS', 'A researcher in ancient Indian sciences, Aashi bridges the gap between traditional wisdom and modern engineering practices through her engaging Indian Knowledge Systems lectures.'),
            ('Mayur Gohil', 'Maths', 'Specializing in discrete mathematics and probability, Mayur provides a rigorous mathematical framework essential for advanced computational engineering concepts.'),
            ('Ganesh Maurya', 'Maths', 'Known for his highly methodical teaching style, Ganesh helps students master differential equations and numerical methods required for complex engineering analysis.'),
            ("Tanya D'Souza", 'IKS', 'Tanya explores the rich history of Indian metallurgy, architecture, and mathematics, inspiring students with the technological achievements of ancient India.'),
            ('Gloria Collaco', 'IKS', 'Focusing on the philosophical and scientific heritage of India, Gloria encourages students to draw inspiration from historical innovations for modern problem-solving.'),
            ('Sampada Pimpde', 'Basic Electrical Engineering', 'An experienced electrical engineer, Sampada breaks down complex circuit theories and electromagnetism into easily digestible concepts for first-year students.'),
            ('Vaishnavi Gurav', 'Physics', 'Passionate about applied physics, Vaishnavi bridges the gap between theoretical physics concepts and their practical applications in modern semiconductor technology.'),
            ('R. Naik', 'Chemistry', 'With a deep focus on physical chemistry and materials science, R. Naik prepares students for advanced studies in engineering materials and manufacturing processes.')
        ]
        c.executemany('INSERT INTO professors (name, department, bio) VALUES (?, ?, ?)', mock_professors)
        
        # Adding some mock reviews with and without faculty replies
        mock_reviews = [
            (1, 5, 'Informative, Helpful, Clear Explanations', 'Thank you! Im so glad the frontend concepts are making sense to you.'),
            (1, 5, 'Accessible, Engaging', None),
            (1, 4, 'Tough Grader, Helpful', 'The tough assignments pay off in the end. Keep up the good work!'),
            (1, 5, 'Clear Explanations', None),
            (2, 4, 'Informative, Tough Grader', None),
            (2, 5, 'Clear Explanations', None),
            (2, 3, 'Tough Grader', 'Mathematics requires rigorous testing, but I always ensure the grading is fair.'),
            (2, 5, 'Helpful, Clear Explanations', None),
            (3, 4, 'Informative', None),
            (3, 3, 'Accessible', None),
            (3, 5, 'Accessible, Helpful', None),
            (3, 4, 'Informative', None),
            (4, 5, 'Clear Explanations, Engaging', None),
            (4, 4, 'Helpful', None),
            (4, 5, 'Engaging, Inspiring', None),
            (5, 5, 'Accessible, Helpful', None),
            (5, 4, 'Strict Attendance, Tough Grader', None),
            (5, 5, 'Helpful', None),
            (5, 3, 'Tough Grader', None),
            (6, 5, 'Informative', None),
            (6, 4, 'Tough Grader, Fair', None),
            (6, 5, 'Engaging', None),
            (6, 5, 'Inspiring', None),
            (7, 5, 'Informative, Engaging', None),
            (7, 4, 'Engaging', None),
            (7, 5, 'Informative', None),
            (7, 5, 'Inspiring, Clear Explanations', None),
            (8, 5, 'Helpful, Clear Explanations', None),
            (9, 4, 'Informative', None),
            (10, 5, 'Informative, Inspiring', None),
            (11, 4, 'Engaging, Accessible', None),
            (12, 5, 'Clear Explanations, Helpful', None),
            (13, 5, 'Accessible, Clear Explanations', None),
            (14, 4, 'Informative', None)
        ]
        c.executemany('INSERT INTO reviews (professor_id, rating, qualities, faculty_reply) VALUES (?, ?, ?, ?)', mock_reviews)
        
    conn.commit()
    conn.close()

def get_db_connection():
    """Helper function to get a database connection."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# ==========================================
# HTML TEMPLATES (Embedded with Tailwind CSS)
# ==========================================

# Base HTML layout
BASE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VCET Profrate</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800;900&display=swap" rel="stylesheet">
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: {
                extend: {
                    fontFamily: { sans: ['Inter', 'sans-serif'] },
                    colors: {
                        retroBeige: '#e6e5df',
                        retroDark: '#2a2a2a',
                        accentRed: '#f03a30',
                        darkBg: '#1a1a1a',
                        darkText: '#e0e0e0'
                    }
                }
            }
        }
        if (localStorage.getItem('color-theme') === 'dark' || (!('color-theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
            document.documentElement.classList.add('dark');
        } else {
            document.documentElement.classList.remove('dark');
        }
    </script>
</head>
<body class="bg-retroBeige dark:bg-darkBg text-retroDark dark:text-darkText min-h-screen font-sans transition-colors duration-200 selection:bg-accentRed selection:text-white">
    <nav class="max-w-6xl mx-auto px-6 pt-8 pb-4 flex justify-between items-start text-xs md:text-sm font-semibold tracking-tight">
        <div class="w-1/3">Brought to you by VCET</div>
        <div class="w-1/3 text-center opacity-60">{% if session.get('role') %} @{{ session.get('role') | upper }} {% else %} @profrate {% endif %}</div>
        <div class="w-1/3 text-right flex justify-end gap-6">
            <button id="theme-toggle" class="hover:text-accentRed transition uppercase">Theme</button>
            {% if session.get('user') %}
                <a href="/logout" class="hover:text-accentRed transition uppercase">Logout</a>
            {% endif %}
        </div>
    </nav>
    
    <main class="max-w-6xl mx-auto px-6 py-8">
        {% block content %}{% endblock %}
    </main>

    <script>
        document.getElementById('theme-toggle').addEventListener('click', function() {
            document.documentElement.classList.toggle('dark');
            localStorage.setItem('color-theme', document.documentElement.classList.contains('dark') ? 'dark' : 'light');
        });
    </script>
</body>
</html>
"""

# Login Page Template
LOGIN_TEMPLATE = BASE_HTML.replace('{% block content %}{% endblock %}', """
    <div class="mt-20 flex flex-col items-center">
        <div class="w-full max-w-md">
            <h1 class="text-5xl md:text-6xl font-black uppercase tracking-tighter leading-none mb-2 text-right">SYSTEM<br/>ACCESS</h1>
            <p class="text-sm font-semibold tracking-widest uppercase mt-4 mb-12 text-right border-b-2 border-retroDark dark:border-darkText pb-4 opacity-80">AUTHENTICATION REQUIRED</p>

            {% if error %}
                <div class="bg-accentRed text-white p-4 font-bold text-sm mb-6 uppercase tracking-wider">
                    ERROR: {{ error }}
                </div>
            {% endif %}

            <form method="POST" action="/login" class="space-y-6">
                <div>
                    <label class="block text-xs font-bold uppercase tracking-widest mb-2">College Email</label>
                    <input type="email" name="email" required placeholder="name@vcet.edu.in" 
                           class="w-full px-4 py-3 bg-transparent border-2 border-retroDark dark:border-darkText focus:outline-none focus:border-accentRed dark:focus:border-accentRed font-bold transition-colors">
                </div>
                <button type="submit" class="w-full bg-retroDark dark:bg-darkText text-retroBeige dark:text-darkBg font-black text-xl uppercase tracking-widest px-4 py-4 hover:bg-accentRed dark:hover:bg-accentRed hover:text-white dark:hover:text-white transition-colors">
                    Initialize
                </button>
            </form>

            <div class="mt-12 text-xs font-semibold tracking-wide space-y-3 opacity-75 border border-retroDark/20 dark:border-darkText/20 p-6">
                <p class="uppercase font-bold mb-4">Demo Credentials:</p>
                <p>Student Account: <br/><span class="text-accentRed font-black text-sm">student@vcet.edu.in</span></p>
                <p class="mt-2">Faculty Account (Interaction Mode): <br/><span class="text-accentRed font-black text-sm">faculty@vcet.edu.in</span></p>
            </div>
        </div>
    </div>
""")

# Home Page Template
HOME_TEMPLATE = BASE_HTML.replace('{% block content %}{% endblock %}', """
    <div class="mb-16">
        <h1 class="text-[5rem] md:text-[8rem] lg:text-[9rem] font-black uppercase tracking-tighter leading-[0.85] text-right mt-12 mb-8">
            VCET<br/>PROFRATE
        </h1>
        <div class="text-center font-bold tracking-widest uppercase text-sm md:text-base mt-12 mb-20 opacity-80">
            ACADEMICS REMEMBERED
        </div>
    </div>

    <div class="flex flex-col lg:flex-row gap-12 items-start mb-16">
        <div class="flex-grow w-full">
            <div class="flex flex-col md:flex-row justify-between items-start md:items-end mb-8 border-b-2 border-retroDark dark:border-darkText pb-4 gap-4">
                <h2 class="text-2xl font-black uppercase tracking-tight">Directory</h2>
                <form method="GET" action="/" class="flex flex-wrap w-full md:w-auto gap-4 items-end">
                    <select name="department" class="px-3 py-1 bg-transparent border-b-2 border-retroDark dark:border-darkText focus:outline-none focus:border-accentRed font-bold uppercase text-sm transition-colors cursor-pointer" onchange="this.form.submit()">
                        <option value="" class="text-black">ALL SUBJECTS</option>
                        {% for dept in departments %}
                            <option value="{{ dept }}" class="text-black" {% if dept == selected_department %}selected{% endif %}>{{ dept }}</option>
                        {% endfor %}
                    </select>
                    <div class="flex w-full md:w-auto">
                        <input type="text" name="search" value="{{ search }}" placeholder="SEARCH..." 
                               class="px-3 py-1 bg-transparent border-b-2 border-retroDark dark:border-darkText focus:outline-none focus:border-accentRed font-bold uppercase placeholder-retroDark/40 dark:placeholder-darkText/40 w-full md:w-48 text-sm transition-colors">
                        <button type="submit" class="font-bold uppercase tracking-widest ml-4 hover:text-accentRed transition">GO</button>
                    </div>
                </form>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-12">
                {% if professors %}
                    {% for prof in professors %}
                        <a href="/professor/{{ prof.id }}" class="group relative block">
                            <div class="flex justify-between items-start mb-2">
                                <h3 class="text-2xl lg:text-3xl font-black uppercase tracking-tight leading-none group-hover:text-accentRed transition pr-4">{{ prof.name }}</h3>
                                <span class="text-lg font-black bg-retroDark text-retroBeige dark:bg-darkText dark:text-darkBg px-2 py-0.5 leading-none">{{ prof.avg_rating }}</span>
                            </div>
                            <p class="text-sm font-semibold tracking-widest uppercase opacity-70">{{ prof.department }}</p>
                            <div class="mt-4 pt-2 border-t border-retroDark/20 dark:border-darkText/20 flex justify-between text-xs font-bold tracking-widest uppercase">
                                <span>{{ prof.review_count }} REVIEWS</span>
                                <span class="opacity-0 group-hover:opacity-100 transition-opacity text-accentRed">DETAILS →</span>
                            </div>
                        </a>
                    {% endfor %}
                {% else %}
                    <div class="col-span-full py-12 text-center opacity-50">
                        <span class="font-bold uppercase tracking-widest">NO DATA FOUND.</span>
                    </div>
                {% endif %}
            </div>
        </div>

        {% if session.get('role') == 'student' %}
            <div class="w-full lg:w-80 flex-shrink-0 bg-retroDark dark:bg-darkText text-retroBeige dark:text-darkBg p-8">
                <h2 class="text-xl font-black uppercase tracking-tighter mb-6">New Entry</h2>
                <form method="POST" action="/">
                    <div class="mb-4">
                        <label class="block text-xs font-bold uppercase tracking-widest mb-2 opacity-80">Name</label>
                        <input type="text" name="name" required class="w-full px-3 py-2 bg-transparent border border-retroBeige/30 dark:border-darkBg/30 focus:outline-none focus:border-accentRed font-bold">
                    </div>
                    <div class="mb-4">
                        <label class="block text-xs font-bold uppercase tracking-widest mb-2 opacity-80">Department</label>
                        <input type="text" name="department" required class="w-full px-3 py-2 bg-transparent border border-retroBeige/30 dark:border-darkBg/30 focus:outline-none focus:border-accentRed font-bold uppercase">
                    </div>
                    <div class="mb-8">
                        <label class="block text-xs font-bold uppercase tracking-widest mb-2 opacity-80">Short Bio</label>
                        <textarea name="bio" rows="3" placeholder="Briefly describe what they teach..." class="w-full px-3 py-2 bg-transparent border border-retroBeige/30 dark:border-darkBg/30 focus:outline-none focus:border-accentRed font-medium text-sm"></textarea>
                    </div>
                    <button type="submit" class="w-full bg-accentRed text-white font-black uppercase tracking-widest py-3 hover:bg-white hover:text-accentRed transition-colors">
                        Submit
                    </button>
                </form>
            </div>
        {% elif session.get('role') == 'faculty' %}
            <!-- Faculty Alternate Interface Block -->
            <div class="w-full lg:w-80 flex-shrink-0 bg-accentRed text-white p-8 shadow-xl">
                <h2 class="text-2xl font-black uppercase tracking-tighter mb-4">Faculty Portal</h2>
                <p class="text-sm font-semibold opacity-90 leading-relaxed mb-8">Welcome to the faculty administration panel. You can browse through the directory and respond to student feedback directly on your profile pages.</p>
                <div class="pt-6 border-t-2 border-white/30 flex justify-between items-center text-xs font-bold tracking-widest uppercase">
                    <span>System Status:</span>
                    <span class="bg-white text-accentRed px-2 py-1">ACTIVE</span>
                </div>
            </div>
        {% endif %}
    </div>
""")

# Professor Details Template
PROF_TEMPLATE = BASE_HTML.replace('{% block content %}{% endblock %}', """
    <div class="mb-12">
        <a href="/" class="text-sm font-bold uppercase tracking-widest hover:text-accentRed transition flex items-center gap-2 w-fit">
            <span>←</span> RETURN
        </a>
    </div>

    {% if professor %}
        <div class="flex flex-col lg:flex-row gap-12 items-start mb-16">
            <div class="flex-grow">
                <h1 class="text-5xl md:text-[5rem] lg:text-[6rem] font-black tracking-tighter uppercase leading-[0.85] break-words">{{ professor.name }}</h1>
                <p class="text-xl font-bold uppercase tracking-widest mt-6 text-accentRed">{{ professor.department }}</p>
                {% if professor.bio %}
                    <div class="mt-8 border-l-2 border-retroDark dark:border-darkText pl-4 max-w-2xl">
                        <p class="text-sm md:text-base font-semibold opacity-80 leading-relaxed">{{ professor.bio }}</p>
                    </div>
                {% endif %}
            </div>
            <div class="flex-shrink-0 text-right lg:text-left mt-8 lg:mt-0">
                <div class="text-[5rem] md:text-[8rem] font-black leading-none tracking-tighter">
                    {{ avg_rating if avg_rating else '-' }}
                </div>
                <div class="text-sm font-bold uppercase tracking-widest mt-2 opacity-70">OVERALL RATING</div>
            </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-12">
            <!-- Sidebar -->
            <div class="lg:col-span-1 space-y-12">
                <div>
                    <h2 class="text-sm font-bold uppercase tracking-widest mb-4 border-b-2 border-retroDark dark:border-darkText pb-2">DISTRIBUTION</h2>
                    <div class="w-full h-48">
                        <canvas id="ratingChart"></canvas>
                    </div>
                </div>

                {% if session.get('role') == 'student' %}
                    <div class="bg-accentRed text-white p-8">
                        <h2 class="text-2xl font-black uppercase tracking-tighter mb-6">SUBMIT RATING</h2>
                        <form method="POST" action="/professor/{{ professor.id }}">
                            <div class="mb-6">
                                <label class="block text-xs font-bold uppercase tracking-widest mb-2 opacity-90">SCORE</label>
                                <select name="rating" required class="w-full px-3 py-2 bg-transparent border-2 border-white focus:outline-none focus:bg-white focus:text-accentRed font-bold appearance-none">
                                    <option value="5" class="text-black">5 - EXCELLENT</option>
                                    <option value="4" class="text-black">4 - GOOD</option>
                                    <option value="3" class="text-black">3 - AVERAGE</option>
                                    <option value="2" class="text-black">2 - POOR</option>
                                    <option value="1" class="text-black">1 - AWFUL</option>
                                </select>
                            </div>
                            <div class="mb-8">
                                <label class="block text-xs font-bold uppercase tracking-widest mb-4 opacity-90">QUALITIES (Select applicable)</label>
                                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs font-bold uppercase">
                                    <label class="flex items-center gap-2 cursor-pointer"><input type="checkbox" name="qualities" value="Informative" class="accent-white w-4 h-4"> Informative</label>
                                    <label class="flex items-center gap-2 cursor-pointer"><input type="checkbox" name="qualities" value="Helpful" class="accent-white w-4 h-4"> Helpful</label>
                                    <label class="flex items-center gap-2 cursor-pointer"><input type="checkbox" name="qualities" value="Engaging" class="accent-white w-4 h-4"> Engaging</label>
                                    <label class="flex items-center gap-2 cursor-pointer"><input type="checkbox" name="qualities" value="Tough Grader" class="accent-white w-4 h-4"> Tough Grader</label>
                                    <label class="flex items-center gap-2 cursor-pointer"><input type="checkbox" name="qualities" value="Clear Explanations" class="accent-white w-4 h-4"> Clear Explanations</label>
                                    <label class="flex items-center gap-2 cursor-pointer"><input type="checkbox" name="qualities" value="Accessible" class="accent-white w-4 h-4"> Accessible</label>
                                </div>
                            </div>
                            <button type="submit" class="w-full bg-white text-accentRed font-black text-lg uppercase tracking-widest px-4 py-3 hover:bg-black hover:text-white hover:border-black transition border-2 border-white">
                                POST
                            </button>
                        </form>
                    </div>
                {% elif session.get('role') == 'faculty' %}
                    <!-- Faculty sidebar panel -->
                    <div class="p-6 border-2 border-accentRed bg-accentRed/5">
                        <p class="font-black uppercase text-accentRed mb-2 text-xl tracking-tight">FACULTY MODE</p>
                        <p class="text-sm font-semibold opacity-80 leading-relaxed">You are viewing this directory as faculty. You can reply directly to student reviews in the feedback section on the right to foster academic discussion.</p>
                    </div>
                {% endif %}
            </div>

            <!-- Reviews List -->
            <div class="lg:col-span-2">
                <div class="flex flex-col md:flex-row justify-between items-start md:items-end mb-8 border-b-2 border-retroDark dark:border-darkText pb-2 gap-4">
                    <h2 class="text-sm font-bold uppercase tracking-widest">STUDENT FEEDBACK</h2>
                    <form method="GET" action="/professor/{{ professor.id }}" class="flex gap-4 text-xs font-bold uppercase tracking-widest">
                        <select name="filter" class="bg-transparent border-b border-retroDark dark:border-darkText focus:outline-none focus:border-accentRed py-1 cursor-pointer" onchange="this.form.submit()">
                            <option value="" class="text-black">All Ratings</option>
                            <option value="5" class="text-black" {% if filter_star == '5' %}selected{% endif %}>5 Stars</option>
                            <option value="4" class="text-black" {% if filter_star == '4' %}selected{% endif %}>4 Stars</option>
                            <option value="3" class="text-black" {% if filter_star == '3' %}selected{% endif %}>3 Stars</option>
                            <option value="2" class="text-black" {% if filter_star == '2' %}selected{% endif %}>2 Stars</option>
                            <option value="1" class="text-black" {% if filter_star == '1' %}selected{% endif %}>1 Star</option>
                        </select>
                        <select name="sort" class="bg-transparent border-b border-retroDark dark:border-darkText focus:outline-none focus:border-accentRed py-1 cursor-pointer" onchange="this.form.submit()">
                            <option value="newest" class="text-black" {% if sort_by == 'newest' %}selected{% endif %}>Newest</option>
                            <option value="highest" class="text-black" {% if sort_by == 'highest' %}selected{% endif %}>Highest Rated</option>
                            <option value="lowest" class="text-black" {% if sort_by == 'lowest' %}selected{% endif %}>Lowest Rated</option>
                        </select>
                    </form>
                </div>
                
                {% if reviews %}
                    <div class="space-y-10">
                        {% for review in reviews %}
                            <div class="group border-b border-retroDark/10 dark:border-darkText/10 pb-8 last:border-0 last:pb-0">
                                <div class="flex gap-6 items-start">
                                    <!-- Rating Number -->
                                    <div class="flex-shrink-0 text-3xl font-black w-8 text-center text-accentRed">
                                        {{ review.rating }}
                                    </div>
                                    
                                    <div class="w-full">
                                        <!-- Student Review Qualities (Replaced standard comment text) -->
                                        <div class="flex flex-wrap gap-2 mt-1">
                                            {% if review.qualities %}
                                                {% for quality in review.qualities.split(',') %}
                                                    <span class="px-2 py-1 bg-retroDark/10 dark:bg-darkText/10 text-[10px] font-black uppercase tracking-widest">{{ quality.strip() }}</span>
                                                {% endfor %}
                                            {% else %}
                                                <span class="text-sm font-medium opacity-50 italic">No specific qualities selected.</span>
                                            {% endif %}
                                        </div>
                                        
                                        <!-- Display Faculty Reply if it exists -->
                                        {% if review.faculty_reply %}
                                            <div class="mt-5 p-5 border-l-4 border-accentRed bg-retroDark/5 dark:bg-white/5 relative">
                                                <p class="text-[10px] font-black uppercase tracking-[0.2em] text-accentRed mb-2 opacity-80">FACULTY RESPONSE</p>
                                                <p class="text-sm font-semibold opacity-90 leading-relaxed">{{ review.faculty_reply }}</p>
                                            </div>
                                            
                                        <!-- Form for Faculty to reply if no reply exists yet -->
                                        {% elif session.get('role') == 'faculty' %}
                                            <div class="mt-5 border-t border-retroDark/10 dark:border-darkText/10 pt-4">
                                                <form method="POST" action="/reply/{{ review.id }}" class="flex flex-col gap-3">
                                                    <label class="text-[10px] font-black uppercase tracking-[0.2em] text-accentRed">Write a Response</label>
                                                    <textarea name="reply_text" required rows="2" class="w-full px-4 py-3 bg-transparent border-2 border-retroDark/20 dark:border-darkText/20 focus:outline-none focus:border-accentRed dark:focus:border-accentRed font-semibold text-sm placeholder-retroDark/40 dark:placeholder-darkText/40 transition-colors" placeholder="Address the feedback..."></textarea>
                                                    <button type="submit" class="self-start px-6 py-2 bg-retroDark dark:bg-darkText text-retroBeige dark:text-darkBg text-xs font-black uppercase tracking-widest hover:bg-accentRed dark:hover:bg-accentRed hover:text-white dark:hover:text-white transition-colors">
                                                        Submit Reply
                                                    </button>
                                                </form>
                                            </div>
                                        {% endif %}
                                    </div>
                                </div>
                            </div>
                        {% endfor %}
                    </div>
                {% else %}
                    <div class="py-8 opacity-50 font-bold uppercase tracking-widest">
                        NO FEEDBACK RECORDED YET.
                    </div>
                {% endif %}
            </div>
        </div>
        
        <!-- Chart JS Script -->
        <script>
            document.addEventListener("DOMContentLoaded", function() {
                const ctx = document.getElementById('ratingChart');
                if (ctx) {
                    const isDark = document.documentElement.classList.contains('dark');
                    Chart.defaults.font.family = "'Inter', sans-serif";
                    Chart.defaults.font.weight = 'bold';
                    Chart.defaults.color = isDark ? '#e0e0e0' : '#2a2a2a';
                    
                    const chart = new Chart(ctx, {
                        type: 'bar',
                        data: {
                            labels: ['5', '4', '3', '2', '1'],
                            datasets: [{
                                data: {{ chart_data | safe }},
                                backgroundColor: '#f03a30',
                                borderRadius: 0
                            }]
                        },
                        options: {
                            indexAxis: 'y',
                            responsive: true,
                            maintainAspectRatio: false,
                            scales: {
                                x: { 
                                    beginAtZero: true, 
                                    ticks: { stepSize: 1, precision: 0 },
                                    grid: { display: false },
                                    border: { width: 2, color: isDark ? '#e0e0e0' : '#2a2a2a' }
                                },
                                y: {
                                    grid: { display: false },
                                    border: { width: 2, color: isDark ? '#e0e0e0' : '#2a2a2a' }
                                }
                            },
                            plugins: {
                                legend: { display: false },
                                tooltip: {
                                    backgroundColor: isDark ? '#e0e0e0' : '#2a2a2a',
                                    titleColor: isDark ? '#1a1a1a' : '#e6e5df',
                                    bodyColor: isDark ? '#1a1a1a' : '#e6e5df',
                                    titleFont: { family: 'Inter', weight: 'black' },
                                    bodyFont: { family: 'Inter', weight: 'bold' },
                                    cornerRadius: 0,
                                    padding: 12
                                }
                            }
                        }
                    });

                    document.getElementById('theme-toggle').addEventListener('click', () => {
                        setTimeout(() => {
                            const currentDark = document.documentElement.classList.contains('dark');
                            const color = currentDark ? '#e0e0e0' : '#2a2a2a';
                            
                            Chart.defaults.color = color;
                            chart.options.scales.x.border.color = color;
                            chart.options.scales.y.border.color = color;
                            chart.options.plugins.tooltip.backgroundColor = color;
                            chart.options.plugins.tooltip.titleColor = currentDark ? '#1a1a1a' : '#e6e5df';
                            chart.options.plugins.tooltip.bodyColor = currentDark ? '#1a1a1a' : '#e6e5df';
                            chart.update();
                        }, 50);
                    });
                }
            });
        </script>
    {% else %}
        <div class="py-12 text-center font-black uppercase text-3xl tracking-tighter text-accentRed">
            Data Not Found.
        </div>
    {% endif %}
""")

# ==========================================
# ROUTES AND APPLICATION LOGIC
# ==========================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        
        if email == 'student@vcet.edu.in':
            session['user'] = email
            session['role'] = 'student'
            return redirect(url_for('index'))
        elif email == 'faculty@vcet.edu.in':
            session['user'] = email
            session['role'] = 'faculty'
            return redirect(url_for('index'))
        else:
            error = "Invalid Email. Please use a valid demo credential."
            
    return render_template_string(LOGIN_TEMPLATE, error=error, session=session)

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('role', None)
    return redirect(url_for('login'))

@app.route('/', methods=['GET', 'POST'])
def index():
    if 'user' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    
    if request.method == 'POST' and session.get('role') == 'student':
        name = request.form.get('name')
        department = request.form.get('department')
        bio = request.form.get('bio', '')  # Get the bio, default to empty string
        if name and department:
            conn.execute('INSERT INTO professors (name, department, bio) VALUES (?, ?, ?)', (name, department, bio))
            conn.commit()
        return redirect(url_for('index'))
    
    search_query = request.args.get('search', '')
    dept_filter = request.args.get('department', '')
    
    # Fetch distinct departments for the dropdown
    departments_db = conn.execute('SELECT DISTINCT department FROM professors ORDER BY department').fetchall()
    departments = [d['department'] for d in departments_db]
    
    query = 'SELECT * FROM professors WHERE 1=1'
    params = []
    
    if search_query:
        query += ' AND name LIKE ?'
        params.append('%' + search_query + '%')
        
    if dept_filter:
        query += ' AND department = ?'
        params.append(dept_filter)
        
    professors_db = conn.execute(query, params).fetchall()
    
    professors_list = []
    for prof in professors_db:
        stats = conn.execute('SELECT AVG(rating), COUNT(id) FROM reviews WHERE professor_id = ?', (prof['id'],)).fetchone()
        avg = stats[0]
        count = stats[1]
        
        prof_dict = dict(prof)
        prof_dict['avg_rating'] = round(avg, 1) if avg else 'N/A'
        prof_dict['review_count'] = count
        professors_list.append(prof_dict)
        
    conn.close()
    return render_template_string(HOME_TEMPLATE, professors=professors_list, search=search_query, departments=departments, selected_department=dept_filter, session=session)

@app.route('/professor/<int:prof_id>', methods=['GET', 'POST'])
def professor(prof_id):
    if 'user' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    
    if request.method == 'POST' and session.get('role') == 'student':
        rating = request.form.get('rating')
        # Grab all selected qualities from the form checkboxes and join them into a string
        qualities = ', '.join(request.form.getlist('qualities'))
        if rating:
            conn.execute('INSERT INTO reviews (professor_id, rating, qualities) VALUES (?, ?, ?)', (prof_id, rating, qualities))
            conn.commit()
        return redirect(url_for('professor', prof_id=prof_id))
    
    prof = conn.execute('SELECT * FROM professors WHERE id = ?', (prof_id,)).fetchone()
    
    # Filtering and Sorting Logic
    sort_by = request.args.get('sort', 'newest')
    filter_star = request.args.get('filter', '')
    
    query = 'SELECT * FROM reviews WHERE professor_id = ?'
    params = [prof_id]
    
    if filter_star and filter_star.isdigit():
        query += ' AND rating = ?'
        params.append(int(filter_star))
        
    if sort_by == 'highest':
        query += ' ORDER BY rating DESC, id DESC'
    elif sort_by == 'lowest':
        query += ' ORDER BY rating ASC, id DESC'
    else: # newest default
        query += ' ORDER BY id DESC'
        
    reviews = conn.execute(query, params).fetchall()
    
    avg = conn.execute('SELECT AVG(rating) FROM reviews WHERE professor_id = ?', (prof_id,)).fetchone()[0]
    avg_rating = round(avg, 1) if avg else None
    
    # Recalculate chart specifically with ALL reviews, ignoring the filter
    all_reviews = conn.execute('SELECT * FROM reviews WHERE professor_id = ?', (prof_id,)).fetchall()
    rating_counts = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
    for r in all_reviews:
        if r['rating'] in rating_counts:
            rating_counts[r['rating']] += 1
            
    chart_data = [rating_counts[5], rating_counts[4], rating_counts[3], rating_counts[2], rating_counts[1]]
    
    conn.close()
    return render_template_string(PROF_TEMPLATE, professor=prof, reviews=reviews, avg_rating=avg_rating, chart_data=chart_data, sort_by=sort_by, filter_star=filter_star, session=session)

# New Route to handle Faculty replies
@app.route('/reply/<int:review_id>', methods=['POST'])
def reply_review(review_id):
    # Ensure only faculty can reply
    if session.get('role') != 'faculty':
        return redirect(url_for('index'))
        
    reply_text = request.form.get('reply_text', '').strip()
    if not reply_text:
        return redirect(request.referrer or url_for('index'))
        
    conn = get_db_connection()
    
    # Retrieve the review to find out which professor page to redirect back to
    review = conn.execute('SELECT professor_id FROM reviews WHERE id = ?', (review_id,)).fetchone()
    
    if review:
        # Update the database with the faculty's reply
        conn.execute('UPDATE reviews SET faculty_reply = ? WHERE id = ?', (reply_text, review_id))
        conn.commit()
        prof_id = review['professor_id']
        conn.close()
        return redirect(url_for('professor', prof_id=prof_id))
        
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    print("\n" + "="*50)
    print("🎓 VCET Profrate is starting up!")
    print("Open your browser and go to: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True, port=5000)
