from app import db
from datetime import datetime
import json

class UserSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(128), unique=True, nullable=False)
    data_type = db.Column(db.String(50), nullable=False)  # 'youtube' or 'yelp'
    raw_data = db.Column(db.Text)  # JSON string of uploaded data
    processed_data = db.Column(db.Text)  # JSON string of processed statistics
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_raw_data(self, data):
        self.raw_data = json.dumps(data)
    
    def get_raw_data(self):
        return json.loads(self.raw_data) if self.raw_data else {}
    
    def set_processed_data(self, data):
        self.processed_data = json.dumps(data)
    
    def get_processed_data(self):
        return json.loads(self.processed_data) if self.processed_data else {}

class ReplayStats(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(128), db.ForeignKey('user_session.session_id'), nullable=False)
    stat_type = db.Column(db.String(100), nullable=False)  # e.g., 'top_video', 'most_active_month'
    stat_value = db.Column(db.Text)  # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    session = db.relationship('UserSession', backref=db.backref('stats', lazy=True))
    
    def set_value(self, value):
        self.stat_value = json.dumps(value)
    
    def get_value(self):
        return json.loads(self.stat_value) if self.stat_value else {}
