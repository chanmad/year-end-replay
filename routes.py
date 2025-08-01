import os
import uuid
import json
from flask import render_template, request, jsonify, session, redirect, url_for, flash, send_file
from werkzeug.utils import secure_filename
from app import app, db
from models import UserSession, ReplayStats
from data_processor import process_youtube_data, process_yelp_data, process_twitter_data, process_reddit_data
import io
import base64
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ALLOWED_EXTENSIONS = {'json', 'csv', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload')
def upload_page():
    return render_template('upload.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            flash('No file selected')
            return redirect(request.url)
        
        file = request.files['file']
        data_type = request.form.get('data_type')
        
        if file.filename == '':
            flash('No file selected')
            return redirect(request.url)
        
        if not data_type or data_type not in ['youtube', 'yelp', 'twitter', 'reddit']:
            flash('Please select a valid data type')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            # Generate session ID
            session_id = str(uuid.uuid4())
            session['session_id'] = session_id
            
            # Read file content
            file_content = file.read().decode('utf-8')
            
            # Parse JSON data
            try:
                data = json.loads(file_content)
            except json.JSONDecodeError:
                flash('Invalid JSON file format')
                return redirect(request.url)
            
            # Process data based on type
            if data_type == 'youtube':
                processed_stats = process_youtube_data(data)
            elif data_type == 'twitter':
                processed_stats = process_twitter_data(data)
            elif data_type == 'reddit':
                processed_stats = process_reddit_data(data)
            else:
                processed_stats = process_yelp_data(data)
            
            # Save to database
            user_session = UserSession(
                session_id=session_id,
                data_type=data_type
            )
            user_session.set_raw_data(data)
            user_session.set_processed_data(processed_stats)
            db.session.add(user_session)
            
            # Save individual stats
            for stat_type, stat_value in processed_stats.items():
                replay_stat = ReplayStats(
                    session_id=session_id,
                    stat_type=stat_type
                )
                replay_stat.set_value(stat_value)
                db.session.add(replay_stat)
            
            db.session.commit()
            
            return redirect(url_for('dashboard'))
        
        flash('Invalid file type. Please upload JSON, CSV, or TXT files.')
        return redirect(request.url)
    
    except Exception as e:
        app.logger.error(f"Error processing upload: {str(e)}")
        flash('An error occurred while processing your file. Please try again.')
        return redirect(request.url)

@app.route('/dashboard')
def dashboard():
    session_id = session.get('session_id')
    if not session_id:
        flash('Please upload your data first')
        return redirect(url_for('upload_page'))
    
    user_session = UserSession.query.filter_by(session_id=session_id).first()
    if not user_session:
        flash('Session not found. Please upload your data again.')
        return redirect(url_for('upload_page'))
    
    stats = user_session.get_processed_data()
    return render_template('dashboard.html', stats=stats, data_type=user_session.data_type)

@app.route('/api/stats')
def get_stats():
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'error': 'No session found'}), 400
    
    user_session = UserSession.query.filter_by(session_id=session_id).first()
    if not user_session:
        return jsonify({'error': 'Session not found'}), 404
    
    return jsonify(user_session.get_processed_data())

@app.route('/share')
def share():
    session_id = session.get('session_id')
    if not session_id:
        flash('Please upload your data first')
        return redirect(url_for('upload_page'))
    
    user_session = UserSession.query.filter_by(session_id=session_id).first()
    if not user_session:
        flash('Session not found. Please upload your data again.')
        return redirect(url_for('upload_page'))
    
    stats = user_session.get_processed_data()
    return render_template('share.html', stats=stats, data_type=user_session.data_type)

@app.route('/generate_image')
def generate_share_image():
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'error': 'No session found'}), 400
    
    user_session = UserSession.query.filter_by(session_id=session_id).first()
    if not user_session:
        return jsonify({'error': 'Session not found'}), 404
    
    stats = user_session.get_processed_data()
    
    # Create share image
    img = Image.new('RGB', (1200, 800), color='#0D1117')
    draw = ImageDraw.Draw(img)
    
    # Try to use a default font
    try:
        title_font = ImageFont.truetype("arial.ttf", 48)
        text_font = ImageFont.truetype("arial.ttf", 32)
    except:
        title_font = ImageFont.load_default()
        text_font = ImageFont.load_default()
    
    # Draw title
    title = f"My {user_session.data_type.title()} Year in Review"
    draw.text((60, 60), title, font=title_font, fill='#FFFFFF')
    
    # Draw key stats
    y_offset = 150
    if 'total_videos_watched' in stats:
        draw.text((60, y_offset), f"Videos Watched: {stats['total_videos_watched']}", 
                 font=text_font, fill='#1DB954')
        y_offset += 60
    
    if 'total_watch_time' in stats:
        draw.text((60, y_offset), f"Total Watch Time: {stats['total_watch_time']} hours", 
                 font=text_font, fill='#1DB954')
        y_offset += 60
    
    if 'top_channel' in stats:
        draw.text((60, y_offset), f"Top Channel: {stats['top_channel']}", 
                 font=text_font, fill='#1DB954')
    
    # Save to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    return send_file(img_bytes, mimetype='image/png', as_attachment=True, 
                     download_name=f'{user_session.data_type}_replay_2024.png')

@app.route('/new_session')
def new_session():
    session.clear()
    return redirect(url_for('index'))

@app.errorhandler(404)
def not_found(error):
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('index.html'), 500

@app.route('/delete-data', methods=['POST'])
def delete_data():
    """Allow users to delete their uploaded data"""
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'success': False, 'message': 'No session found'})
    
    try:
        # Delete user session and related stats
        user_session = UserSession.query.filter_by(session_id=session_id).first()
        if user_session:
            # Delete related stats first
            ReplayStats.query.filter_by(session_id=session_id).delete()
            # Delete user session
            db.session.delete(user_session)
            db.session.commit()
            
            # Clear session
            session.clear()
            
            return jsonify({'success': True, 'message': 'Data deleted successfully'})
        else:
            return jsonify({'success': False, 'message': 'No data found to delete'})
    except Exception as e:
        app.logger.error(f"Error deleting data: {str(e)}")
        return jsonify({'success': False, 'message': 'Error deleting data'})
