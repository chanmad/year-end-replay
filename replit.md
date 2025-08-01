# Year-End Replay - Digital Data Visualization Platform

## Overview

Year-End Replay is a Flask-based web application that creates Spotify Wrapped-style visualizations for digital platform data. Users can upload their data exports from YouTube, Yelp, Twitter/X, or Reddit to generate beautiful, interactive dashboards showing their digital activity patterns throughout 2024. The application processes data exports to create personalized year-end summaries with charts, statistics, and shareable visual cards. Features include privacy-focused data handling with user-controlled data deletion.

## User Preferences

Preferred communication style: Simple, everyday language.
Design preferences: Apple-inspired aesthetic with clean, minimalist design over Spotify's bold style. Prefers dual theme support (light/dark mode) for better user experience and accessibility.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templating with modular base template inheritance
- **UI Framework**: Bootstrap 5 for responsive design with custom CSS theming
- **JavaScript Libraries**: Chart.js for data visualizations, custom animation utilities
- **Design System**: Dark theme with Spotify-inspired color scheme and gradient backgrounds
- **Responsive Design**: Mobile-first approach with adaptive layouts

### Backend Architecture
- **Framework**: Flask web framework with blueprints pattern
- **Database**: SQLAlchemy ORM with configurable database backends (SQLite default, PostgreSQL support)
- **Session Management**: Flask sessions with UUID-based user identification
- **File Processing**: JSON/CSV data parser with platform-specific handlers
- **Data Models**: Separation of raw uploaded data and processed statistics

### Data Processing Pipeline
- **Upload Handler**: Secure file validation and temporary storage
- **Data Processors**: Platform-specific parsers for YouTube, Yelp, Twitter, and Reddit data formats
- **Statistics Engine**: Aggregation and calculation of year-end metrics
- **Visualization Generator**: Chart data preparation and image generation for sharing
- **Future Platforms**: Instagram and TikTok planned for next phase (requires ZIP file processing)

### Database Schema
- **UserSession**: Stores session metadata, data type, and processed results
- **ReplayStats**: Granular statistics storage with JSON serialization
- **Relationships**: Foreign key linking between sessions and individual statistics

### Authentication & Security
- **Session-based**: No user accounts, temporary UUID-based sessions
- **File Security**: Whitelist validation for uploaded file types
- **Data Privacy**: Temporary data storage with session cleanup capability

## External Dependencies

### Core Framework Dependencies
- **Flask**: Web framework and routing
- **SQLAlchemy**: Database ORM and migrations
- **Werkzeug**: WSGI utilities and security helpers

### Data Processing Libraries
- **Pandas/JSON**: Data parsing and manipulation for exported files
- **DateTime**: Timestamp processing and year filtering

### Frontend Libraries
- **Bootstrap 5**: CSS framework via CDN
- **Chart.js**: Data visualization library via CDN
- **Font Awesome**: Icon library via CDN

### Image Processing
- **Matplotlib**: Chart generation for shareable images
- **PIL (Pillow)**: Image manipulation for social sharing cards

### Database Support
- **SQLite**: Default development database
- **PostgreSQL**: Production database option via environment configuration

### Deployment Services
- **Environment Variables**: Configuration for database URLs and session secrets
- **Static File Serving**: CSS, JavaScript, and generated image assets
- **File Upload Storage**: Temporary file system storage with size limits