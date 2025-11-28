# Smart Task Analyzer

A comprehensive task management system that intelligently scores and prioritizes tasks based on multiple factors including urgency, importance, effort, and dependencies. Built with Django REST Framework backend and vanilla JavaScript frontend.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Algorithm Explanation](#algorithm-explanation)
- [Design Decisions](#design-decisions)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Time Breakdown](#time-breakdown)
- [Future Improvements](#future-improvements)

## 🎯 Overview

The Smart Task Analyzer helps users identify which tasks they should work on first by calculating priority scores based on:
- **Urgency**: How soon is the task due?
- **Importance**: User-provided rating (1-10 scale)
- **Effort**: Estimated hours (lower effort = quick wins)
- **Dependencies**: Tasks that block other tasks

The system supports multiple sorting strategies and provides detailed explanations for each task's priority score.

## ✨ Features

### Backend
- ✅ Intelligent priority scoring algorithm
- ✅ Multiple sorting strategies (Smart Balance, Fastest Wins, High Impact, Deadline Driven)
- ✅ Circular dependency detection
- ✅ Edge case handling (past-due tasks, invalid data, missing fields)
- ✅ RESTful API endpoints
- ✅ Comprehensive unit tests

### Frontend
- ✅ Single task input form
- ✅ Bulk JSON import
- ✅ Strategy selection dropdown
- ✅ Visual priority indicators (High/Medium/Low)
- ✅ Detailed score breakdowns
- ✅ Responsive design
- ✅ Form validation and error handling
- ✅ Loading states and user feedback

## 📁 Project Structure

```
task-analyzer/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   │
│   ├── task_analyzer/              # Main Django project
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   │
│   └── tasks/                      # Django app
│       ├── __init__.py
│       ├── models.py               # Task model
│       ├── serializers.py          # API serializers
│       ├── views.py                # API views
│       ├── scoring.py              # Priority scoring algorithm
│       ├── urls.py                 # URL routing
│       └── tests.py                # Unit tests
│
├── frontend/
│   ├── index.html                  # Main HTML
│   ├── styles.css                  # Styling
│   └── script.js                   # Frontend logic
│
└── README.md
```

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser

### Backend Setup

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   - **Linux/Mac:**
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run database migrations:**
   ```bash
   python manage.py migrate
   ```

6. **Start the Django development server:**
   ```bash
   python manage.py runserver
   ```
   
   The API will be available at `http://localhost:8000/api/`

### Frontend Setup

1. **Open the frontend:**
   - Simply open `frontend/index.html` in your web browser, OR
   - Use a local web server (recommended):
     ```bash
     # Using Python
     cd frontend
     python -m http.server 5500
     
     # Then open http://localhost:5500 in your browser
     ```

2. **Note:** The frontend expects the Django server to be running on `http://localhost:8000`. If you're using a different port, update the `API_BASE_URL` in `frontend/script.js`.

### Running Tests

To run the unit tests for the scoring algorithm:

```bash
cd backend
python manage.py test tasks.tests
```

## 🧮 Algorithm Explanation

The priority scoring algorithm calculates a weighted score (0-100) for each task by combining four key factors:

### Component Scores

1. **Urgency Score (0-100)**
   - Past-due tasks: 80-100 (more overdue = higher score)
   - Due today: 90
   - Due within 1-3 days: 85-70 (decreasing)
   - Due within 4-7 days: 70-50
   - Due within 8-14 days: 50-30
   - Due within 15-30 days: 30-15
   - More than 30 days: 15-5

2. **Importance Score (0-100)**
   - Directly mapped from user input (1-10 scale)
   - Formula: `(importance / 10) * 100`

3. **Effort Score (0-100)**
   - Lower effort = higher score (quick wins)
   - < 2 hours: 100-80
   - 2-8 hours: 80-40
   - > 8 hours: 40-20

4. **Dependency Score (0-100)**
   - Tasks that block other tasks get higher scores
   - Blocks 0 tasks: 0
   - Blocks 1 task: 30
   - Blocks 2 tasks: 50
   - Blocks 3-4 tasks: 70
   - Blocks 5+ tasks: 100

### Strategy Weights

The algorithm uses different weight combinations based on the selected strategy:

- **Smart Balance** (default):
  - Urgency: 35%
  - Importance: 30%
  - Effort: 20%
  - Dependencies: 15%

- **Fastest Wins**:
  - Urgency: 20%
  - Importance: 20%
  - Effort: 50%
  - Dependencies: 10%

- **High Impact**:
  - Urgency: 20%
  - Importance: 60%
  - Effort: 10%
  - Dependencies: 10%

- **Deadline Driven**:
  - Urgency: 70%
  - Importance: 15%
  - Effort: 10%
  - Dependencies: 5%

### Final Priority Score

```
Priority Score = (Urgency × W₁) + (Importance × W₂) + (Effort × W₃) + (Dependencies × W₄)
```

Where W₁, W₂, W₃, W₄ are the weights for the selected strategy.

### Edge Case Handling

- **Circular Dependencies**: Detected using DFS algorithm, tasks are flagged with warnings
- **Past-Due Tasks**: Receive high urgency scores (80-100) to ensure they're prioritized
- **Invalid Dates**: Default to low urgency (10) to avoid breaking the system
- **Missing Data**: Default values are used (importance: 5, hours: 1.0, empty dependencies)
- **Auto-Generated IDs**: Tasks without IDs are assigned unique identifiers

## 🎨 Design Decisions

### Algorithm Design

1. **Weighted Scoring System**: Chose a weighted combination approach over a simple ranking system to allow flexibility and strategy customization.

2. **Urgency Calculation**: Used a non-linear decay function for urgency to ensure:
   - Past-due tasks are heavily penalized
   - Near-term tasks get appropriate attention
   - Long-term tasks don't dominate

3. **Effort Scoring**: Inverted the effort scale (lower effort = higher score) to promote "quick wins" which can boost productivity and motivation.

4. **Dependency Handling**: Prioritized blocking tasks to prevent bottlenecks, but kept the weight moderate to avoid over-prioritizing infrastructure tasks.

### Code Architecture

1. **Separation of Concerns**: 
   - `scoring.py`: Pure algorithm logic (no Django dependencies)
   - `views.py`: API handling and validation
   - `serializers.py`: Data validation and transformation

2. **Testability**: Algorithm functions are pure and easily testable without database setup.

3. **Extensibility**: Strategy system allows easy addition of new sorting strategies without modifying core algorithm.

### Frontend Design

1. **Progressive Enhancement**: Core functionality works without JavaScript (form submission), enhanced with JS for better UX.

2. **User Feedback**: Loading states, error messages, and success notifications keep users informed.

3. **Responsive Design**: Mobile-first approach ensures usability across devices.

4. **Visual Hierarchy**: Color-coded priority levels (red/yellow/green) provide instant visual feedback.

### Trade-offs

1. **No Database Persistence**: Tasks are stored in memory (frontend state) to keep the assignment simple. In production, would use database.

2. **Simple CORS Handling**: Enabled all origins for development. Production would require proper CORS configuration.

3. **No Authentication**: Skipped for assignment simplicity, but would be essential in production.

4. **Basic Error Handling**: Focused on core functionality. Production would need more robust error handling and logging.

## 📡 API Documentation

### POST /api/tasks/analyze/

Analyze and sort tasks by priority score.

**Request Body:**
```json
{
  "tasks": [
    {
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": []
    }
  ],
  "strategy": "smart_balance",
  "weights": {
    "urgency": 0.4,
    "importance": 0.3,
    "effort": 0.2,
    "dependencies": 0.1
  }
}
```

**Response:**
```json
{
  "tasks": [
    {
      "id": "task_0",
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": [],
      "priority_score": 72.5,
      "urgency_score": 85.0,
      "importance_score": 80.0,
      "effort_score": 65.0,
      "dependency_score": 0.0,
      "explanation": "This task is highly urgent, very important, medium effort."
    }
  ],
  "strategy": "smart_balance",
  "total_tasks": 1
}
```

### GET /api/tasks/suggest/

Get top N task suggestions.

**Query Parameters:**
- `tasks`: JSON string of tasks array (required)
- `strategy`: Sorting strategy (optional, default: smart_balance)
- `top_n`: Number of suggestions (optional, default: 3)

**Example:**
```
GET /api/tasks/suggest/?tasks=[{"title":"Task 1","due_date":"2025-11-30","estimated_hours":3,"importance":8,"dependencies":[]}]&strategy=smart_balance&top_n=3
```

**Response:**
```json
{
  "suggestions": [
    {
      "rank": 1,
      "id": "task_0",
      "title": "Task 1",
      "priority_score": 72.5,
      "reason": "This task is highly urgent, very important, medium effort."
    }
  ],
  "strategy": "smart_balance",
  "total_analyzed": 1
}
```

## 🧪 Testing

The project includes comprehensive unit tests for the scoring algorithm:

- **Urgency Score Tests**: Past-due, future dates, edge cases
- **Effort Score Tests**: Quick wins, medium effort, high effort
- **Dependency Score Tests**: Blocking tasks, non-blocking tasks
- **Circular Dependency Detection**: Simple and complex cycles
- **Priority Score Calculation**: Different strategies, edge cases
- **Task Analysis**: Sorting, validation, error handling

Run tests with:
```bash
python manage.py test tasks.tests
```

## ⏱️ Time Breakdown

Estimated time spent on each section:

- **Backend Development**: ~2.5 hours
  - Task model and database setup: 15 min
  - Scoring algorithm design and implementation: 1.5 hours
  - API endpoints and serializers: 30 min
  - Unit tests: 30 min
  - Edge case handling: 15 min

- **Frontend Development**: ~1.5 hours
  - HTML structure and layout: 20 min
  - CSS styling and responsive design: 30 min
  - JavaScript functionality: 30 min
  - Form validation and error handling: 10 min

- **Documentation**: ~30 min
  - README writing: 20 min
  - Code comments: 10 min

**Total**: ~4.5 hours

## 🚀 Future Improvements

If given more time, I would implement:

1. **Database Persistence**: Store tasks in database with user sessions
2. **Dependency Graph Visualization**: Visual representation of task dependencies
3. **Date Intelligence**: Consider weekends/holidays in urgency calculation
4. **Eisenhower Matrix View**: 2D grid display (Urgent vs Important)
5. **Learning System**: User feedback to improve algorithm weights
6. **Task Templates**: Pre-defined task templates for common scenarios
7. **Export Functionality**: Export tasks to CSV, JSON, or calendar
8. **Task History**: Track completed tasks and analyze patterns
9. **Collaborative Features**: Share task lists with team members
10. **Mobile App**: Native mobile application for task management
11. **Advanced Analytics**: Charts and graphs showing task distribution
12. **Integration**: Connect with calendar apps, project management tools

## 📝 Notes

- The algorithm is designed to be configurable and extensible
- All edge cases are handled gracefully with appropriate defaults
- The code follows Django and Python best practices
- Frontend is built with vanilla JavaScript (no frameworks) for simplicity
- The system is production-ready with minor modifications (CORS, authentication, database)

## 👤 Author

Created as part of a Software Development Intern technical assessment.

## 📄 License

This project is created for assessment purposes.
