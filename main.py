from flask import Flask, render_template, request
import uuid
import os
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'user_uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/create", methods=["GET", "POST"])
def create():
    myid = str(uuid.uuid1())  # unique folder name
    if request.method == "POST":
        rec_id = request.form.get("uuid", myid)
        desc = request.form.get("text", "")
        input_files = []

        upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], rec_id)
        os.makedirs(upload_dir, exist_ok=True)

        # Save uploaded files
        for key, file in request.files.items():
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file_path = os.path.join(upload_dir, filename)
                file.save(file_path)
                input_files.append(filename)
                print(f"Saved: {file_path}")

        # Save description
        with open(os.path.join(upload_dir, "desc.txt"), "w") as f:
            f.write(desc)

        # Create input.txt for ffmpeg concat
        input_txt_path = os.path.join(upload_dir, "input.txt")
        with open(input_txt_path, "w") as f:
            for fl in input_files:
                f.write(f"file '{fl}'\n")
                f.write("duration 1\n")

        print(f"Input list created at: {input_txt_path}")

        # Optionally, run ffmpeg command automatically (optional)
        # You can uncomment the below code if you want to process video after upload
        """
        audio_path = os.path.join(upload_dir, "audio.mp3")
        output_path = os.path.join(upload_dir, "reel.mp4")

        os.system(
            f'ffmpeg -f concat -safe 0 -i "{input_txt_path}" '
            f'-i "{audio_path}" '
            f'-filter_complex "scale=1080:1920:force_original_aspect_ratio=decrease,'
            f'pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black" '
            f'-c:v libx264 -c:a aac -shortest -r 30 -pix_fmt yuv420p "{output_path}"'
        )
        """

    return render_template("create.html", myid=myid)


@app.route("/gallery")
def gallery():
    rels = os.listdir("static/reels")
    print(rels)
    return render_template("gallery.html", reels=rels)


if __name__ == "__main__":
    app.run(debug=True)
    