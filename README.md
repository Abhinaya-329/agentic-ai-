# EduPlanner - Academic Task Manager

EduPlanner is a simple yet powerful web application designed to help students manage their academic tasks, assignments, and deadlines effectively. With an intuitive interface, students can easily add, track, and complete their academic tasks.

## Features

- Add, edit, and delete tasks
- Set due dates and priorities
- Mark tasks as complete
- Filter tasks by status (All, Active, Completed)
- Responsive design that works on all devices
- Clean and modern user interface

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/eduplanner.git
   cd eduplanner
   ```

2. **Create a virtual environment (recommended)**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: .\venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the project root and add:
   ```
   FLASK_APP=app.py
   FLASK_ENV=development
   SECRET_KEY=your-secret-key-here
   ```

## Running the Application

1. **Start the development server**:
   ```bash
   flask run
   ```

2. **Open your browser and navigate to**:
   ```
   http://127.0.0.1:5000/
   ```

## Project Structure

```
eduplanner/
├── app.py                 # Main application file
├── requirements.txt       # Project dependencies
├── static/                # Static files (CSS, JS, images)
│   └── css/
│       └── style.css      # Custom styles
└── templates/             # HTML templates
    ├── base.html          # Base template
    └── index.html         # Main page
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
