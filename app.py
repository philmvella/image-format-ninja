import io
import os
import zipfile
import uuid
from flask import Flask, render_template, request, send_file, jsonify

from dotenv import load_dotenv
from PIL import Image

# Load settings from a local .env file if present (real env vars take precedence).
load_dotenv()

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except Exception:
    pass

HOST = os.environ.get('HOST', '0.0.0.0')
PORT = int(os.environ.get('PORT', '5000'))
MAX_UPLOAD_MB = int(os.environ.get('MAX_UPLOAD_MB', '200'))
DEBUG = os.environ.get('FLASK_DEBUG', 'false').lower() in ('1', 'true', 'yes')

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or os.urandom(24)
app.config['MAX_CONTENT_LENGTH'] = MAX_UPLOAD_MB * 1024 * 1024

# In-memory store for processed files keyed by session token
_file_store = {}


def convert_image(image, output_format, quality, remove_meta):
    fmt = output_format.upper()

    # Preserve EXIF only when the user explicitly wants to keep metadata.
    # Pillow does NOT copy EXIF/metadata on save unless you pass it explicitly,
    # so omitting it is all that's needed to strip metadata — no slow pixel copy.
    exif_data = None
    if not remove_meta:
        exif_data = image.info.get('exif')

    if fmt in ('JPG', 'JPEG'):
        if image.mode in ('RGBA', 'LA', 'P'):
            bg = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            bg.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
            image = bg
        elif image.mode != 'RGB':
            image = image.convert('RGB')
        buf = io.BytesIO()
        save_kw = {'format': 'JPEG', 'quality': quality}
        if exif_data:
            save_kw['exif'] = exif_data
        image.save(buf, **save_kw)
        return buf.getvalue(), 'jpeg', 'image/jpeg'

    elif fmt == 'PNG':
        if image.mode not in ('RGB', 'RGBA', 'L', 'LA'):
            image = image.convert('RGBA')
        buf = io.BytesIO()
        image.save(buf, format='PNG')
        return buf.getvalue(), 'png', 'image/png'

    elif fmt == 'WEBP':
        buf = io.BytesIO()
        save_kw = {'format': 'WEBP', 'quality': quality}
        if exif_data:
            save_kw['exif'] = exif_data
        image.save(buf, **save_kw)
        return buf.getvalue(), 'webp', 'image/webp'

    raise ValueError(f"Unsupported format: {output_format}")


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/process', methods=['POST'])
def process():
    files = request.files.getlist('images')
    output_formats = request.form.getlist('formats')
    remove_meta = request.form.get('remove_meta') == 'true'
    quality = int(request.form.get('quality', 95))

    if not files or not output_formats:
        return jsonify({'error': 'No files or formats provided'}), 400

    token = str(uuid.uuid4())
    results = []
    processed = {}

    for f in files:
        if not f.filename:
            continue
        try:
            raw = f.read()
            image = Image.open(io.BytesIO(raw))
            image.load()
            base_name = os.path.splitext(f.filename)[0]

            for fmt in output_formats:
                data, ext, mime = convert_image(image.copy(), fmt, quality, remove_meta)
                fname = f"{base_name}.{ext}"
                processed[fname] = (data, mime)
                results.append({
                    'filename': fname,
                    'size': len(data),
                    'token': token,
                    'key': fname,
                })
        except Exception as e:
            results.append({'filename': f.filename, 'error': str(e)})

    _file_store[token] = processed
    return jsonify({'results': results, 'token': token})


@app.route('/download/<token>/<path:filename>')
def download_file(token, filename):
    store = _file_store.get(token, {})
    if filename not in store:
        return 'File not found', 404
    data, mime = store[filename]
    return send_file(
        io.BytesIO(data),
        mimetype=mime,
        as_attachment=True,
        download_name=filename,
    )


@app.route('/download-zip/<token>')
def download_zip(token):
    store = _file_store.get(token, {})
    if not store:
        return 'No files found', 404
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for fname, (data, _) in store.items():
            zf.writestr(fname, data)
    buf.seek(0)
    return send_file(buf, mimetype='application/zip', as_attachment=True, download_name='converted_images.zip')


if __name__ == '__main__':
    app.run(host=HOST, port=PORT, debug=DEBUG, threaded=True)
