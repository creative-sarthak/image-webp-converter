import os
import shutil
import zipfile
from PIL import Image
from flask import Flask, render_template, request, send_file
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['CONVERTED_FOLDER'] = 'converted'

# create folders if not exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['CONVERTED_FOLDER'], exist_ok=True)

# Function to compress & save <= target_size_kb
def compress_image_to_target(img_path, output_path, target_kb):
    img = Image.open(img_path).convert('RGB')
    quality = 95  # start from high quality
    while quality > 10:
        img.save(output_path, 'WEBP', quality=quality)
        if os.path.getsize(output_path) <= target_kb * 1024:
            break
        quality -= 5
    img.close()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # clear old uploads & converted
        shutil.rmtree(app.config['UPLOAD_FOLDER'])
        shutil.rmtree(app.config['CONVERTED_FOLDER'])
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        os.makedirs(app.config['CONVERTED_FOLDER'], exist_ok=True)

        files = request.files.getlist('images')
        target_kb = int(request.form['target_kb'])

        for file in files:
            filename = secure_filename(file.filename)
            upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(upload_path)

            name, _ = os.path.splitext(filename)
            output_path = os.path.join(app.config['CONVERTED_FOLDER'], f"{name}.webp")

            compress_image_to_target(upload_path, output_path, target_kb)

        converted_files = os.listdir(app.config['CONVERTED_FOLDER'])

        if len(converted_files) == 1:
            # single file
            return send_file(os.path.join(app.config['CONVERTED_FOLDER'], converted_files[0]),
                             as_attachment=True)
        else:
            # multiple files -> zip
            zip_path = os.path.join(app.config['CONVERTED_FOLDER'], 'converted_images.zip')
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for file in converted_files:
                    file_path = os.path.join(app.config['CONVERTED_FOLDER'], file)
                    zipf.write(file_path, arcname=file)
            return send_file(zip_path, as_attachment=True)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
