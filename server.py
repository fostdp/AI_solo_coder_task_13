from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__, static_folder='static')
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///game.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class GameRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    player_name = db.Column(db.String(50), default='匿名玩家')
    score = db.Column(db.Integer, nullable=False)
    correct_count = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    accuracy = db.Column(db.Float, nullable=False)
    time_spent = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'player_name': self.player_name,
            'score': self.score,
            'correct_count': self.correct_count,
            'total_questions': self.total_questions,
            'accuracy': round(self.accuracy, 2),
            'time_spent': self.time_spent,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/records', methods=['POST'])
def save_record():
    data = request.get_json()
    
    if not data or 'score' not in data or 'correct_count' not in data or 'total_questions' not in data:
        return jsonify({'error': '缺少必要参数'}), 400
    
    accuracy = (data['correct_count'] / data['total_questions']) * 100 if data['total_questions'] > 0 else 0
    
    record = GameRecord(
        player_name=data.get('player_name', '匿名玩家'),
        score=data['score'],
        correct_count=data['correct_count'],
        total_questions=data['total_questions'],
        accuracy=accuracy,
        time_spent=data.get('time_spent', 0)
    )
    
    db.session.add(record)
    db.session.commit()
    
    return jsonify({'message': '保存成功', 'record': record.to_dict()}), 201

@app.route('/api/leaderboard/score', methods=['GET'])
def get_leaderboard_by_score():
    limit = request.args.get('limit', 10, type=int)
    records = GameRecord.query.order_by(GameRecord.score.desc()).limit(limit).all()
    return jsonify([r.to_dict() for r in records])

@app.route('/api/leaderboard/accuracy', methods=['GET'])
def get_leaderboard_by_accuracy():
    limit = request.args.get('limit', 10, type=int)
    records = GameRecord.query.order_by(GameRecord.accuracy.desc()).limit(limit).all()
    return jsonify([r.to_dict() for r in records])

if __name__ == '__main__':
    app.run(debug=True, port=5000)
