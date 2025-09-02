#!/usr/bin/env python3
"""
YouTube-DL GUI Launcher
"""

import os
import sys
import subprocess

def install_requirements():
    """Install required packages"""
    print("Installing requirements...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("Requirements installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Failed to install requirements: {e}")
        return False
    return True

def main():
    print("=" * 50)
    print("YouTube-DL GUI")
    print("=" * 50)
    
    # Check if requirements are installed
    try:
        import flask
        import flask_socketio
    except ImportError:
        print("Missing dependencies. Installing...")
        if not install_requirements():
            sys.exit(1)
    
    # Import and run the app
    from app import app, socketio
    
    print("\nStarting YouTube-DL GUI...")
    print("Access the GUI at: http://localhost:12000")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        socketio.run(app, host='0.0.0.0', port=12000, debug=False)
    except KeyboardInterrupt:
        print("\nShutting down YouTube-DL GUI...")
    except Exception as e:
        print(f"Error starting server: {e}")

if __name__ == '__main__':
    main()