from flask import Flask, render_template, request, send_file, jsonify, flash, redirect, url_for
import os
from preprocess import preprocess_data, advanced_clean
from flask_socketio import SocketIO, emit
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import base64
from io import BytesIO
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///history.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

socketio = SocketIO(app)
db = SQLAlchemy(app)

UPLOAD_FOLDER = "uploads"
CLEANED_FOLDER = "cleaned"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["CLEANED_FOLDER"] = CLEANED_FOLDER

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CLEANED_FOLDER, exist_ok=True)

class UploadHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(100))
    cleaned_filename = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/preview", methods=["POST"])
def preview():
    file = request.files["file"]
    if file.filename == "":
        flash("No file selected")
        return redirect(url_for('home'))

    if not (file.filename.endswith(".csv") or file.filename.endswith(".xlsx")):
        flash("Only CSV and Excel files allowed")
        return redirect(url_for('home'))

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    df = pd.read_csv(filepath) if filepath.endswith('.csv') else pd.read_excel(filepath)
    stats = {
        'shape': df.shape,
        'columns': list(df.columns),
        'dtypes': df.dtypes.to_dict(),
        'missing': df.isnull().sum().to_dict(),
        'sample': df.head(5).to_dict('records')
    }

    # Generate plot
    fig = px.histogram(df.select_dtypes(include=[float, int]).iloc[:, :3], title="Data Distribution")
    plot_html = fig.to_html(full_html=False)

    return render_template("preview.html", stats=stats, plot_html=plot_html, filename=file.filename)

@app.route("/upload", methods=["POST"])
def upload_file():
    file = request.files["file"]
    options = request.form

    if file.filename == "":
        flash("No file selected")
        return redirect(url_for('home'))

    if not (file.filename.endswith(".csv") or file.filename.endswith(".xlsx")):
        flash("Only CSV and Excel files allowed")
        return redirect(url_for('home'))

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    # Emit progress
    socketio.emit('progress', {'progress': 10}, namespace='/')

    # Preprocess with options
    cleaned_path = advanced_clean(filepath, options)

    socketio.emit('progress', {'progress': 100}, namespace='/')

    # Save to history
    history = UploadHistory(filename=file.filename, cleaned_filename=os.path.basename(cleaned_path))
    db.session.add(history)
    db.session.commit()

    return render_template("result.html", file_path=cleaned_path, options=options)


@app.route("/download")
def download_file():
    file_path = request.args.get("file")
    format_type = request.args.get("format", "csv")
    df = pd.read_csv(file_path)
    if format_type == "json":
        return jsonify(df.to_dict(orient='records'))
    elif format_type == "excel":
        from io import BytesIO
        output = BytesIO()
        df.to_excel(output, index=False, engine='openpyxl')
        output.seek(0)
        return send_file(output, as_attachment=True, download_name='cleaned_data.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    return send_file(file_path, as_attachment=True)

@app.route("/api/clean", methods=["POST"])
def api_clean():
    data = request.get_json()
    df = pd.DataFrame(data['data'])
    # Apply cleaning
    cleaned_df = advanced_clean(df, data.get('options', {}))
    return jsonify(cleaned_df.to_dict(orient='records'))

@app.route("/history")
def history():
    uploads = UploadHistory.query.order_by(UploadHistory.timestamp.desc()).all()
    return render_template("history.html", uploads=uploads)


if __name__ == "__main__":
    socketio.run(app, debug=True)