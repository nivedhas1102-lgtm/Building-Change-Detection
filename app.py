from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
from pathlib import Path
import cv2
import numpy as np
import uuid
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = "change-this-for-production"
ROOT = Path(__file__).resolve().parent
UPLOAD_DIR = ROOT / "static" / "uploads"
RESULT_DIR = ROOT / "static" / "results"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED = {".png", ".jpg", ".jpeg", ".tif", ".tiff"}

def allowed_file(name):
    return Path(name).suffix.lower() in ALLOWED

def analyze_images(before_path, after_path, output_prefix):
    before = cv2.imread(str(before_path))
    after = cv2.imread(str(after_path))
    if before is None or after is None:
        raise ValueError("Could not read one of the images. Use a valid PNG, JPG or TIFF image.")
    # Align dimensions for a simple pixel-level comparison.
    h, w = before.shape[:2]
    after = cv2.resize(after, (w, h), interpolation=cv2.INTER_AREA)
    before_gray = cv2.cvtColor(before, cv2.COLOR_BGR2GRAY)
    after_gray = cv2.cvtColor(after, cv2.COLOR_BGR2GRAY)

    # Smooth minor sensor noise, then compute image difference.
    before_blur = cv2.GaussianBlur(before_gray, (5, 5), 0)
    after_blur = cv2.GaussianBlur(after_gray, (5, 5), 0)
    diff = cv2.absdiff(before_blur, after_blur)
    _, mask = cv2.threshold(diff, 28, 255, cv2.THRESH_BINARY)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = max(80, int((w * h) * 0.00015))
    significant = [c for c in contours if cv2.contourArea(c) >= min_area]
    annotated = after.copy()
    changes = []
    for index, contour in enumerate(sorted(significant, key=cv2.contourArea, reverse=True), start=1):
        x, y, bw, bh = cv2.boundingRect(contour)
        area = int(cv2.contourArea(contour))
        changes.append({"id": index, "x": x, "y": y, "width": bw, "height": bh, "area_px": area})
        cv2.rectangle(annotated, (x, y), (x+bw, y+bh), (0, 70, 255), 2)
        cv2.putText(annotated, f"Change {index}", (x, max(20, y-8)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 70, 255), 2)

    overlay = cv2.addWeighted(after, 0.55, before, 0.45, 0)
    changed_pixels = int(cv2.countNonZero(mask))
    changed_percent = round((changed_pixels / (w * h)) * 100, 2)
    paths = {
        "before": f"results/{output_prefix}_before.png",
        "after": f"results/{output_prefix}_after.png",
        "mask": f"results/{output_prefix}_mask.png",
        "annotated": f"results/{output_prefix}_detected.png",
        "overlay": f"results/{output_prefix}_overlay.png",
    }
    cv2.imwrite(str(RESULT_DIR / f"{output_prefix}_before.png"), before)
    cv2.imwrite(str(RESULT_DIR / f"{output_prefix}_after.png"), after)
    cv2.imwrite(str(RESULT_DIR / f"{output_prefix}_mask.png"), mask)
    cv2.imwrite(str(RESULT_DIR / f"{output_prefix}_detected.png"), annotated)
    cv2.imwrite(str(RESULT_DIR / f"{output_prefix}_overlay.png"), overlay)
    return {
        "id": output_prefix, "width": w, "height": h, "changed_pixels": changed_pixels,
        "changed_percent": changed_percent, "regions": len(changes), "changes": changes,
        "images": {k: url_for("static", filename=v) for k, v in paths.items()},
        "created_at": datetime.now().strftime("%d %b %Y, %I:%M %p")
    }

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        before_file = request.files.get("before_image")
        after_file = request.files.get("after_image")
        if not before_file or not after_file or not before_file.filename or not after_file.filename:
            flash("Please select both before and after images.", "error")
            return redirect(url_for("index"))
        if not allowed_file(before_file.filename) or not allowed_file(after_file.filename):
            flash("Supported formats: PNG, JPG, JPEG and TIFF.", "error")
            return redirect(url_for("index"))
        token = uuid.uuid4().hex[:10]
        before_name = secure_filename(f"{token}_before{Path(before_file.filename).suffix.lower()}")
        after_name = secure_filename(f"{token}_after{Path(after_file.filename).suffix.lower()}")
        before_path, after_path = UPLOAD_DIR / before_name, UPLOAD_DIR / after_name
        before_file.save(before_path)
        after_file.save(after_path)
        try:
            result = analyze_images(before_path, after_path, token)
        except Exception as exc:
            flash(str(exc), "error")
    return render_template("index.html", result=result)

@app.route("/report/<result_id>")
def report(result_id):
    report_path = RESULT_DIR / f"{result_id}_report.json"
    if not report_path.exists():
        return "Report not found", 404
    return send_file(report_path, as_attachment=True, download_name=f"change-report-{result_id}.json")

@app.route("/health")
def health():
    return {"status": "ok", "service": "Building Change Detection"}

if __name__ == "__main__":
    app.run(debug=True)
