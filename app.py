from flask import Flask, request, render_template_string, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'vcet_production_secret_key' # Added for session management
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
            department TEXT NOT NULL
        )
    ''')
    # Table for Reviews
    c.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            professor_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            comment TEXT,
            FOREIGN KEY (professor_id) REFERENCES professors (id)
        )
    ''')
    
    # Check if we need to seed the database with mock data
    c.execute('SELECT COUNT(*) FROM professors')
    if c.fetchone()[0] == 0:
        print("Seeding database with mock professors and reviews...")
        
        mock_professors = [
            ('Prachee Shah', 'Python / FE'),
            ('Anahita Pereira', 'Engg Math / FE'),
            ('Beauty Ansari', 'Chemistry / FE'),
            ('Kavita Churi', 'Physics / FE'),
            ('Dipak Chaudari', 'Engg Graphics / FE'),
            ('Raunak Joshi', 'Program Core Course / FE'),
            ('Aashi Cynth', 'IKS'),
            ('Mayur Gohil', 'Maths'),
            ('Ganesh Maurya', 'Maths'),
            ("Tanya D'Souza", 'IKS'),
            ('Gloria Collaco', 'IKS'),
            ('Sampada Pimpde', 'Basic Electrical Engineering'),
            ('Vaishnavi Gurav', 'Physics'),
            ('R. Naik', 'Chemistry')
        ]
        c.executemany('INSERT INTO professors (name, department) VALUES (?, ?)', mock_professors)
        
        mock_reviews = [
            (1, 5, 'Incredible Python instructor! Makes frontend concepts very easy to understand.'),
            (1, 5, 'Best professor! You must take her classes.'),
            (1, 4, 'Very helpful with Python logic. Assignments are tough but fair.'),
            (1, 5, 'Clear explanation of loops and functions.'),
            (2, 4, 'Teaches engineering mathematics very thoroughly. Practice the tutorials!'),
            (2, 5, 'Her calculus explanations are top-notch.'),
            (2, 3, 'Exams are a bit tough, but she gives step marking.'),
            (2, 5, 'Makes complex matrices easy to understand.'),
            (3, 4, 'Good chemistry labs. Read the manual before class.'),
            (3, 3, 'Lectures are a bit fast, but she helps during office hours.'),
            (3, 5, 'Very sweet and approachable. Explains molecular structures well.'),
            (3, 4, 'Gives good notes for organic chemistry topics.'),
            (4, 5, 'Explains physics concepts beautifully with real-world examples.'),
            (4, 4, 'Solves numerical problems step-by-step in class.'),
            (4, 5, 'Best physics teacher! Makes quantum mechanics interesting.'),
            (5, 5, 'Engineering graphics finally makes sense! Very patient with drawing techniques.'),
            (5, 4, 'Strict on dimensions and neatness, but you learn a lot.'),
            (5, 5, 'Helped me master AutoCAD and manual drafting.'),
            (5, 3, 'Lots of assignments, but your visualization skills improve.'),
            (6, 5, 'Good foundation for core programming concepts.'),
            (6, 4, 'Tough grader, but very fair and knowledgeable.'),
            (6, 5, 'His teaching style keeps you from falling asleep in morning classes.'),
            (6, 5, 'PCC became my favorite subject because of him.'),
            (7, 5, 'Fascinating facts about Indian Knowledge Systems!'),
            (7, 4, 'Very engaging and culturally enriching lectures.'),
            (7, 5, 'Gives historical context missing in other courses.'),
            (7, 5, 'Assignments are interesting and research-based.'),
            (8, 5, 'Solves maths problems very easily.'),
            (9, 4, 'Ganesh sir\'s classes are very informative.'),
            (10, 5, 'Has very deep knowledge in IKS.'),
            (11, 4, 'Gloria madam\'s classes are very interactive.'),
            (12, 5, 'Explains BEE concepts very thoroughly.'),
            (13, 5, 'Makes physics very easy to understand practically.'),
            (14, 4, 'Good lab experience in Chemistry.')
        ]
        c.executemany('INSERT INTO reviews (professor_id, rating, comment) VALUES (?, ?, ?)', mock_reviews)
        
    conn.commit()
    conn.close()

def get_db_connection():
    """Helper function to get a database connection."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row # This allows accessing columns by name
    return conn

# ==========================================
# HTML TEMPLATES (Embedded with Tailwind CSS)
# ==========================================

# Base HTML layout reused across pages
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
    <!-- Retro Poster Top Bar -->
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
                <p class="mt-2">Faculty Account (View-Only): <br/><span class="text-accentRed font-black text-sm">faculty@vcet.edu.in</span></p>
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
        <!-- Abstract shape & desc left -->
        <div class="hidden lg:block w-32 flex-shrink-0">
            <svg viewBox="0 0 100 100" fill="currentColor" class="w-16 h-16 text-accentRed">
                <path d="M50 0 C50 25 25 50 0 50 C25 50 50 75 50 100 C50 75 75 50 100 50 C75 50 50 25 50 0 Z"></path>
            </svg>
            <p class="mt-12 text-sm leading-relaxed font-medium"><b>CONCEPT:</b> Blends optimism and memory — design that dreams forward while looking back.</p>
            <p class="mt-6 text-sm leading-relaxed font-medium"><b>PERFECT FOR:</b> Students sharing insights, navigating academics, planning futures.</p>
        </div>

        <div class="flex-grow w-full">
            <div class="flex flex-col md:flex-row justify-between items-end mb-8 border-b-2 border-retroDark dark:border-darkText pb-4 gap-4">
                <h2 class="text-2xl font-black uppercase tracking-tight">Directory</h2>
                <form method="GET" action="/" class="flex w-full md:w-auto">
                    <input type="text" name="search" value="{{ search }}" placeholder="SEARCH..." 
                           class="px-3 py-1 bg-transparent border-b-2 border-retroDark dark:border-darkText focus:outline-none focus:border-accentRed font-bold uppercase placeholder-retroDark/40 dark:placeholder-darkText/40 w-full md:w-48 text-sm transition-colors">
                    <button type="submit" class="font-bold uppercase tracking-widest ml-4 hover:text-accentRed transition">GO</button>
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
                    <div class="mb-8">
                        <label class="block text-xs font-bold uppercase tracking-widest mb-2 opacity-80">Department</label>
                        <input type="text" name="department" required class="w-full px-3 py-2 bg-transparent border border-retroBeige/30 dark:border-darkBg/30 focus:outline-none focus:border-accentRed font-bold uppercase">
                    </div>
                    <button type="submit" class="w-full bg-accentRed text-white font-black uppercase tracking-widest py-3 hover:bg-white hover:text-accentRed transition-colors">
                        Submit
                    </button>
                </form>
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
                <h1 class="text-6xl md:text-[6rem] lg:text-[7rem] font-black tracking-tighter uppercase leading-[0.85] break-words">{{ professor.name }}</h1>
                <p class="text-xl font-bold uppercase tracking-widest mt-6 text-accentRed">{{ professor.department }}</p>
            </div>
            <div class="flex-shrink-0 text-right lg:text-left">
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
                            <div class="mb-4">
                                <label class="block text-xs font-bold uppercase tracking-widest mb-2 opacity-90">SCORE</label>
                                <select name="rating" required class="w-full px-3 py-2 bg-transparent border-2 border-white focus:outline-none focus:bg-white focus:text-accentRed font-bold appearance-none">
                                    <option value="5" class="text-black">5 - EXCELLENT</option>
                                    <option value="4" class="text-black">4 - GOOD</option>
                                    <option value="3" class="text-black">3 - AVERAGE</option>
                                    <option value="2" class="text-black">2 - POOR</option>
                                    <option value="1" class="text-black">1 - AWFUL</option>
                                </select>
                            </div>
                            <div class="mb-6">
                                <label class="block text-xs font-bold uppercase tracking-widest mb-2 opacity-90">REVIEW</label>
                                <textarea name="comment" required rows="4" class="w-full px-3 py-2 bg-transparent border-2 border-white focus:outline-none focus:bg-white focus:text-accentRed font-bold placeholder-white/50" placeholder="Type here..."></textarea>
                            </div>
                            <button type="submit" class="w-full bg-white text-accentRed font-black text-lg uppercase tracking-widest px-4 py-3 hover:bg-black hover:text-white hover:border-black transition border-2 border-white">
                                POST
                            </button>
                        </form>
                    </div>
                {% else %}
                    <div class="p-6 border-2 border-retroDark/20 dark:border-darkText/20 bg-retroDark/5 dark:bg-white/5">
                        <p class="font-black uppercase text-accentRed mb-2">FACULTY MODE</p>
                        <p class="text-sm font-semibold opacity-80">Rating submissions and profile creations are disabled for faculty accounts to maintain integrity.</p>
                    </div>
                {% endif %}
            </div>

            <!-- Reviews List -->
            <div class="lg:col-span-2">
                <h2 class="text-sm font-bold uppercase tracking-widest mb-8 border-b-2 border-retroDark dark:border-darkText pb-2">STUDENT FEEDBACK</h2>
                {% if reviews %}
                    <div class="space-y-8">
                        {% for review in reviews %}
                            <div class="flex gap-6 items-start group">
                                <div class="flex-shrink-0 text-3xl font-black w-8 text-center text-accentRed">
                                    {{ review.rating }}
                                </div>
                                <div>
                                    <p class="text-lg md:text-xl font-medium leading-relaxed">{{ review.comment }}</p>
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
    # Enforce login: Check if user session exists
    if 'user' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    
    # Handle adding a new professor (Restricted to students only)
    if request.method == 'POST' and session.get('role') == 'student':
        name = request.form['name']
        department = request.form['department']
        if name and department:
            conn.execute('INSERT INTO professors (name, department) VALUES (?, ?)', (name, department))
            conn.commit()
        return redirect(url_for('index'))
    
    # Handle search and listing
    search_query = request.args.get('search', '')
    if search_query:
        # Search by name (case-insensitive)
        professors_db = conn.execute('SELECT * FROM professors WHERE name LIKE ?', ('%' + search_query + '%',)).fetchall()
    else:
        # List all
        professors_db = conn.execute('SELECT * FROM professors').fetchall()
    
    # Calculate average rating and review count for each professor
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
    return render_template_string(HOME_TEMPLATE, professors=professors_list, search=search_query, session=session)

@app.route('/professor/<int:prof_id>', methods=['GET', 'POST'])
def professor(prof_id):
    # Enforce login: Check if user session exists
    if 'user' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    
    # Handle submitting a new review (Restricted to students only)
    if request.method == 'POST' and session.get('role') == 'student':
        rating = request.form['rating']
        comment = request.form['comment']
        if rating and comment:
            conn.execute('INSERT INTO reviews (professor_id, rating, comment) VALUES (?, ?, ?)', (prof_id, rating, comment))
            conn.commit()
        return redirect(url_for('professor', prof_id=prof_id))
    
    # Fetch professor details
    prof = conn.execute('SELECT * FROM professors WHERE id = ?', (prof_id,)).fetchone()
    
    # Fetch reviews
    reviews = conn.execute('SELECT * FROM reviews WHERE professor_id = ? ORDER BY id DESC', (prof_id,)).fetchall()
    
    # Calculate average rating
    avg = conn.execute('SELECT AVG(rating) FROM reviews WHERE professor_id = ?', (prof_id,)).fetchone()[0]
    avg_rating = round(avg, 1) if avg else None
    
    # Calculate chart data (count of 5s, 4s, 3s, 2s, 1s)
    rating_counts = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
    for r in reviews:
        if r['rating'] in rating_counts:
            rating_counts[r['rating']] += 1
            
    chart_data = [rating_counts[5], rating_counts[4], rating_counts[3], rating_counts[2], rating_counts[1]]
    
    conn.close()
    return render_template_string(PROF_TEMPLATE, professor=prof, reviews=reviews, avg_rating=avg_rating, chart_data=chart_data, session=session)


# ==========================================
# MAIN EXECUTION
# ==========================================
if __name__ == '__main__':
    # Initialize the database file when the app starts
    init_db()
    print("\n" + "="*50)
    print("🎓 VCET Profrate is starting up!")
    print("Open your browser and go to: http://127.0.0.1:5000")
    print("="*50 + "\n")
    # Run the web server
    app.run(debug=True, port=5000)