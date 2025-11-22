from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import random
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')

# Database initialization
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  email TEXT)''')
    
    # Food selections table
    c.execute('''CREATE TABLE IF NOT EXISTS food_selections
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  food_item TEXT,
                  category TEXT,
                  FOREIGN KEY(user_id) REFERENCES users(id))''')
    
    conn.commit()
    conn.close()

# Food database - organized by category
FOOD_DATABASE = {
    'Fruits': [
        {'name': 'Apple', 'nutrition': 'Rich in fiber and vitamin C'},
        {'name': 'Banana', 'nutrition': 'High in potassium and energy'},
        {'name': 'Orange', 'nutrition': 'Excellent source of vitamin C'},
        {'name': 'Strawberry', 'nutrition': 'Low calorie, high in antioxidants'},
        {'name': 'Blueberry', 'nutrition': 'Packed with antioxidants'},
        {'name': 'Mango', 'nutrition': 'Rich in vitamins A and C'},
        {'name': 'Grape', 'nutrition': 'Contains resveratrol antioxidants'},
        {'name': 'Watermelon', 'nutrition': 'Hydrating, contains lycopene'},
    ],
    'Vegetables': [
        {'name': 'Broccoli', 'nutrition': 'High in vitamins K and C'},
        {'name': 'Spinach', 'nutrition': 'Rich in iron and calcium'},
        {'name': 'Carrot', 'nutrition': 'Excellent source of beta-carotene'},
        {'name': 'Tomato', 'nutrition': 'Contains lycopene antioxidant'},
        {'name': 'Bell Pepper', 'nutrition': 'High in vitamin C'},
        {'name': 'Cucumber', 'nutrition': 'Hydrating and low calorie'},
        {'name': 'Lettuce', 'nutrition': 'Low calorie, contains folate'},
        {'name': 'Kale', 'nutrition': 'Superfood rich in nutrients'},
    ],
    'Proteins': [
        {'name': 'Chicken Breast', 'nutrition': 'Lean protein, low fat'},
        {'name': 'Salmon', 'nutrition': 'Rich in omega-3 fatty acids'},
        {'name': 'Eggs', 'nutrition': 'Complete protein source'},
        {'name': 'Greek Yogurt', 'nutrition': 'High protein, probiotic'},
        {'name': 'Tofu', 'nutrition': 'Plant-based protein'},
        {'name': 'Lentils', 'nutrition': 'High in protein and fiber'},
        {'name': 'Chickpeas', 'nutrition': 'Plant protein with fiber'},
        {'name': 'Tuna', 'nutrition': 'Lean protein, omega-3'},
    ],
    'Grains': [
        {'name': 'Brown Rice', 'nutrition': 'Whole grain, rich in fiber'},
        {'name': 'Quinoa', 'nutrition': 'Complete protein grain'},
        {'name': 'Oatmeal', 'nutrition': 'High fiber, heart healthy'},
        {'name': 'Whole Wheat Bread', 'nutrition': 'Complex carbohydrates'},
        {'name': 'Pasta', 'nutrition': 'Energy-providing carbs'},
        {'name': 'Barley', 'nutrition': 'High in fiber and minerals'},
        {'name': 'Couscous', 'nutrition': 'Light grain, quick energy'},
        {'name': 'Wild Rice', 'nutrition': 'Nutrient-dense whole grain'},
    ],
    'Snacks': [
        {'name': 'Almonds', 'nutrition': 'Healthy fats and protein'},
        {'name': 'Dark Chocolate', 'nutrition': 'Antioxidants in moderation'},
        {'name': 'Hummus', 'nutrition': 'Protein-rich chickpea spread'},
        {'name': 'Popcorn', 'nutrition': 'Whole grain, low calorie'},
        {'name': 'Cheese', 'nutrition': 'Calcium and protein'},
        {'name': 'Yogurt', 'nutrition': 'Probiotic and protein'},
        {'name': 'Trail Mix', 'nutrition': 'Energy blend of nuts & fruits'},
        {'name': 'Granola Bar', 'nutrition': 'Quick energy snack'},
    ]
}

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
@login_required
def index():
    return render_template('index.html', username=session.get('username'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form.get('email', '')
        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        
        # Check if username exists
        c.execute('SELECT * FROM users WHERE username = ?', (username,))
        if c.fetchone():
            flash('Username already exists!', 'danger')
            conn.close()
            return redirect(url_for('register'))
        
        # Hash password and create user
        hashed_password = generate_password_hash(password)
        c.execute('INSERT INTO users (username, password, email) VALUES (?, ?, ?)',
                  (username, hashed_password, email))
        conn.commit()
        conn.close()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = c.fetchone()
        conn.close()
        
        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/food', methods=['GET', 'POST'])
@login_required
def food():
    if request.method == 'POST':
        user_id = session['user_id']
        selected_foods = request.form.getlist('foods')
        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        
        # Clear existing selections for this user
        c.execute('DELETE FROM food_selections WHERE user_id = ?', (user_id,))
        
        # Insert new selections
        for food_item in selected_foods:
            # Find category for this food
            category = None
            for cat, items in FOOD_DATABASE.items():
                if any(item['name'] == food_item for item in items):
                    category = cat
                    break
            
            if category:
                c.execute('INSERT INTO food_selections (user_id, food_item, category) VALUES (?, ?, ?)',
                          (user_id, food_item, category))
        
        conn.commit()
        conn.close()
        
        flash('Food selections saved successfully!', 'success')
        return redirect(url_for('food'))
    
    # Get user's current selections
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('SELECT food_item FROM food_selections WHERE user_id = ?', (session['user_id'],))
    user_selections = [row[0] for row in c.fetchall()]
    conn.close()
    
    return render_template('food.html', 
                         food_database=FOOD_DATABASE, 
                         user_selections=user_selections)

@app.route('/recommendations')
@login_required
def recommendations():
    user_id = session['user_id']
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('SELECT food_item, category FROM food_selections WHERE user_id = ?', (user_id,))
    selections = c.fetchall()
    conn.close()
    
    if not selections:
        flash('Please select your favorite foods first!', 'warning')
        return redirect(url_for('food'))
    
    # Group selections by category
    foods_by_category = {}
    for food, category in selections:
        if category not in foods_by_category:
            foods_by_category[category] = []
        foods_by_category[category].append(food)
    
    # Generate meal recommendations
    meal_recommendations = []
    
    # Breakfast ideas
    if 'Fruits' in foods_by_category or 'Grains' in foods_by_category:
        fruits = foods_by_category.get('Fruits', ['fruit'])
        grains = foods_by_category.get('Grains', ['oats'])
        proteins = foods_by_category.get('Proteins', ['yogurt'])
        
        meal_recommendations.append({
            'meal': 'Energizing Breakfast Bowl',
            'ingredients': f"{random.choice(grains)}, {random.choice(fruits)}, {random.choice(proteins)}",
            'nutrition': 'Balanced breakfast with complex carbs, natural sugars, and protein for sustained energy'
        })
    
    # Lunch ideas
    if 'Proteins' in foods_by_category and 'Vegetables' in foods_by_category:
        proteins = foods_by_category['Proteins']
        veggies = foods_by_category['Vegetables']
        grains = foods_by_category.get('Grains', ['rice'])
        
        meal_recommendations.append({
            'meal': 'Power Lunch Plate',
            'ingredients': f"{random.choice(proteins)}, {random.choice(veggies)}, {random.choice(grains)}",
            'nutrition': 'High-protein meal with vegetables for vitamins and whole grains for energy'
        })
    
    # Dinner ideas
    if 'Proteins' in foods_by_category:
        proteins = foods_by_category['Proteins']
        veggies = foods_by_category.get('Vegetables', ['mixed vegetables'])
        grains = foods_by_category.get('Grains', ['quinoa'])
        
        meal_recommendations.append({
            'meal': 'Balanced Dinner',
            'ingredients': f"{random.choice(proteins)}, {random.choice(veggies)}, {random.choice(grains)}",
            'nutrition': 'Well-rounded dinner with lean protein, fiber-rich vegetables, and complex carbs'
        })
    
    # Snack ideas
    if 'Snacks' in foods_by_category or 'Fruits' in foods_by_category:
        snacks = foods_by_category.get('Snacks', [])
        fruits = foods_by_category.get('Fruits', [])
        all_snacks = snacks + fruits
        
        if all_snacks:
            meal_recommendations.append({
                'meal': 'Healthy Snack',
                'ingredients': f"{random.choice(all_snacks)}",
                'nutrition': 'Nutritious snack option to maintain energy between meals'
            })
    
    # Smoothie ideas
    if 'Fruits' in foods_by_category:
        fruits = foods_by_category['Fruits']
        proteins = foods_by_category.get('Proteins', ['protein powder'])
        
        meal_recommendations.append({
            'meal': 'Refreshing Smoothie',
            'ingredients': f"{random.choice(fruits)}, {random.choice(proteins)}, mixed greens",
            'nutrition': 'Nutrient-packed smoothie with vitamins, minerals, and protein'
        })
    
    return render_template('recommendations.html', recommendations=meal_recommendations)

@app.route('/weekly')
@login_required
def weekly():
    user_id = session['user_id']
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('SELECT food_item, category FROM food_selections WHERE user_id = ?', (user_id,))
    selections = c.fetchall()
    conn.close()
    
    if not selections:
        flash('Please select your favorite foods first!', 'warning')
        return redirect(url_for('food'))
    
    # Group selections by category
    foods_by_category = {}
    for food, category in selections:
        if category not in foods_by_category:
            foods_by_category[category] = []
        foods_by_category[category].append(food)
    
    # Generate weekly meal plan (7 days, 3 meals each)
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    weekly_plan = []
    
    for day in days:
        day_meals = {
            'day': day,
            'breakfast': generate_meal('breakfast', foods_by_category),
            'lunch': generate_meal('lunch', foods_by_category),
            'dinner': generate_meal('dinner', foods_by_category)
        }
        weekly_plan.append(day_meals)
    
    return render_template('weekly.html', weekly_plan=weekly_plan)

@app.route('/monthly')
@login_required
def monthly():
    user_id = session['user_id']
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('SELECT food_item, category FROM food_selections WHERE user_id = ?', (user_id,))
    selections = c.fetchall()
    conn.close()
    
    if not selections:
        flash('Please select your favorite foods first!', 'warning')
        return redirect(url_for('food'))
    
    # Group selections by category
    foods_by_category = {}
    for food, category in selections:
        if category not in foods_by_category:
            foods_by_category[category] = []
        foods_by_category[category].append(food)
    
    # Generate monthly plan (4 weeks)
    monthly_plan = []
    
    for week_num in range(1, 5):
        week_plan = {
            'week': week_num,
            'days': []
        }
        
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        for day in days:
            day_meals = {
                'day': day,
                'breakfast': generate_meal('breakfast', foods_by_category, short=True),
                'lunch': generate_meal('lunch', foods_by_category, short=True),
                'dinner': generate_meal('dinner', foods_by_category, short=True)
            }
            week_plan['days'].append(day_meals)
        
        monthly_plan.append(week_plan)
    
    return render_template('monthly.html', monthly_plan=monthly_plan)

@app.route('/profile')
@login_required
def profile():
    user_id = session['user_id']
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Get user info
    c.execute('SELECT username, email FROM users WHERE id = ?', (user_id,))
    user_info = c.fetchone()
    
    # Get user's food selections grouped by category
    c.execute('SELECT food_item, category FROM food_selections WHERE user_id = ?', (user_id,))
    selections = c.fetchall()
    conn.close()
    
    # Group by category
    foods_by_category = {}
    for food, category in selections:
        if category not in foods_by_category:
            foods_by_category[category] = []
        foods_by_category[category].append(food)
    
    return render_template('profile.html', 
                         username=user_info[0], 
                         email=user_info[1],
                         foods_by_category=foods_by_category)

@app.route('/about')
@login_required
def about():
    return render_template('about.html')

# Helper function to generate meals
def generate_meal(meal_type, foods_by_category, short=False):
    """Generate a meal based on type and available foods"""
    
    proteins = foods_by_category.get('Proteins', ['protein'])
    veggies = foods_by_category.get('Vegetables', ['vegetables'])
    grains = foods_by_category.get('Grains', ['grains'])
    fruits = foods_by_category.get('Fruits', ['fruit'])
    
    if meal_type == 'breakfast':
        grain = random.choice(grains) if grains else 'oatmeal'
        fruit = random.choice(fruits) if fruits else 'berries'
        protein = random.choice(proteins) if proteins else 'yogurt'
        
        if short:
            return f"{grain} & {fruit}"
        return f"{grain} with {fruit} and {protein}"
    
    elif meal_type == 'lunch':
        protein = random.choice(proteins) if proteins else 'chicken'
        veggie = random.choice(veggies) if veggies else 'salad'
        grain = random.choice(grains) if grains else 'rice'
        
        if short:
            return f"{protein} & {veggie}"
        return f"{protein} with {veggie} and {grain}"
    
    elif meal_type == 'dinner':
        protein = random.choice(proteins) if proteins else 'fish'
        veggie = random.choice(veggies) if veggies else 'vegetables'
        grain = random.choice(grains) if grains else 'quinoa'
        
        if short:
            return f"{protein} & {veggie}"
        return f"{protein} with roasted {veggie} and {grain}"
    
    return "Balanced meal"

# Initialize database on startup
if __name__ == '__main__':
    init_db()
    app.run(host="0.0.0.0", port=5000)
