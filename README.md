# Task Manager

A command-line task manager written in Python.

## Features
- Add tasks with an optional due date
- List, complete, edit, and delete tasks
- Tasks are saved in a JSON file

## How to run
1. Install Python 3
2. Run: `python task_manager.py`

## What I learned
- Working with JSON files
- Error handling with try/except
- Organizing code into functions
## Web version
1. Install the dependencies: `pip install -r requirements.txt`
2. Start the app: `python app.py`
3. Open `http://127.0.0.1:5000` in your browser (works only on your own computer while the app is running)

![Screenshot of the web version](screenshot-web.png)
## Run the tests
1. `pip install -r requirements-dev.txt`
2. `python -m pytest`