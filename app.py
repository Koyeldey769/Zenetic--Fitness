# -----------------------------
# app.py - Zenetic Fitness & Meal Planner Website (Corrected Redirects)
# -----------------------------

from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors
import re
import datetime
import json
from math import floor # Needed for timer calculations
from functools import wraps # For @login_required decorator (if you add it)



# from werkzeug.security import generate_password_hash, check_password_hash # Import if using password hashing

app = Flask(__name__)
app.secret_key = 'your_secret_key_here' # CHANGE THIS IN PRODUCTION

@app.after_request
def add_header(response):
    response.cache_control.max_age = 31536000  # 1 year
    return response

# -----------------------------
# MySQL Configuration
# -----------------------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''  # Enter your MySQL password if set
app.config['MYSQL_DB'] = 'fitness_planner'

# Error Handling for MySQL connection
try:
    mysql = MySQL(app)
except Exception as e:
    print(f"Error connecting to MySQL: {e}")
    # Consider adding logic to stop the app or notify admin

# -----------------------------
# LOGIN REQUIRED DECORATOR (Optional but Recommended)
# -----------------------------
def login_required(f):
    """
    Decorator to ensure a user is logged in before accessing a route.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'loggedin' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# -----------------------------
# ROUTES
# -----------------------------

# ---------- INDEX (Handles '/') ----------
@app.route('/')
def index():
    user_name = None # Default to None if not logged in
    if 'user_id' in session:
        # If logged in, fetch the name from the session to display on home.html
        user_name = session.get('name', 'User') # Use .get() with a default

    # Always render home.html, passing the name if available
    # This ensures both logged-in and logged-out users see home.html via '/'
    return render_template('home.html', name=user_name)


# ---------- REGISTER ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    # --- If user is already logged in, redirect them away from register ---
    if 'loggedin' in session:
        return redirect(url_for('index')) # Redirect logged-in users to home

    msg = ''
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm = request.form.get('confirm')
        age = request.form.get('age') # Get age if you added it to the form
        gender = request.form.get('gender') # Get gender if you added it to the form

        # Basic Validation (Include age and gender if applicable)
        # if not name or not email or not password or not confirm or not age or not gender:
        if not name or not email or not password or not confirm: # Use this if age/gender are optional or not added yet
            msg = '⚠️ Please fill all required fields!'
        elif password != confirm:
            msg = '⚠️ Passwords do not match!'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            msg = '⚠️ Invalid email address!'
        # Add age validation if needed (e.g., must be a number)
        # elif age and not age.isdigit():
        #     msg = '⚠️ Please enter a valid age.'

        else:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            account = cursor.fetchone()

            if account:
                msg = '⚠️ Account already exists!'
            else:
                try:
                    # In production, HASH the password here!
                    # hashed_password = generate_password_hash(password)
                    # Use plain password for now as per your code
                    cursor.execute(
                        # Update INSERT statement if you added age/gender columns
                        # 'INSERT INTO users (name, email, password, age, gender) VALUES (%s, %s, %s, %s, %s)',
                        # (name, email, password, age, gender)
                        'INSERT INTO users (name, email, password) VALUES (%s, %s, %s)',
                        (name, email, password) # Pass only required fields for now
                    )
                    mysql.connection.commit()
                    flash('✅ Registration successful! You can log in now.', 'success')
                    return redirect(url_for('login'))
                except MySQLdb.Error as e:
                     flash(f'❌ Database error during registration: {e}', 'danger')
                 
    return render_template('register.html', msg=msg)


# ---------- LOGIN ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
     # --- If user is already logged in, redirect them away from login ---
    if 'loggedin' in session:
        return redirect(url_for('index')) # Redirect logged-in users to home

    msg = ''
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            msg = 'Please enter email and password!'
        else:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            # In production, verify hashed password here!
            # cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            # user = cursor.fetchone()
            # if user and check_password_hash(user['password'], password): ...
            cursor.execute('SELECT * FROM users WHERE email = %s AND password = %s', (email, password,))
            user = cursor.fetchone()

            if user:
                session['user_id'] = user['id']
                session['email'] = user['email']
                session['name'] = user['name']
                session['loggedin'] = True
                # CORRECTED REDIRECT: Go to 'index' (home screen) after login
                return redirect(url_for('index'))
            else:
                msg = '❌ Incorrect Email or Password!'

    return render_template('login.html', msg=msg)


# ---------- LOGOUT ----------
@app.route('/logout')
@login_required # Apply decorator
def logout():
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('login'))





# ---------- DASHBOARD (Main view for logged-in user - SINGLE DEFINITION) ----------
@app.route('/dashboard')
@login_required # Apply decorator
def dashboard():
    user_id = session['user_id']
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    tasks = []
    tasks_by_date = {}
    consistency_days_weight = 0
    consistency_days_workout = 0
    pending_tasks_today = 0 # Initialize here

    try:
        # 1. Fetch ALL tasks for the calendar AND count pending for today
        cursor.execute('SELECT id, task, date, is_done FROM tasks WHERE user_id = %s ORDER BY date ASC', (user_id,))
        tasks = cursor.fetchall()
        today_str = datetime.date.today().strftime('%Y-%m-%d') # Get today's date string

        for task in tasks:
            date_obj = task.get('date') # Get the date object safely
            if isinstance(date_obj, (datetime.date, datetime.datetime)):
                date_str = date_obj.strftime('%Y-%m-%d')
                # Count pending tasks for today
                if date_str == today_str and not task.get('is_done'):
                    pending_tasks_today += 1 # Increment the count
            else:
                date_str = str(date_obj if date_obj else '') # Handle None or invalid date

            if date_str: # Only add if date is valid
                if date_str not in tasks_by_date: tasks_by_date[date_str] = []
                tasks_by_date[date_str].append({'id': task['id'], 'title': task['task'], 'done': task.get('is_done', False)})

        # 2. Calculate Weekly Consistency (Weight)
        end_date = datetime.date.today()
        start_date = end_date - datetime.timedelta(days=6)
        cursor.execute("SELECT COUNT(DISTINCT date) as days_logged FROM progress WHERE user_id = %s AND date BETWEEN %s AND %s", (user_id, start_date.isoformat(), end_date.isoformat()))
        consistency_data_weight = cursor.fetchone()
        if consistency_data_weight: consistency_days_weight = consistency_data_weight.get('days_logged', 0)

        # 3. Calculate Weekly Consistency (Workout)
        cursor.execute("SELECT COUNT(DISTINCT completion_date) as days_logged FROM user_workouts WHERE user_id = %s AND completion_date BETWEEN %s AND %s", (user_id, start_date.isoformat(), end_date.isoformat()))
        consistency_data_workout = cursor.fetchone()
        if consistency_data_workout: consistency_days_workout = consistency_data_workout.get('days_logged', 0)

    except MySQLdb.Error as e:
        flash(f'❌ Database error fetching dashboard data: {e}', 'danger')
        # Ensure defaults are set even on error
        tasks_by_date = {}
        consistency_days_weight = 0
        consistency_days_workout = 0
        pending_tasks_today = 0 # Ensure default is set on error


    weekly_consistency_weight = round((consistency_days_weight / 7) * 100) if consistency_days_weight else 0
    weekly_consistency_workout = round((consistency_days_workout / 7) * 100) if consistency_days_workout else 0

    # CORRECTED RETURN STATEMENT: Ensure pending_tasks_today is passed
    return render_template('dashboard.html',
                           name=session.get('name', 'User'),
                           tasks_by_date_json=json.dumps(tasks_by_date),
                           weekly_consistency_weight=weekly_consistency_weight,
                           consistency_days_weight=consistency_days_weight,
                           weekly_consistency_workout=weekly_consistency_workout,
                           consistency_days_workout=consistency_days_workout,
                           pending_tasks_today=pending_tasks_today)


# ---------- JOURNAL ----------
@app.route('/journal', methods=['GET', 'POST'])
@login_required # Apply decorator
def journal():
    user_id = session['user_id']
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    if request.method == 'POST':
        entry_content = request.form.get('entry_content')
        entry_date = request.form.get('entry_date')

        if not entry_content or not entry_date:
            flash('⚠️ Please fill out both the content and the date.', 'warning')
        else:
            try:
                cursor.execute('SELECT * FROM journal_entries WHERE user_id = %s AND entry_date = %s', (user_id, entry_date))
                existing_entry = cursor.fetchone()
                if existing_entry:
                    flash(f'⚠️ An entry already exists for {entry_date}.', 'warning')
                else:
                    cursor.execute('INSERT INTO journal_entries (user_id, entry_date, content) VALUES (%s, %s, %s)',
                                   (user_id, entry_date, entry_content))
                    mysql.connection.commit()
                    flash('✅ Journal entry saved successfully!', 'success')
                    return redirect(url_for('journal'))
            except MySQLdb.Error as e:
                flash(f'❌ Database error saving journal entry: {e}', 'danger')

    # GET Request Logic
    journal_entries = []
    latest_progress = None
    try:
        cursor.execute('SELECT * FROM journal_entries WHERE user_id = %s ORDER BY entry_date DESC', (user_id,))
        journal_entries = cursor.fetchall()
        cursor.execute('SELECT weight, date FROM progress WHERE user_id = %s ORDER BY date DESC LIMIT 1', (user_id,))
        latest_progress = cursor.fetchone()
    except MySQLdb.Error as e:
        flash('❌ Database error fetching journal data. Tables might be missing.', 'danger')

    today = datetime.date.today().isoformat()
    return render_template('journal.html',
                           entries=journal_entries,
                           today=today,
                           latest_progress=latest_progress)


# ---------- PROGRESS ----------
@app.route('/progress', methods=['GET', 'POST'])
@login_required # Apply decorator
def progress():
    user_id = session['user_id']
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    today = datetime.date.today().isoformat()
    chart_data_json = json.dumps({'dates': [], 'weights': []})
    progress_data = []
    recent_workouts = []
    task_completion_rate = 0 # Initialize

    if request.method == 'POST':
        weight = request.form.get('weight')
        log_date = request.form.get('log_date')
        calories = request.form.get('calories', 0)

        if weight and log_date:
            try:
                cursor.execute('SELECT id FROM progress WHERE user_id = %s AND date = %s', (user_id, log_date))
                existing = cursor.fetchone()
                if existing:
                    cursor.execute(
                        'UPDATE progress SET weight = %s, calories_burned = %s WHERE user_id = %s AND date = %s',
                        (weight, calories, user_id, log_date)
                    )
                    flash('✅ Progress updated for this date!', 'success')
                else:
                    cursor.execute(
                        'INSERT INTO progress (user_id, date, weight, calories_burned) VALUES (%s, %s, %s, %s)',
                        (user_id, log_date, weight, calories)
                    )
                    flash('✅ Progress logged successfully!', 'success')
                mysql.connection.commit()
                return redirect(url_for('progress'))
            except MySQLdb.Error as e:
                flash(f'❌ Database error: {e}', 'danger')
        else:
             flash('⚠️ Weight and Date are required.', 'warning')


    # Fetch data for GET request
    try:
        cursor.execute('SELECT date, weight FROM progress WHERE user_id = %s ORDER BY date ASC', (user_id,))
        progress_data = cursor.fetchall()
        
        dates = [entry['date'].strftime('%b %d') for entry in progress_data if isinstance(entry.get('date'), (datetime.date, datetime.datetime))]
        weights = [entry['weight'] for entry in progress_data if entry.get('weight') is not None]
        chart_data_json = json.dumps({'dates': dates, 'weights': weights})
        
        cursor.execute("""
            SELECT uw.completion_date, w.title, w.category
            FROM user_workouts uw JOIN workouts w ON uw.workout_id = w.id
            WHERE uw.user_id = %s ORDER BY uw.completion_date DESC LIMIT 10
        """, (user_id,))
        recent_workouts = cursor.fetchall()

        # Calculate Task Completion Rate
        end_date = datetime.date.today()
        start_date = end_date - datetime.timedelta(days=6)
        cursor.execute("""
            SELECT 
                COUNT(*) as total_tasks, 
                SUM(CASE WHEN is_done = TRUE THEN 1 ELSE 0 END) as completed_tasks
            FROM tasks
            WHERE user_id = %s AND date BETWEEN %s AND %s
        """, (user_id, start_date.isoformat(), end_date.isoformat()))
        task_stats = cursor.fetchone()
        if task_stats and task_stats.get('total_tasks', 0) > 0:
             # Ensure completed_tasks is not None before division
            completed = task_stats.get('completed_tasks', 0)
            total = task_stats['total_tasks']
            if completed is not None:
                 task_completion_rate = round((completed / total) * 100)

    except MySQLdb.Error as e:
        flash(f'❌ Database error fetching progress data: {e}', 'danger')
        progress_data = []
        recent_workouts = []
        task_completion_rate = 0


    return render_template('progress.html',
                           progress_entries=progress_data,
                           chart_data_json=chart_data_json,
                           recent_workouts=recent_workouts,
                           task_completion_rate=task_completion_rate, 
                           today=today)


# ---------- MEAL PLAN ----------
@app.route('/mealplan', methods=['GET', 'POST'])
@login_required # Apply decorator
def mealplan():
    user_id = session['user_id']
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    veg_recipes, non_veg_recipes, logged_meals = [], [], []
    today = datetime.date.today().isoformat()
    daily_totals = {'calories': 0, 'protein': 0, 'carbs': 0, 'fat': 0}
    
    try:
        if request.method == 'POST':
            recipe_id = request.form.get('recipe_id')
            log_date = request.form.get('log_date')
            meal_type = request.form.get('meal_type')
            
            if recipe_id and log_date and meal_type:
                cursor.execute('INSERT INTO user_meals (user_id, recipe_id, log_date, meal_type) VALUES (%s, %s, %s, %s)',
                               (user_id, recipe_id, log_date, meal_type))
                mysql.connection.commit()
                flash('✅ Meal logged successfully!', 'success')
                return redirect(url_for('mealplan'))
            else:
                flash('⚠️ Missing meal logging data.', 'warning')

        # Fetch recipes
        cursor.execute('SELECT * FROM recipes ORDER BY title ASC')
        all_recipes = cursor.fetchall()
        for recipe in all_recipes:
            if recipe.get('diet_type') == 'Veg': veg_recipes.append(recipe)
            elif recipe.get('diet_type') == 'Non-Veg': non_veg_recipes.append(recipe)

        # Fetch today's logged meals
        cursor.execute(""" SELECT um.meal_type, r.title, r.calories, r.protein, r.carbs, r.fat
                           FROM user_meals um JOIN recipes r ON um.recipe_id = r.id
                           WHERE um.user_id = %s AND um.log_date = %s ORDER BY um.meal_type """, (user_id, today))
        logged_meals = cursor.fetchall()
        
        # Calculate totals
        daily_totals = {
            'calories': sum(m.get('calories', 0) for m in logged_meals),
            'protein': sum(m.get('protein', 0) for m in logged_meals),
            'carbs': sum(m.get('carbs', 0) for m in logged_meals),
            'fat': sum(m.get('fat', 0) for m in logged_meals)
        }

    except MySQLdb.Error as e:
        flash(f'❌ Database error: {e}. Meal Planner might be incomplete.', 'danger')

    return render_template('mealplan.html',
                           veg_recipes=veg_recipes, non_veg_recipes=non_veg_recipes,
                           logged_meals=logged_meals, daily_totals=daily_totals, today=today)


# ---------- TASKS / CHECKLIST ----------
@app.route('/tasks', methods=['GET', 'POST'])
@login_required # Apply decorator
def tasks():
    user_id = session['user_id']
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    if request.method == 'POST':
        action = request.form.get('action')
        try:
            if action == 'add':
                new_task = request.form.get('task')
                task_date = request.form.get('date')
                if new_task and task_date:
                    cursor.execute('INSERT INTO tasks (user_id, task, date) VALUES (%s, %s, %s)', (user_id, new_task, task_date))
                    mysql.connection.commit()
                    flash('✅ Task added successfully!', 'success')
                else: flash('⚠️ Task and Date are required.', 'warning')

            elif action == 'toggle':
                task_id = request.form.get('task_id')
                is_done = request.form.get('is_done') == 'True'
                if task_id:
                    cursor.execute('UPDATE tasks SET is_done = %s WHERE id = %s AND user_id = %s', (not is_done, task_id, user_id))
                    mysql.connection.commit()
                    flash('✅ Task status updated.', 'success')

            elif action == 'delete':
                task_id = request.form.get('task_id')
                if task_id:
                    cursor.execute('DELETE FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
                    mysql.connection.commit()
                    flash('🗑️ Task deleted.', 'danger')

        except MySQLdb.Error as e:
            flash(f'❌ Database error: {e}', 'danger')

        return redirect(url_for('tasks')) # Redirect after POST

    # GET Request: Fetch tasks
    tasks_list = []
    try:
        cursor.execute('SELECT id, task, date, is_done FROM tasks WHERE user_id = %s ORDER BY date DESC, is_done ASC', (user_id,))
        tasks_list = cursor.fetchall()
    except MySQLdb.Error:
        tasks_list = []
        flash('❌ Database error: Tasks table is missing.', 'danger')

    return render_template('tasks.html',
                           tasks=tasks_list,
                           today=datetime.date.today().isoformat())


# ---------- WORKOUTS (Functional) ----------
@app.route('/workouts', methods=['GET', 'POST'])
@login_required # Apply decorator
def workouts():
    user_id = session['user_id']
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    today = datetime.date.today().isoformat()

    if request.method == 'POST':
        workout_id = request.form.get('workout_id')
        completion_date = request.form.get('completion_date', today)

        if workout_id:
            try:
                cursor.execute("SELECT id FROM user_workouts WHERE user_id = %s AND workout_id = %s AND completion_date = %s", (user_id, workout_id, completion_date))
                if not cursor.fetchone():
                    cursor.execute("INSERT INTO user_workouts (user_id, workout_id, completion_date) VALUES (%s, %s, %s)",
                                   (user_id, workout_id, completion_date))
                    mysql.connection.commit()
                    flash('💪 Workout logged successfully!', 'success')
                else:
                    flash('✅ Workout already logged for this date.', 'info')
                return redirect(url_for('workouts'))
            except MySQLdb.Error as e:
                flash(f'❌ Database error logging workout: {e}', 'danger')
        else:
             flash('⚠️ Workout ID missing.', 'warning')

    # GET Request: Fetch all workouts and categorize
    yoga_workouts = []
    general_workouts = []
    try:
        # Fetch video_url
        cursor.execute("SELECT id, title, category, description, duration_minutes, video_url FROM workouts ORDER BY category, title")
        all_workouts = cursor.fetchall()
        for w in all_workouts:
            if w.get('category') in ['Yoga', 'Weight Loss']:
                yoga_workouts.append(w)
            else:
                general_workouts.append(w)
    except MySQLdb.Error as e:
        flash(f'❌ Database error fetching workouts: {e}', 'danger')

    spotify_playlist_uri = "spotify:playlist:37i9dQZF1DX76Wlfdnj7AP"

    return render_template('workouts.html',
                           general_workouts=general_workouts,
                           yoga_workouts=yoga_workouts,
                           spotify_playlist_uri=spotify_playlist_uri,
                           today=today)


# ---------- GOAL SETTING ----------
@app.route('/goals', methods=['GET', 'POST'])
@login_required # Apply decorator
def goals():
    user_id = session['user_id']
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    if request.method == 'POST':
        goal_type = request.form.get('goal_type')
        target_value = request.form.get('target_value')
        target_unit = request.form.get('target_unit')
        target_date = request.form.get('target_date')
        
        if not goal_type or not target_value or not target_unit or not target_date:
            flash('⚠️ Please fill out all goal fields.', 'warning')
        else:
            try:
                cursor.execute("""
                    INSERT INTO goals (user_id, goal_type, target_value, target_unit, target_date, status) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (user_id, goal_type, float(target_value), target_unit, target_date, 'active'))
                mysql.connection.commit()
                flash('🎯 Goal added successfully!', 'success')
                return redirect(url_for('goals')) # Redirect to refresh
            except ValueError:
                 flash('⚠️ Invalid target value. Please enter a number.', 'warning')
            except MySQLdb.Error as e:
                flash(f'❌ Database error: {e}', 'danger')

    # GET Request: Fetch existing goals
    active_goals = []
    try:
        cursor.execute("SELECT * FROM goals WHERE user_id = %s AND status = 'active' ORDER BY target_date ASC", (user_id,))
        active_goals = cursor.fetchall()
    except MySQLdb.Error:
        active_goals = [] # Ensure it's a list even on error
        flash('❌ Could not load goals. Database table might be missing.', 'danger')

    return render_template('goals.html', active_goals=active_goals)


# ---------- EXTRA PAGES ----------
@app.route('/features')
def features():
    # Show marketing page regardless of login status
    return render_template('features.html')


@app.route('/pricing')
def pricing():
    return render_template('pricing.html')


@app.route('/contact')
def contact(): 
    return render_template('contact.html')

# -----------------------------
# MAIN
# -----------------------------
if __name__ == '__main__':
    app.run(debug=True)