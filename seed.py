from app import create_app, db
from app.models import User, Enrollment
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username="trainer1").first():
        trainer = User(
            username="trainer1", 
            password_hash=generate_password_hash("1234567"), 
            role="trainer"
        )
        student = User(
            username="student1", 
            password_hash=generate_password_hash("1234567"), 
            role="student"
        )
        db.session.add_all([trainer, student])
        db.session.commit()
        
        enroll = Enrollment(student_id=student.id, trainer_id=trainer.id)
        db.session.add(enroll)
        db.session.commit()
        print("Database seeded.")