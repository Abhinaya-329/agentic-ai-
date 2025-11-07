from flask import Flask, render_template, request, jsonify, flash, redirect, url_for, session
import os
import google.generativeai as genai
from datetime import datetime, timedelta
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Configure Google's Generative AI
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
if not GOOGLE_API_KEY:
    raise ValueError("No GOOGLE_API_KEY set in environment variables")

def init_ai():
    try:
        print(f"Initializing AI with API key: {GOOGLE_API_KEY[:5]}...{GOOGLE_API_KEY[-5:] if GOOGLE_API_KEY else ''}")
        
        if not GOOGLE_API_KEY or not GOOGLE_API_KEY.strip():
            raise ValueError("API key is empty or not set")
            
        genai.configure(api_key=GOOGLE_API_KEY)
        
        # Try to initialize with the latest model
        try:
            # List available models for debugging
            print("Attempting to list available models...")
            try:
                models = list(genai.list_models())
                print(f"Found {len(models)} models")
                for m in models:
                    if 'generateContent' in m.supported_generation_methods:
                        print(f"- {m.name}")
            except Exception as e:
                print(f"Warning: Could not list models: {str(e)}")
            
            # Try to initialize with the latest model
            print("Initializing model...")
            
            # Try different model names that might work
            model_names = [
                'gemini-1.5-pro',
                'gemini-1.5-flash',
                'gemini-pro',
                'gemini-1.0-pro',
                'models/text-bison-001'
            ]
            
            for model_name in model_names:
                try:
                    print(f"Trying model: {model_name}")
                    model = genai.GenerativeModel(model_name)
                    # Test with a simple prompt
                    response = model.generate_content("Test connection")
                    print(f"Successfully initialized model: {model_name}")
                    return model
                except Exception as e:
                    print(f"Failed to initialize {model_name}: {str(e)}")
                    continue
                    
            # If we get here, no models worked
            raise Exception("Could not initialize any AI models. Using mock model instead.")
            
        except Exception as e:
            print(f"Error initializing model: {str(e)}")
            print("Falling back to mock model")
            
        # Fallback to a simple mock model if API fails
        class MockModel:
            def __init__(self):
                self.mock = True
                
            def generate_content(self, prompt):
                print(f"[MOCK] Generating content for prompt: {prompt[:100]}...")
                
                # Extract available time from prompt if possible
                time_match = re.search(r'Available Time: (\d+)', prompt)
                available_time = int(time_match.group(1)) if time_match else 60
                
                # Create a more dynamic response based on the prompt
                if 'study plan' in prompt.lower() or 'plan my session' in prompt.lower():
                    study_blocks = []
                    time_remaining = available_time
                    
                    # Add study blocks based on available time
                    if time_remaining >= 30:
                        study_blocks.append({
                            'activity': 'Focused Study',
                            'duration': min(30, time_remaining - 5 if time_remaining > 35 else time_remaining),
                            'details': [
                                'Focus on one subject at a time',
                                'Use active recall techniques',
                                'Minimize distractions'
                            ]
                        })
                        time_remaining -= study_blocks[-1]['duration']
                        
                        if time_remaining >= 5:
                            study_blocks.append({
                                'activity': 'Short Break',
                                'duration': 5,
                                'details': [
                                    'Stand up and stretch',
                                    'Drink water',
                                    'Rest your eyes'
                                ]
                            })
                            time_remaining -= 5
                    
                    # Add more study blocks if time allows
                    while time_remaining >= 20:
                        study_blocks.append({
                            'activity': 'Practice Problems',
                            'duration': min(25, time_remaining - 5 if time_remaining > 30 else time_remaining),
                            'details': [
                                'Work through practice questions',
                                'Review mistakes carefully',
                                'Understand the concepts behind each solution'
                            ]
                        })
                        time_remaining -= study_blocks[-1]['duration']
                        
                        if time_remaining >= 5:
                            study_blocks.append({
                                'activity': 'Short Break',
                                'duration': 5,
                                'details': [
                                    'Stand up and stretch',
                                    'Drink water',
                                    'Rest your eyes'
                                ]
                            })
                            time_remaining -= 5
                    
                    # Format the response
                    response_lines = [
                        f"# Study Plan for {available_time} minutes\n",
                        "Here's a suggested study plan based on your available time:\n"
                    ]
                    
                    for i, block in enumerate(study_blocks, 1):
                        response_lines.append(f"{i}. {block['activity']} ({block['duration']} minutes)")
                        for detail in block['details']:
                            response_lines.append(f"   - {detail}")
                        response_lines.append("")
                    
                    response_lines.extend([
                        "\nAdditional Tips:",
                        "- Take notes by hand to improve retention",
                        "- Use the Pomodoro technique (25 min work, 5 min break)",
                        "- Stay hydrated and take care of your posture",
                        "- Review your notes at the end of each session"
                    ])
                    
                    mock_response = "\n".join(response_lines)
                else:
                    # Generic response for other types of prompts
                    mock_response = """
                    I'm currently in mock mode, but here's some helpful study advice:
                    
                    1. Break your study sessions into 25-30 minute chunks with 5-minute breaks
                    2. Use active recall by testing yourself on the material
                    3. Space out your study sessions over time
                    4. Teach the material to someone else
                    5. Get enough sleep to consolidate your learning
                    
                    The AI service will provide more personalized recommendations when available.
                    """
                
                # Create a response object that matches the expected format
                response_obj = type('obj', (object,), {
                    'text': mock_response,
                    'candidates': [type('obj', (object,), {
                        'content': type('obj', (object,), {
                            'parts': [type('obj', (object,), {
                                'text': mock_response
                            })()]
                        })
                    })]
                })()
                
                return response_obj
                
        print("Using mock model")
        return MockModel()
        
    except Exception as e:
        error_msg = f"Error initializing Google Generative AI: {str(e)}"
        print(error_msg)
        
        # Fallback to a simple mock model if API fails
        class MockModel:
            def __init__(self):
                self.mock = True
                
            def generate_content(self, prompt):
                print(f"[MOCK] Generating content for prompt: {prompt[:100]}...")
                mock_response = """
                Here are some mock AI suggestions since the AI service is unavailable:
                - Review your notes for 30 minutes
                - Take a 5-minute break every 25 minutes
                - Create flashcards for key concepts
                - Practice with sample questions
                - Teach the material to someone else
                """
                return type('obj', (object,), {
                    'text': mock_response,
                    'candidates': [type('obj', (object,), {
                        'content': type('obj', (object,), {
                            'parts': [type('obj', (object,), {
                                'text': mock_response
                            })()]
                        })
                    })]
                })()
                
        print("Falling back to mock model")
        return MockModel()

model = init_ai()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', os.urandom(24))
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=1)  # Session expires in 1 day

# In-memory storage (replace with a database in production)
tasks = []

# Add some sample tasks for demonstration
if not tasks:
    tasks = [
        {
            'id': 1,
            'title': 'Complete Math assignment',
            'due_date': (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%dT%H:%M'),
            'priority': 'high',
            'completed': False,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            'id': 2,
            'title': 'Read Chapter 5 of History',
            'due_date': (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M'),
            'priority': 'medium',
            'completed': False,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    ]

def get_ai_suggestions():
    """Get AI-powered study suggestions based on current tasks."""
    if not tasks:
        return ["No tasks available for suggestions. Add some tasks to get personalized study tips!"]
        
    try:
        # Prepare task list for the AI
        task_list = "\n".join([f"- {task['title']} (Priority: {task['priority']}, Due: {task['due_date']})" 
                              for task in tasks if not task.get('completed', False)])
        
        prompt = f"""Based on the following tasks, provide 3-5 study suggestions or tips:
        
        {task_list}
        
        Provide the suggestions in a clear, bullet-point format. Keep each suggestion concise and actionable.
        """
        
        response = model.generate_content(prompt)
        
        # Handle different response formats from the API
        if hasattr(response, 'text'):
            suggestions = response.text
        elif hasattr(response, 'result'):
            suggestions = response.result
        elif hasattr(response, 'candidates') and response.candidates:
            suggestions = response.candidates[0].content.parts[0].text
        else:
            suggestions = "AI suggestions are currently unavailable. Please check your API key and connection."
        
        # Ensure we return a list of suggestions
        if isinstance(suggestions, str):
            # Split by newlines and filter out empty lines
            suggestions = [s.strip() for s in suggestions.split('\n') if s.strip()]
            
            # If we got a single string with bullet points, split them
            if len(suggestions) == 1 and ('•' in suggestions[0] or '-' in suggestions[0]):
                split_char = '•' if '•' in suggestions[0] else '-'
                suggestions = [s.strip() for s in suggestions[0].split(split_char) if s.strip()]
        
        # Ensure we have at least one suggestion
        if not suggestions:
            suggestions = ["No specific suggestions available. Try adding more details to your tasks."]
            
        return suggestions[:5]  # Return max 5 suggestions
        
    except Exception as e:
        print(f"Error getting AI suggestions: {e}")
        return [
            "AI suggestions are currently unavailable.",
            "Please check your internet connection and API key.",
            "You can continue using the app without AI features."
        ]

@app.route('/')
def index():
    suggestions = get_ai_suggestions()
    return render_template('index.html', 
                         tasks=tasks,
                         suggestions=suggestions,
                         has_ai=model is not None)

@app.route('/add_task', methods=['POST'])
def add_task():
    print("Add task endpoint called")  # Debug log
    if request.method == 'POST':
        try:
            # Get form data
            data = request.get_json() if request.is_json else request.form
            print(f"Received data: {data}")  # Debug log
            
            title = data.get('title')
            due_date = data.get('due_date')
            priority = data.get('priority', 'medium')
            duration = int(data.get('duration', 60))  # Default to 60 minutes if not provided
            
            if not title or not due_date:
                print("Missing required fields")  # Debug log
                return jsonify({'success': False, 'error': 'Title and due date are required'}), 400
            
            # Create new task with additional fields
            new_task = {
                'id': len(tasks) + 1,
                'title': title,
                'due_date': due_date,
                'priority': priority,
                'duration': duration,  # Duration in minutes
                'completed': False,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            print(f"Adding new task: {new_task}")  # Debug log
            tasks.append(new_task)
            
            # Generate a suggested timetable
            timetable = generate_timetable()
            
            return jsonify({
                'success': True, 
                'task': new_task,
                'total_tasks': len(tasks),
                'suggested_timetable': timetable
            })
            
        except Exception as e:
            print(f"Error adding task: {e}", exc_info=True)
            return jsonify({
                'success': False, 
                'error': str(e),
                'form_data': dict(request.form) if request.form else {},
                'json_data': request.get_json(silent=True) or {}
            }), 400

@app.route('/complete_task/<int:task_id>', methods=['POST'])
def complete_task(task_id):
    for task in tasks:
        if task['id'] == task_id:
            task['completed'] = not task['completed']
            return jsonify({'success': True, 'completed': task['completed']})
    return jsonify({'success': False, 'error': 'Task not found'}), 404

@app.route('/delete_task/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    global tasks
    initial_length = len(tasks)
    tasks = [task for task in tasks if task['id'] != task_id]
    if len(tasks) < initial_length:
        return jsonify({'success': True})
    return jsonify({'success': False, 'error': 'Task not found'}), 404

# Feature 1: Smart Task Prioritization
@app.route('/prioritize_tasks', methods=['POST'])
def prioritize_tasks():
    if not model:
        return jsonify({'error': 'AI model not available'}), 503
    
    try:
        # Get all incomplete tasks
        incomplete_tasks = [t for t in tasks if not t['completed']]
        
        if not incomplete_tasks:
            return jsonify({'suggestion': 'No pending tasks to prioritize!'})
        
        # Format tasks for the AI
        tasks_text = '\n'.join([
            f"- {t['title']} (Due: {t['due_date']}, Current Priority: {t['priority']})"
            for t in incomplete_tasks
        ])
        
        prompt = f"""Analyze the following academic tasks and suggest the optimal priority order 
        based on due dates, estimated effort, and importance. Consider:
        1. Closest deadlines first
        2. Task complexity and estimated time
        3. Subject difficulty
        4. Current priority levels
        
        Tasks:
        {tasks_text}
        
        Current time: {datetime.now().strftime('%Y-%m-%d %H:%M')}
        
        Return a JSON array with task titles in order of priority (highest first).
        Format: {{"tasks": ["task1", "task2", ...]}}"""
        
        try:
            response = model.generate_content(prompt)
            
            # Handle different response formats
            if hasattr(response, 'text'):
                response_text = response.text
            elif hasattr(response, 'result') and hasattr(response.result, 'text'):
                response_text = response.result.text
            elif hasattr(response, 'candidates') and response.candidates and hasattr(response.candidates[0], 'content'):
                response_text = response.candidates[0].content.parts[0].text
            elif hasattr(response, 'candidates') and response.candidates and hasattr(response.candidates[0], 'parts'):
                response_text = response.candidates[0].parts[0].text
            else:
                response_text = str(response)
            
            # Try to extract JSON from the response
            try:
                # Look for JSON in the response
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    priority_list = json.loads(json_match.group(0))
                else:
                    # If no JSON found, try to parse the entire response
                    priority_list = json.loads(response_text)
                
                # Ensure we have the expected format
                if isinstance(priority_list, dict):
                    tasks = priority_list.get('tasks', [])
                elif isinstance(priority_list, list):
                    tasks = priority_list
                else:
                    raise ValueError("Unexpected response format")
                
                return jsonify({
                    'success': True,
                    'priorities': tasks
                })
                
            except (json.JSONDecodeError, ValueError) as e:
                print(f"Failed to parse AI response: {str(e)}\nResponse: {response_text}")
                # Fallback to a simple priority based on due date and current priority
                sorted_tasks = sorted(
                    incomplete_tasks,
                    key=lambda x: (x['due_date'], x['priority'])
                )
                
                return jsonify({
                    'success': True,
                    'priorities': [task['title'] for task in sorted_tasks],
                    'message': 'Using fallback prioritization based on due date and priority',
                    'warning': 'AI response format was unexpected'
                })
                
        except Exception as e:
            print(f"Error in prioritize_tasks: {str(e)}")
            # Fallback to a simple priority based on due date and current priority
            sorted_tasks = sorted(
                incomplete_tasks,
                key=lambda x: (x['due_date'], x['priority'])
            )
            
            return jsonify({
                'success': True,
                'priorities': [task['title'] for task in sorted_tasks],
                'message': 'Using fallback prioritization due to an error',
                'error': str(e)
            })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Feature 2: Study Session Planner
@app.route('/plan_study_session', methods=['POST'])
def plan_study_session():
    if not model:
        return jsonify({'error': 'AI model not available'}), 503
        
    try:
        data = request.json
        available_time = int(data.get('available_time', 60))  # in minutes
        
        # Get all incomplete tasks
        incomplete_tasks = [t for t in tasks if not t['completed']]
        
        if not incomplete_tasks:
            return jsonify({'suggestion': 'No pending tasks to plan!'})
            
        # Format tasks for the AI
        tasks_text = '\n'.join([
            f"- {t['title']} (Due: {t['due_date']}, Priority: {t['priority']})"
            for t in incomplete_tasks
        ])
        
        prompt = f"""Plan an effective study session based on the following information:
        
        Available Time: {available_time} minutes
        Current Time: {datetime.now().strftime('%Y-%m-%d %H:%M')}
        
        Tasks to Consider:
        {tasks_text}
        
        Create a detailed study plan that includes:
        1. Recommended tasks to focus on (considering due dates and priorities)
        2. Time allocation for each task
        3. Suggested breaks (5-10 minutes every 25-30 minutes)
        4. Study techniques based on task types (e.g., active recall for memorization, practice problems for math)
        
        Format the response in clear, actionable steps."""
        
        try:
            response = model.generate_content(prompt)
            
            # Handle different response formats
            if hasattr(response, 'text'):
                plan_text = response.text
            elif hasattr(response, 'result') and hasattr(response.result, 'text'):
                plan_text = response.result.text
            elif hasattr(response, 'candidates') and response.candidates and hasattr(response.candidates[0], 'content'):
                plan_text = response.candidates[0].content.parts[0].text
            elif hasattr(response, 'candidates') and response.candidates and hasattr(response.candidates[0], 'parts'):
                plan_text = response.candidates[0].parts[0].text
            else:
                plan_text = str(response)
                
            # If we got an empty or invalid response, use a fallback
            if not plan_text or len(plan_text.strip()) < 10:  # Arbitrary small length to detect empty responses
                raise ValueError("Empty or invalid response from model")
                
        except Exception as e:
            print(f"Error generating content: {str(e)}")
            # Fallback to a default response
            plan_text = """
            I'm having trouble generating a study plan right now. Here's a simple plan to get you started:
            
            1. Review your notes (20 minutes)
            2. Work on practice problems (25 minutes)
            3. Take a 5-minute break
            4. Review difficult concepts (20 minutes)
            5. Test yourself (10 minutes)
            
            Remember to take breaks and stay hydrated!
            """
        
        # Store the study plan in session
        session['last_study_plan'] = {
            'plan': plan_text,
            'generated_at': datetime.now().isoformat(),
            'tasks_considered': len(incomplete_tasks),
            'available_time': available_time
        }
        
        return jsonify({
            'success': True,
            'study_plan': plan_text,
            'tasks_considered': len(incomplete_tasks)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Endpoint to get the last generated study plan
@app.route('/get_study_plan', methods=['GET'])
def get_study_plan():
    return jsonify({
        'success': True,
        'study_plan': session.get('last_study_plan')
    })

def generate_timetable():
    """Generate a suggested timetable based on current tasks and available time."""
    try:
        # Get all incomplete tasks
        incomplete_tasks = [t for t in tasks if not t['completed']]
        
        if not incomplete_tasks:
            return []
        
        # Sort tasks by due date and priority
        sorted_tasks = sorted(
            incomplete_tasks,
            key=lambda x: (
                datetime.strptime(x['due_date'], '%Y-%m-%d').date() if 'due_date' in x and x['due_date'] else datetime.max.date(),
                {'high': 0, 'medium': 1, 'low': 2}.get(x.get('priority', 'medium').lower(), 1)
            )
        )
        
        # Generate timetable (morning, afternoon, evening slots for next 7 days)
        days = 7
        timetable = {}
        current_date = datetime.now().date()
        
        for day in range(days):
            date = current_date + timedelta(days=day)
            date_str = date.strftime('%Y-%m-%d')
            
            # Only schedule tasks that are due on or after this date
            day_tasks = [
                t for t in sorted_tasks 
                if not t.get('scheduled', False) and 
                ('due_date' not in t or not t['due_date'] or 
                 datetime.strptime(t['due_date'], '%Y-%m-%d').date() >= date)
            ][:3]  # Max 3 tasks per day
            
            if not day_tasks:
                continue
                
            # Mark tasks as scheduled
            for task in day_tasks:
                task['scheduled'] = True
            
            # Create time slots
            time_slots = [
                {'time': 'Morning (9:00 AM - 12:00 PM)', 'task': None},
                {'time': 'Afternoon (1:00 PM - 5:00 PM)', 'task': None},
                {'time': 'Evening (6:00 PM - 9:00 PM)', 'task': None}
            ]
            
            # Distribute tasks across time slots
            for i, task in enumerate(day_tasks):
                if i < len(time_slots):
                    time_slots[i]['task'] = {
                        'title': task['title'],
                        'duration': f"{task.get('duration', 60)} minutes",
                        'priority': task['priority']
                    }
            
            # Add to timetable
            timetable[date_str] = {
                'day_name': date.strftime('%A'),
                'slots': time_slots
            }
        
        return timetable
        
    except Exception as e:
        print(f"Error generating timetable: {str(e)}")
        return {}

@app.route('/generate_timetable', methods=['GET'])
def get_timetable():
    timetable = generate_timetable()
    return jsonify({
        'success': True,
        'timetable': timetable
    })

# Error handler for 500 errors
@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'message': str(error)
    }), 500

# Health check endpoint
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'ai_connected': model is not None,
        'tasks_count': len(tasks),
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
