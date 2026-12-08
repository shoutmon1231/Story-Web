from flask import Flask, render_template, request, redirect, url_for, flash
from pathlib import Path
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "story-storage-secret-key"

# Folder where text files are stored
FILE_FOLDER = Path("files")
FILE_FOLDER.mkdir(exist_ok=True)


# Display all saved files
@app.route("/")
def index():
    saved_files = sorted(
        file.name for file in FILE_FOLDER.glob("*.txt")
    )

    return render_template("index.html", files=saved_files)


# Create a new file
@app.route("/create", methods=["POST"])
def create_file():
    name = request.form.get("filename", "").strip()

    if not name:
        flash("Please enter a file name.")
        return redirect(url_for("index"))

    filename = secure_filename(name)

    if not filename:
        flash("Invalid file name.")
        return redirect(url_for("index"))

    if not filename.endswith(".txt"):
        filename += ".txt"

    file_path = FILE_FOLDER / filename

    if file_path.exists():
        flash("A file with that name already exists.")
        return redirect(url_for("index"))

    file_path.write_text("", encoding="utf-8")

    return redirect(url_for("edit_file", filename=filename))


# Open and edit a file
@app.route("/edit/<filename>")
def edit_file(filename):
    filename = secure_filename(filename)

    if not filename.endswith(".txt"):
        return redirect(url_for("index"))

    file_path = FILE_FOLDER / filename

    if not file_path.is_file():
        flash("File not found.")
        return redirect(url_for("index"))

    content = file_path.read_text(encoding="utf-8")

    return render_template(
        "editor.html",
        filename=filename,
        content=content
    )


# Save changes to a file
@app.route("/save/<filename>", methods=["POST"])
def save_file(filename):
    filename = secure_filename(filename)

    if not filename.endswith(".txt"):
        return redirect(url_for("index"))

    file_path = FILE_FOLDER / filename

    if not file_path.is_file():
        flash("File not found.")
        return redirect(url_for("index"))

    content = request.form.get("content", "")

    file_path.write_text(content, encoding="utf-8")

    flash("File saved successfully!")
    return redirect(url_for("edit_file", filename=filename))


# Delete a file
@app.route("/delete/<filename>", methods=["POST"])
def delete_file(filename):
    filename = secure_filename(filename)

    if not filename.endswith(".txt"):
        return redirect(url_for("index"))

    file_path = FILE_FOLDER / filename

    if file_path.is_file():
        file_path.unlink()
        flash("File deleted.")

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
