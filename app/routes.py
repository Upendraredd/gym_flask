from datetime import datetime, timezone, date
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from .models import db, User, Enrollment, WorkoutSession

gym_bp = Blueprint('gym', __name__)

def _utc_now_naive():
    return datetime.now(timezone.utc).replace(tzinfo=None)

@gym_bp.route('/', methods=['GET'])
def index():
    """
    Gym API Index
    ---
    responses:
      200:
        description: Returns API running status.
    """
    return jsonify({
        "message": "Gym API is running",
        "documentation": "/docs",
    }), 200

@gym_bp.route('/registered-members', methods=['GET'])
def get_registered_members():
    """
    Retrieve all registered users and their IDs
    ---
    responses:
      200:
        description: List of registered members returned successfully.
    """
    users = User.query.all()
    member_list = [{"user_id": user.id, "username": user.username, "role": user.role} for user in users]
    return jsonify({"registered_members": member_list}), 200

@gym_bp.route('/register', methods=['POST'])
def register_user():
    """
    Register a new student or trainer account
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
            password:
              type: string
            role:
              type: string
    responses:
      201:
        description: User registered successfully.
    """
    data = request.get_json(silent=True) or {}
    if not all(k in data for k in ('username', 'password', 'role')):
        return jsonify({"message": "Username, password, and role are required"}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({"message": "User already exists"}), 400
    
    new_user = User(
        username=data['username'],
        password_hash=generate_password_hash(data['password']),
        role=data['role']
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({
        "message": f"User registered successfully. Assigned ID: {new_user.id}",
        "user_id": new_user.id
    }), 201

@gym_bp.route('/enroll', methods=['POST'])
def enroll_trainer():
    """
    Assign a trainer to a student using names
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            student_name:
              type: string
            trainer_name:
              type: string
    responses:
      200:
        description: Enrollment successful.
    """
    data = request.get_json(silent=True) or {}
    student_name = data.get('student_name')
    trainer_name = data.get('trainer_name')
    
    if not student_name or not trainer_name:
        return jsonify({"message": "Student name and trainer name are required."}), 400

    student = User.query.filter_by(username=student_name, role='student').first()
    trainer = User.query.filter_by(username=trainer_name, role='trainer').first()
    
    if not student or not trainer:
        return jsonify({"message": "Invalid student or trainer username"}), 400
        
    existing = Enrollment.query.filter_by(student_id=student.id).first()
    if existing:
        existing.trainer_id = trainer.id
    else:
        new_enroll = Enrollment(student_id=student.id, trainer_id=trainer.id)
        db.session.add(new_enroll)
        
    db.session.commit()
    return jsonify({"message": "Enrollment successful"}), 200

@gym_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticate a user and start a workout session
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
            password:
              type: string
    responses:
      200:
        description: Login successful.
    """
    data = request.get_json(silent=True) or {}
    username = data.get('username')
    password = data.get('password')
    
    user = User.query.filter_by(username=username).first()
    if not user or not password or not check_password_hash(user.password_hash, password):
        return jsonify({"message": "Invalid credentials."}), 401
    
    new_session = WorkoutSession(student_id=user.id)
    db.session.add(new_session)
    db.session.commit()
        
    return jsonify({
        "message": f"Welcome {user.role}",
        "user_id": user.id,
        "session_id": new_session.id
    }), 200

@gym_bp.route('/logout', methods=['POST'])
def logout():
    """
    Close active workout session using credentials
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
            password:
              type: string
    responses:
      200:
        description: Logged out successfully.
    """
    data = request.get_json(silent=True) or {}
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({"message": "Username and password are required."}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"message": "Invalid credentials."}), 401
        
    active_session = WorkoutSession.query.filter_by(
        student_id=user.id, 
        logout_time=None
    ).first()
    
    if not active_session:
        return jsonify({"message": "No active session found to close."}), 400
        
    logout_time = _utc_now_naive()
    duration = max(0.0, (logout_time - active_session.login_time).total_seconds() / 3600.0)
    
    active_session.logout_time = logout_time
    active_session.duration_hours = duration
    
    enrollment = Enrollment.query.filter_by(student_id=user.id).first()
    if enrollment:
        enrollment.cumulative_hours = (enrollment.cumulative_hours or 0.0) + duration
        
    db.session.commit()
    return jsonify({
        "message": "Logged out successfully", 
        "duration_hours": duration,
        "duration": duration
    }), 200

@gym_bp.route('/today-logins', methods=['GET'])
def get_today_logins():
    """
    Get list of students who logged in today
    ---
    responses:
      200:
        description: List of students who logged in today.
    """
    today = date.today()
    logins_today = WorkoutSession.query.filter(
        db.func.date(WorkoutSession.login_time) == today
    ).all()
    
    user_list = []
    for session in logins_today:
        student = User.query.get(session.student_id)
        if student:
            user_list.append({
                "user_id": student.id,
                "username": student.username,
                "session_id": session.id,
                "login_time": session.login_time.isoformat()
            })
            
    return jsonify({"today_logins": user_list}), 200

@gym_bp.route('/currently-login', methods=['GET'])
def get_currently_login():
    """
    Get list of students currently checked in
    ---
    responses:
      200:
        description: List of currently checked in students.
    """
    active_sessions = WorkoutSession.query.filter_by(logout_time=None).all()
    
    active_users = []
    for session in active_sessions:
        student = User.query.get(session.student_id)
        if student:
            active_users.append({
                "user_id": student.id,
                "username": student.username,
                "session_id": session.id,
                "login_time": session.login_time.isoformat()
            })
            
    return jsonify({"currently_login": active_users}), 200