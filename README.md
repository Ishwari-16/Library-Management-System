# 📚 Smart Library Management System

A modern, professional Library Management System built with Flask, featuring a beautiful SaaS-level UI with glassmorphism design, authentication, real-time analytics, and responsive layout.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

### Core Functionality
- **Book Management**: Add, search, and manage books with cover image uploads
- **Member Management**: Register and manage library members
- **Issue/Return Books**: Track book issues and returns
- **SQLite Database**: Lightweight, efficient data storage

### Modern UI/UX
- **Purple-Blue SaaS Theme**: Professional gradient color palette
- **Glassmorphism Design**: Modern frosted glass effects
- **Responsive Layout**: Works perfectly on desktop, tablet, and mobile
- **Dark Mode Toggle**: Persisted dark theme with smooth transitions
- **Animated Hero Section**: Beautiful landing page with floating animations
- **Floating Book Cards**: Hover effects with lift and shadow glow

### Authentication & Security
- **User Registration**: Secure account creation
- **Login/Logout**: Session-based authentication
- **Password Hashing**: Secure password storage using Werkzeug
- **Protected Routes**: Dashboard and features require authentication

### Analytics & Statistics
- **Dashboard Cards**: Animated counters for key metrics
- **Chart.js Integration**: Beautiful data visualization
  - Monthly issue trends (Line chart)
  - Book status distribution (Doughnut chart)
  - Most issued books (Bar chart)
- **Real-time Statistics**: Live data from SQLite database

### Advanced Features
- **AJAX Live Search**: Instant book search without page reload
- **Book Cover Upload**: Upload and display book cover images
- **Bootstrap Icons**: Modern iconography throughout
- **Smooth Animations**: Fade-in, slide, and floating effects
- **Sidebar Navigation**: Collapsible responsive sidebar

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone or download the project**
   ```bash
   cd library-management-system
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://127.0.0.1:5000`

## 📁 Project Structure

```
library-management-system/
│
├── app.py                      # Main Flask application
├── library.db                  # SQLite database (auto-created)
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
├── static/
│   ├── css/
│   │   └── style.css          # Custom styles with glassmorphism
│   ├── js/
│   │   └── main.js            # JavaScript for interactions
│   ├── uploads/
│   │   └── books/             # Book cover uploads
│   └── images/                # Static images
│
└── templates/
    ├── base.html              # Base template with navbar/footer
    ├── landing.html           # Landing page
    ├── login.html             # Login page
    ├── register.html          # Registration page
    ├── dashboard.html         # Dashboard with charts
    ├── books.html             # Book management
    ├── members.html           # Member management
    └── issue.html             # Issue book page
```

## 🎨 Technology Stack

### Backend
- **Flask 3.0**: Python web framework
- **SQLite**: Lightweight database
- **Werkzeug**: Password hashing and security

### Frontend
- **Bootstrap 5**: Responsive UI framework
- **Bootstrap Icons**: Icon library
- **Chart.js 4**: Data visualization
- **Vanilla JavaScript**: Interactivity and AJAX

### Design
- **CSS Variables**: Custom theming
- **Glassmorphism**: Modern frosted glass effects
- **CSS Animations**: Smooth transitions and effects
- **Responsive Design**: Mobile-first approach

## 🔧 Configuration

### Database Schema

The application automatically creates the following tables:

- **books**: id, title, author, available, cover_image, created_at
- **members**: id, name, email, created_at
- **issues**: id, book_id, member_id, issue_date, return_date
- **users**: id, username, email, password_hash, created_at

### Environment Variables

To change the secret key, modify in `app.py`:
```python
app.secret_key = 'your-secret-key-change-in-production'
```

## 📱 Usage Guide

### First Time Setup

1. **Register an account** at `/register`
2. **Login** with your credentials at `/login`
3. **Explore the dashboard** to see statistics

### Managing Books

1. Go to **Books** section
2. Fill in title and author
3. Optionally upload a cover image
4. Click **Add Book**
5. Use the search bar for instant filtering

### Managing Members

1. Go to **Members** section
2. Enter member name and email
3. Click **Add Member**

### Issuing Books

1. Go to **Issue Book** section
2. Select a book from available books
3. Select a member
4. Click **Issue Book**

### Returning Books

1. Go to **Books** section
2. Find the issued book
3. Click **Return** button

## 🌐 Deployment

### Render.com (Recommended)

1. Create a `runtime.txt` file:
   ```
   python-3.9.16
   ```

2. Push to GitHub

3. Connect repository to Render.com

4. Render will automatically detect Flask and deploy

### Other Platforms

The application can be deployed to:
- Heroku
- PythonAnywhere
- AWS EC2
- DigitalOcean
- Any platform supporting Python/Flask

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 👨‍💻 Author

Built with ❤️ using Flask, Bootstrap, and modern web technologies.

## 🎯 Features for Portfolio/Resume

This project demonstrates:
- Full-stack web development (Python/Flask + HTML/CSS/JS)
- Modern UI/UX design principles
- Database design and management
- Authentication and security
- RESTful API design
- Responsive web design
- Data visualization with charts
- AJAX and dynamic content
- File upload handling
- Session management

Perfect for internship and job applications in software development roles!

## 📞 Support

For issues or questions, please open an issue on GitHub.

---

**Note**: This is a portfolio-quality project suitable for demonstrating full-stack development skills to potential employers.