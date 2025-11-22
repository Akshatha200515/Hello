# Food Choice Assistant

## Overview
Food Choice Assistant is a complete, professional Flask web application that helps users make healthier food choices through personalized meal recommendations and automated meal planning.

**Current State:** Fully functional and running on Replit at port 5000

**Last Updated:** November 22, 2024

## Features
- ✅ User authentication system with secure password hashing
- ✅ Session-based authentication protecting all pages
- ✅ Food selection interface with 5 categories (Fruits, Vegetables, Proteins, Grains, Snacks)
- ✅ Personalized meal recommendations based on user selections
- ✅ Dynamic weekly meal plan generator (7 days × 3 meals)
- ✅ Dynamic monthly meal plan generator (4 weeks)
- ✅ User profile management with food selection editing
- ✅ Professional responsive UI with pastel/mint/teal/blue gradient theme

## Project Architecture

### Backend (Flask)
- **app.py**: Main Flask application with all routes and business logic
  - Database initialization (SQLite)
  - User authentication (registration, login, logout)
  - Food selection management
  - Meal recommendation engine
  - Weekly and monthly meal plan generators
  
### Database (SQLite)
- **users table**: Stores user credentials with hashed passwords
- **food_selections table**: Stores user food preferences by category

### Frontend
- **Templates**: 10 HTML templates using Jinja2 template inheritance
  - base.html: Shared layout with navbar and footer
  - Authentication: login.html, register.html
  - Main pages: index.html, food.html, recommendations.html, profile.html, about.html
  - Meal plans: weekly.html, monthly.html
  
- **Static Assets**:
  - styles.css: Professional gradient theme with responsive design
  - script.js: Client-side interactivity and animations

## Technology Stack
- **Backend**: Python 3.11, Flask 3.1.2
- **Security**: Werkzeug password hashing
- **Database**: SQLite3 (built-in)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Deployment**: Configured for Replit (0.0.0.0:5000)

## File Structure
```
food_choice_app/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── database.db           # SQLite database (auto-created)
├── static/
│   ├── styles.css        # Professional gradient CSS
│   └── script.js         # Client-side JavaScript
└── templates/
    ├── base.html         # Base template with navbar/footer
    ├── login.html        # Login page
    ├── register.html     # Registration page
    ├── index.html        # Home/dashboard
    ├── food.html         # Food selection interface
    ├── recommendations.html  # Meal recommendations
    ├── weekly.html       # Weekly meal plan
    ├── monthly.html      # Monthly meal plan
    ├── profile.html      # User profile
    └── about.html        # About page
```

## Routes
- `/` - Home dashboard (login required)
- `/login` - User login
- `/register` - User registration
- `/logout` - User logout
- `/food` - Food selection page (login required)
- `/recommendations` - Personalized meal recommendations (login required)
- `/weekly` - Weekly meal plan (login required)
- `/monthly` - Monthly meal plan (login required)
- `/profile` - User profile (login required)
- `/about` - About page (login required)

## Design Theme
- **Color Palette**: Pastel/mint/teal/blue gradients
- **UI Components**: Rounded cards with drop shadows and hover animations
- **Responsive**: Mobile-friendly layout
- **Typography**: Clean, modern fonts with good spacing

## Key Features Implementation

### Authentication
- Werkzeug password hashing for security
- Session-based authentication
- Login required decorator protects routes

### Food Database
- 40 foods across 5 categories
- Each food has nutrition information
- Stored as Python dictionaries (no external API)

### Meal Generation
- Dynamically creates meals based on user selections
- Weekly plan: 7 days × 3 meals (breakfast, lunch, dinner)
- Monthly plan: 4 weeks with compact meal display
- Regenerate button for fresh plans

## Running the Application
The Flask app is configured to run automatically on Replit:
- Host: 0.0.0.0
- Port: 5000
- Database: Auto-initializes on first run

## User Workflow
1. Register/Login
2. Select favorite foods from categories
3. View personalized recommendations
4. Access weekly and monthly meal plans
5. Manage profile and food selections

## Recent Changes
- Initial project setup with complete functionality (Nov 22, 2024)
- All templates created with base template inheritance
- Professional gradient CSS theme implemented
- JavaScript interactivity added (flash messages, form validation, animations)
- SQLite database with user authentication
- Meal recommendation and planning logic implemented
