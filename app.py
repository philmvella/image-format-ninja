import streamlit as st
import io
import base64
from PIL import Image, ExifTags
import zipfile
import os
from pillow_heif import register_heif_opener

def remove_metadata(image):
    """Remove metadata from an image by creating a new image without EXIF data"""
    # Create a new image without metadata
    data = list(image.getdata())
    image_without_exif = Image.new(image.mode, image.size)
    image_without_exif.putdata(data)
    return image_without_exif

def convert_image(image, output_format, remove_meta=False):
    """Convert image to specified format and optionally remove metadata"""
    try:
        # Remove metadata if requested
        if remove_meta:
            image = remove_metadata(image)
        
        # Handle format conversion
        if output_format.upper() in ['JPG', 'JPEG']:
            # Convert to RGB if image has transparency (for JPEG compatibility)
            if image.mode in ('RGBA', 'LA', 'P'):
                # Create white background
                background = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                image = background
            elif image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Save as JPEG
            img_buffer = io.BytesIO()
            image.save(img_buffer, format='JPEG', quality=95)
            return img_buffer.getvalue(), 'jpeg'
            
        elif output_format.upper() == 'PNG':
            # PNG supports transparency
            img_buffer = io.BytesIO()
            image.save(img_buffer, format='PNG')
            return img_buffer.getvalue(), 'png'
            
        elif output_format.upper() == 'WEBP':
            # WebP supports transparency
            img_buffer = io.BytesIO()
            image.save(img_buffer, format='WEBP', quality=95)
            return img_buffer.getvalue(), 'webp'
            
        else:
            raise ValueError(f"Unsupported output format: {output_format}")
            
    except Exception as e:
        st.error(f"Error converting image: {str(e)}")
        return None, None

def get_download_link(file_data, filename, file_format):
    """Generate download link for processed image"""
    b64 = base64.b64encode(file_data).decode()
    href = f'<a href="data:image/{file_format};base64,{b64}" download="{filename}">Download {filename}</a>'
    return href

def create_zip_download(files_data, zip_name):
    """Create a ZIP file containing multiple processed images"""
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for filename, file_data in files_data.items():
            zip_file.writestr(filename, file_data)
    
    zip_buffer.seek(0)
    b64 = base64.b64encode(zip_buffer.getvalue()).decode()
    href = f'<a href="data:application/zip;base64,{b64}" download="{zip_name}">Download All Images (ZIP)</a>'
    return href

def main():
    # Register HEIF opener to enable HEIC file support
    register_heif_opener()
    
    st.set_page_config(
        page_title="Image Format Converter & Metadata Remover",
        page_icon="🖼️",
        layout="wide"
    )
    
    st.title("🖼️ Image Format Converter & Metadata Remover")
    st.markdown("Upload images and convert them to different formats while optionally removing metadata.")
    
    # Sidebar for options
    st.sidebar.header("Conversion Options")
    
    # Format selection
    output_formats = st.sidebar.multiselect(
        "Select output formats:",
        ["JPG", "PNG", "WebP"],
        default=["JPG"],
        help="Choose one or more formats to convert your images to"
    )
    
    # Metadata removal option
    remove_metadata_option = st.sidebar.checkbox(
        "Remove metadata (EXIF data)",
        value=True,
        help="Remove all metadata including EXIF data from images"
    )
    
    # Quality settings for lossy formats
    quality = st.sidebar.slider(
        "Quality (for JPG/WebP)",
        min_value=1,
        max_value=100,
        value=95,
        help="Image quality for JPG and WebP formats (higher = better quality, larger file)"
    )
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("Upload Images")
        
        # File upload
        uploaded_files = st.file_uploader(
            "Choose image files",
            type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'webp', 'heic', 'heif'],
            accept_multiple_files=True,
            help="Supported formats: PNG, JPG, JPEG, GIF, BMP, TIFF, WebP, HEIC, HEIF"
        )
        
        if uploaded_files:
            st.success(f"Uploaded {len(uploaded_files)} file(s)")
            
            # Display uploaded images info
            for i, uploaded_file in enumerate(uploaded_files):
                with st.expander(f"📁 {uploaded_file.name}"):
                    try:
                        image = Image.open(uploaded_file)
                        st.write(f"**Size:** {image.size[0]} x {image.size[1]} pixels")
                        st.write(f"**Mode:** {image.mode}")
                        st.write(f"**Format:** {image.format}")
                        st.write(f"**File size:** {len(uploaded_file.getvalue())} bytes")
                        
                        # Show EXIF data if present
                        try:
                            exif_data = image.getexif()
                            if exif_data:
                                st.write("**Metadata found:** Yes (will be removed if option selected)")
                            else:
                                st.write("**Metadata found:** No")
                        except:
                            st.write("**Metadata found:** No")
                            
                    except Exception as e:
                        st.error(f"Error reading image info: {str(e)}")
    
    with col2:
        st.header("Processing Results")
        
        if uploaded_files and output_formats:
            if st.button("🔄 Process Images", type="primary"):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                processed_files = {}
                total_operations = len(uploaded_files) * len(output_formats)
                current_operation = 0
                
                for uploaded_file in uploaded_files:
                    try:
                        # Reset file pointer
                        uploaded_file.seek(0)
                        image = Image.open(uploaded_file)
                        base_filename = os.path.splitext(uploaded_file.name)[0]
                        
                        for output_format in output_formats:
                            current_operation += 1
                            status_text.text(f"Processing {uploaded_file.name} -> {output_format}...")
                            progress_bar.progress(current_operation / total_operations)
                            
                            # Convert image
                            converted_data, file_ext = convert_image(
                                image.copy(), 
                                output_format, 
                                remove_metadata_option
                            )
                            
                            if converted_data:
                                filename = f"{base_filename}.{file_ext}"
                                processed_files[filename] = converted_data
                                
                    except Exception as e:
                        st.error(f"Error processing {uploaded_file.name}: {str(e)}")
                        current_operation += len(output_formats) - (current_operation % len(output_formats))
                
                progress_bar.progress(1.0)
                status_text.text("✅ Processing complete!")
                
                if processed_files:
                    st.success(f"Successfully processed {len(processed_files)} image(s)")
                    
                    # Individual download links
                    st.subheader("Download Individual Files")
                    download_cols = st.columns(3)
                    
                    for i, (filename, file_data) in enumerate(processed_files.items()):
                        col_idx = i % 3
                        with download_cols[col_idx]:
                            file_format = filename.split('.')[-1]
                            st.markdown(
                                get_download_link(file_data, filename, file_format),
                                unsafe_allow_html=True
                            )
                            st.write(f"Size: {len(file_data)} bytes")
                    
                    # ZIP download for multiple files
                    if len(processed_files) > 1:
                        st.subheader("Download All Files")
                        zip_filename = "converted_images.zip"
                        st.markdown(
                            create_zip_download(processed_files, zip_filename),
                            unsafe_allow_html=True
                        )
                
        elif uploaded_files and not output_formats:
            st.warning("Please select at least one output format.")
        elif not uploaded_files:
            st.info("Upload image files to begin processing.")
    
    # Information section
    st.markdown("---")
    st.subheader("ℹ️ Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Supported Input Formats:**
        - PNG, JPG, JPEG
        - GIF, BMP, TIFF
        - WebP, HEIC, HEIF
        """)
    
    with col2:
        st.markdown("""
        **Output Formats:**
        - **JPG/JPEG:** Lossy compression, no transparency
        - **PNG:** Lossless compression, supports transparency
        - **WebP:** Modern format, smaller file sizes
        """)
    
    with col3:
        st.markdown("""
        **Metadata Removal:**
        - Removes EXIF data (camera info, GPS, etc.)
        - Removes color profiles
        - Creates clean images for privacy
        """)
    
    # Usage tips
    with st.expander("💡 Usage Tips"):
        st.markdown("""
        - **File Size:** Larger images may take longer to process
        - **Quality:** Higher quality settings result in larger file sizes
        - **Transparency:** PNG and WebP preserve transparency, JPG does not
        - **Metadata:** Consider removing metadata for privacy when sharing images
        - **Batch Processing:** Upload multiple files for efficient batch conversion
        """)

if __name__ == "__main__":
    main()
