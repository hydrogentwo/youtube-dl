# YouTube-DL GUI

A modern, web-based graphical user interface for youtube-dl, making video downloads simple and intuitive.

## Features

- **Easy-to-use web interface** - Clean, modern design that works on desktop and mobile
- **Real-time download progress** - Live updates with progress bars, speed, and ETA
- **Video information preview** - Get video details before downloading
- **Format selection** - Choose video quality and format
- **Audio-only downloads** - Extract audio in various formats (MP3, M4A, WAV, FLAC)
- **Subtitle support** - Download subtitles along with videos
- **Download management** - Track active downloads and view history
- **Batch processing** - Queue multiple downloads
- **Advanced options** - Access to youtube-dl's powerful features

## Screenshots

The GUI provides:
- URL input with instant video information
- Format and quality selection
- Download progress tracking
- History management
- Mobile-responsive design

## Installation

### Prerequisites

- Python 3.6 or higher
- youtube-dl (included in this repository)

### Quick Start

1. Navigate to the GUI directory:
   ```bash
   cd youtube-dl-gui
   ```

2. Run the application:
   ```bash
   python run.py
   ```

3. Open your web browser and go to:
   ```
   http://localhost:12000
   ```

The application will automatically install required dependencies on first run.

### Manual Installation

If you prefer to install dependencies manually:

```bash
pip install -r requirements.txt
python app.py
```

## Usage

1. **Enter a video URL** - Paste any supported video URL (YouTube, Vimeo, etc.)
2. **Get video info** - Click "Get Info" to preview video details and available formats
3. **Configure options** - Select quality, format, and additional options
4. **Start download** - Click "Start Download" to begin
5. **Monitor progress** - Watch real-time progress in the Active Downloads tab
6. **View history** - Check completed downloads in the History tab

## Supported Sites

This GUI supports all sites that youtube-dl supports, including:

- YouTube
- Vimeo
- Facebook
- Twitter
- Instagram
- TikTok
- And 1000+ more sites

## Configuration Options

### Video Options
- **Quality Selection**: Choose from available video qualities
- **Format Selection**: Select specific video/audio formats
- **Output Path**: Customize download location and filename pattern

### Audio Options
- **Audio-only Mode**: Extract audio without video
- **Audio Format**: Choose MP3, M4A, WAV, or FLAC
- **Audio Quality**: Set bitrate for audio extraction

### Additional Options
- **Subtitles**: Download subtitle files
- **Thumbnails**: Save video thumbnails
- **Metadata**: Save video information and descriptions

## API Endpoints

The GUI provides a REST API for programmatic access:

- `POST /api/info` - Get video information
- `POST /api/download` - Start a download
- `GET /api/downloads` - Get active downloads
- `GET /api/history` - Get download history
- `POST /api/cancel/<id>` - Cancel a download

## WebSocket Events

Real-time updates are provided via WebSocket:

- `download_progress` - Download progress updates
- `connected` - Connection confirmation

## File Structure

```
youtube-dl-gui/
├── app.py              # Main Flask application
├── run.py              # Launcher script
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html     # Web interface
├── downloads/         # Default download directory
└── README.md          # This file
```

## Troubleshooting

### Common Issues

1. **Port already in use**: Change the port in `app.py` or `run.py`
2. **Permission errors**: Ensure write permissions for the downloads directory
3. **Missing dependencies**: Run `pip install -r requirements.txt`
4. **youtube-dl errors**: Update youtube-dl to the latest version

### Logs

Check the console output for detailed error messages and download progress.

## Development

### Running in Development Mode

```bash
export FLASK_ENV=development
python app.py
```

### Adding Features

The application is built with:
- **Backend**: Flask + Flask-SocketIO
- **Frontend**: Vanilla JavaScript + HTML/CSS
- **Real-time**: WebSocket communication

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is released under the same license as youtube-dl (Public Domain).

## Acknowledgments

- Built on top of the excellent [youtube-dl](https://github.com/ytdl-org/youtube-dl) project
- Uses Flask for the web framework
- Socket.IO for real-time communication

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review youtube-dl documentation
3. Open an issue on the repository

---

**Note**: This GUI is a wrapper around youtube-dl. All download capabilities and site support come from the underlying youtube-dl library.