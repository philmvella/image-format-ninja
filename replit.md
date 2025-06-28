# Image Metadata Removal and Conversion Tool

## Overview

This is a Streamlit-based web application designed for image processing tasks, specifically focused on removing metadata from images and converting between different image formats. The application provides a user-friendly interface for batch processing images while maintaining image quality and handling various format conversions.

## System Architecture

The application follows a simple, single-file architecture built on Streamlit's web framework:

- **Frontend**: Streamlit web interface providing file upload, processing options, and download capabilities
- **Backend**: Python-based image processing using PIL (Python Imaging Library)
- **Processing Pipeline**: In-memory image manipulation without persistent storage
- **Output**: Direct download of processed images or zip archives for batch operations

## Key Components

### Core Modules
1. **Streamlit UI Framework**: Handles web interface, file uploads, and user interactions
2. **PIL/Pillow**: Primary image processing library for format conversion and metadata removal
3. **Image Processing Engine**: Custom functions for metadata removal and format conversion
4. **File Handling**: Support for individual images and batch processing with zip file creation

### Main Functions
- `remove_metadata(image)`: Strips EXIF and other metadata from images by recreating image data
- `convert_image(image, output_format, remove_meta)`: Handles format conversion with optional metadata removal

## Data Flow

1. **Image Upload**: Users upload single or multiple image files through Streamlit file uploader
2. **Format Selection**: Users choose target format (JPEG, PNG, WebP) and metadata removal options
3. **Processing**: Images are loaded into memory, processed according to user preferences
4. **Format Conversion**: Images converted to target format with appropriate handling for transparency and color modes
5. **Output Generation**: Processed images available for individual download or bundled in zip archive
6. **Download**: Users download processed files directly through the browser

## External Dependencies

### Core Libraries
- **Streamlit**: Web application framework for the user interface
- **Pillow (PIL)**: Image processing and manipulation library
- **io**: In-memory file operations for image buffering
- **base64**: Encoding support for file downloads
- **zipfile**: Archive creation for batch downloads
- **os**: File system operations

### Image Format Support
- **Input Formats**: JPEG, PNG, WebP, and other PIL-supported formats
- **Output Formats**: JPEG, PNG, WebP with quality optimization
- **Color Mode Handling**: Automatic conversion between RGB, RGBA, and other color spaces

## Deployment Strategy

The application is designed for simple deployment scenarios:

- **Single File Architecture**: Minimal deployment complexity with all logic in one file
- **Streamlit Cloud Ready**: Compatible with Streamlit's cloud hosting platform
- **Local Development**: Can be run locally with `streamlit run app.py`
- **Docker Compatible**: Simple containerization due to minimal dependencies
- **No Database Required**: Stateless application with no persistent data storage

### Resource Requirements
- Minimal server resources for basic image processing
- Memory usage scales with image size and batch processing volume
- No persistent storage requirements (all processing in-memory)

## Changelog

- June 28, 2025. Initial setup

## User Preferences

Preferred communication style: Simple, everyday language.