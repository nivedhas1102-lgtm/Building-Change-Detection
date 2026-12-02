# TerraWatch — Building Change Detection

A portfolio-ready web application prototype that compares two aerial/satellite images of the same area and visualizes regions with pixel-level differences.

## Features
- Upload a before-and-after image pair (PNG, JPG, TIFF)
- Image resizing to a common dimension
- Grayscale conversion, Gaussian smoothing and absolute image differencing
- Thresholding and morphological cleanup
- Contour extraction and bounding-box visualization
- Difference mask, overlay, annotated result and region table
- Summary metrics: changed-pixel percentage and number of detected regions
- Responsive web interface built with Flask, HTML, CSS and JavaScript

## Technology
- Python 3.10+
- Flask
- OpenCV
- NumPy
- HTML5, CSS3, JavaScript

## Run locally
1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.

   Windows PowerShell:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the app:
   ```bash
   python app.py
   ```

5. Open `http://127.0.0.1:5000` in your browser.

## How to use
- Choose the earlier capture as **Before image**.
- Choose the newer capture as **After image**.
- Click **Analyze changes**.
- Review the changed-area percentage, difference mask and detected regions.

## Important limitations
This starter uses classical pixel-difference computer vision. It highlights visual differences; it does **not** semantically prove that a changed region is a new or demolished building. Shadows, seasonal variation, vegetation, lighting, sensor differences, and camera misalignment can cause false positives. For stronger geospatial results, orthorectify and co-register images, use a labeled building dataset, and train/evaluate a segmentation or change-detection model (for example, a Siamese U-Net). Do not use the prototype for official land records or planning decisions without validation.

## Suggested GitHub description
Python and OpenCV-based Building Change Detection web app that compares before-and-after aerial images and visualizes changed regions using computer vision.

## Suggested topics
`python` `opencv` `computer-vision` `change-detection` `remote-sensing` `flask` `satellite-imagery`

## Project provenance
This is a clean portfolio implementation based on the Building Change Detection project title and the Python + JavaScript + HTML + CSS technology summary. It is not claimed to be the original internal NIT internship source code or dataset.
