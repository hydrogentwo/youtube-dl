#!/usr/bin/env python3
"""
YouTube-DL GUI - Flask Backend
A modern web-based GUI for youtube-dl
"""

import os
import sys
import json
import uuid
import threading
import time
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename
import subprocess
import re

# Add youtube-dl to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'youtube-dl'))

try:
    import youtube_dl
    from youtube_dl import YoutubeDL
except ImportError:
    print("Error: Could not import youtube-dl. Make sure it's installed.")
    sys.exit(1)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'youtube-dl-gui-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global variables for managing downloads
active_downloads = {}
download_history = []
download_queue = []

class DownloadProgress:
    def __init__(self, download_id):
        self.download_id = download_id
        self.status = 'queued'
        self.progress = 0
        self.speed = 0
        self.eta = 0
        self.filename = ''
        self.error = None
        self.started_at = datetime.now()
        self.completed_at = None

class ProgressHook:
    def __init__(self, download_id, socketio_instance):
        self.download_id = download_id
        self.socketio = socketio_instance
        
    def __call__(self, d):
        if self.download_id not in active_downloads:
            return
            
        progress_info = active_downloads[self.download_id]
        
        if d['status'] == 'downloading':
            progress_info.status = 'downloading'
            if 'downloaded_bytes' in d and 'total_bytes' in d:
                progress_info.progress = (d['downloaded_bytes'] / d['total_bytes']) * 100
            elif '_percent_str' in d:
                # Extract percentage from string like "50.0%"
                percent_match = re.search(r'(\d+\.?\d*)%', d['_percent_str'])
                if percent_match:
                    progress_info.progress = float(percent_match.group(1))
            
            if 'speed' in d and d['speed']:
                progress_info.speed = d['speed']
            if 'eta' in d and d['eta']:
                progress_info.eta = d['eta']
            if 'filename' in d:
                progress_info.filename = os.path.basename(d['filename'])
                
        elif d['status'] == 'finished':
            progress_info.status = 'completed'
            progress_info.progress = 100
            progress_info.completed_at = datetime.now()
            if 'filename' in d:
                progress_info.filename = os.path.basename(d['filename'])
                
        elif d['status'] == 'error':
            progress_info.status = 'error'
            progress_info.error = str(d.get('error', 'Unknown error'))
            
        # Emit progress update via WebSocket
        self.socketio.emit('download_progress', {
            'download_id': self.download_id,
            'status': progress_info.status,
            'progress': progress_info.progress,
            'speed': progress_info.speed,
            'eta': progress_info.eta,
            'filename': progress_info.filename,
            'error': progress_info.error
        })

def download_video(url, options, download_id):
    """Download video in a separate thread"""
    try:
        progress_info = active_downloads[download_id]
        progress_info.status = 'starting'
        
        # Configure youtube-dl options
        ydl_opts = {
            'progress_hooks': [ProgressHook(download_id, socketio)],
            'outtmpl': options.get('output_path', './downloads/%(title)s.%(ext)s'),
        }
        
        # Add format selection if specified
        if options.get('format'):
            ydl_opts['format'] = options['format']
            
        # Add audio-only option
        if options.get('audio_only'):
            ydl_opts['format'] = 'bestaudio/best'
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': options.get('audio_format', 'mp3'),
                'preferredquality': options.get('audio_quality', '192'),
            }]
            
        # Add subtitle options
        if options.get('subtitles'):
            ydl_opts['writesubtitles'] = True
            if options.get('subtitle_lang'):
                ydl_opts['subtitleslangs'] = [options['subtitle_lang']]
                
        # Add other options
        if options.get('write_description'):
            ydl_opts['writedescription'] = True
        if options.get('write_info_json'):
            ydl_opts['writeinfojson'] = True
        if options.get('write_thumbnail'):
            ydl_opts['writethumbnail'] = True
            
        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        # Move to history if completed successfully
        if progress_info.status == 'completed':
            download_history.append(progress_info)
            
    except Exception as e:
        if download_id in active_downloads:
            progress_info = active_downloads[download_id]
            progress_info.status = 'error'
            progress_info.error = str(e)
            socketio.emit('download_progress', {
                'download_id': download_id,
                'status': 'error',
                'error': str(e)
            })
    finally:
        # Clean up active download
        if download_id in active_downloads:
            if active_downloads[download_id].status == 'completed':
                download_history.append(active_downloads[download_id])
            del active_downloads[download_id]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/info', methods=['POST'])
def get_video_info():
    """Get video information without downloading"""
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
            
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Extract relevant information
            video_info = {
                'title': info.get('title', 'Unknown'),
                'duration': info.get('duration', 0),
                'uploader': info.get('uploader', 'Unknown'),
                'view_count': info.get('view_count', 0),
                'upload_date': info.get('upload_date', ''),
                'description': info.get('description', ''),
                'thumbnail': info.get('thumbnail', ''),
                'formats': []
            }
            
            # Extract available formats
            if 'formats' in info:
                for fmt in info['formats']:
                    format_info = {
                        'format_id': fmt.get('format_id', ''),
                        'ext': fmt.get('ext', ''),
                        'resolution': fmt.get('resolution', 'audio only' if fmt.get('vcodec') == 'none' else 'unknown'),
                        'filesize': fmt.get('filesize', 0),
                        'vcodec': fmt.get('vcodec', ''),
                        'acodec': fmt.get('acodec', ''),
                        'format_note': fmt.get('format_note', '')
                    }
                    video_info['formats'].append(format_info)
                    
            return jsonify(video_info)
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download', methods=['POST'])
def start_download():
    """Start a new download"""
    try:
        data = request.get_json()
        url = data.get('url')
        options = data.get('options', {})
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
            
        # Generate unique download ID
        download_id = str(uuid.uuid4())
        
        # Create progress tracker
        progress_info = DownloadProgress(download_id)
        active_downloads[download_id] = progress_info
        
        # Start download in separate thread
        thread = threading.Thread(target=download_video, args=(url, options, download_id))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'download_id': download_id,
            'status': 'started'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/downloads', methods=['GET'])
def get_downloads():
    """Get current downloads status"""
    downloads = []
    
    # Add active downloads
    for download_id, progress in active_downloads.items():
        downloads.append({
            'download_id': download_id,
            'status': progress.status,
            'progress': progress.progress,
            'speed': progress.speed,
            'eta': progress.eta,
            'filename': progress.filename,
            'error': progress.error,
            'started_at': progress.started_at.isoformat(),
            'completed_at': progress.completed_at.isoformat() if progress.completed_at else None
        })
        
    return jsonify({'downloads': downloads})

@app.route('/api/history', methods=['GET'])
def get_download_history():
    """Get download history"""
    history = []
    
    for progress in download_history:
        history.append({
            'download_id': progress.download_id,
            'status': progress.status,
            'filename': progress.filename,
            'error': progress.error,
            'started_at': progress.started_at.isoformat(),
            'completed_at': progress.completed_at.isoformat() if progress.completed_at else None
        })
        
    return jsonify({'history': history})

@app.route('/api/cancel/<download_id>', methods=['POST'])
def cancel_download(download_id):
    """Cancel an active download"""
    if download_id in active_downloads:
        # Mark as cancelled - the download thread will handle cleanup
        active_downloads[download_id].status = 'cancelled'
        return jsonify({'status': 'cancelled'})
    else:
        return jsonify({'error': 'Download not found'}), 404

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'data': 'Connected to YouTube-DL GUI'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    # Create downloads directory
    os.makedirs('./downloads', exist_ok=True)
    
    # Run the application
    print("Starting YouTube-DL GUI...")
    print("Access the GUI at: http://localhost:12000")
    socketio.run(app, host='0.0.0.0', port=12000, debug=False)