# Digital Image Processing System

A full-stack web application for uploading and processing images in real time. The FastAPI backend uses OpenCV and NumPy to apply conversions, filters, transformations, segmentation, and object detection, while the responsive browser interface provides image history and download controls.

## Features

- Upload PNG, JPG, JPEG, BMP, or TIFF images up to 20 MB
- Apply multiple operations in sequence to a session-based image
- View and select previously processed steps from the thumbnail history
- Undo the latest operation or clear all operations
- Download the original or a processed image
- Interactive parameter controls for filters and transformations
- FastAPI interactive API documentation

## Image Processing Operations

### Conversions

- RGB
- Grayscale
- Binary threshold

### Enhancement

- Negate
- Log transformation
- Power-law (gamma) transformation

### Transformations

- Resize with nearest-neighbor, linear, area, or cubic interpolation
- Quantization
- Dithering and dithering removal

### Filtering

- Mean blur
- Gaussian blur
- Sobel edge detection
- Laplacian edge detection
- High-pass filtering

### Morphology and Analysis

- Erosion
- Dilation
- Morphological opening
- Morphological closing
- Morphological gradient
- Fill holes
- Bounding boxes
- K-means segmentation
- Frontal-face detection

## Tech Stack

- **Backend:** FastAPI, Pydantic
- **Image Processing:** OpenCV, NumPy
- **Frontend:** HTML, CSS, JavaScript
- **Templates:** Jinja2
- **Server:** Uvicorn

## Project Structure

```text
.
|-- backend/
|   `-- app/
|       |-- main.py          # FastAPI routes and application setup
|       |-- image_utils.py   # OpenCV image-processing operations
|       |-- models.py        # Pydantic request models
|       |-- config.py        # Paths and upload configuration
|       |-- db.py            # SQLite helper functions
|       `-- requirements.txt # Backend dependencies
|-- frontend/
|   |-- static/
|   |   |-- app.js           # Upload, processing, history, and download logic
|   |   |-- base-styles.css
|   |   |-- index-styles.css
|   |   `-- images/
|   `-- templates/
|       |-- base.html
|       `-- index.html
`-- README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or newer
- `pip`

### 1. Clone the repository

```bash
git clone https://github.com/anufjabeen/DIGITAL-IMAGE-PROCESSING-SYSTEM.git
cd DIGITAL-IMAGE-PROCESSING-SYSTEM
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -r backend/app/requirements.txt
```

### 4. Start the application

Run this command from the repository root:

```bash
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000> in your browser.

FastAPI's interactive Swagger UI is available at <http://127.0.0.1:8000/docs>, and the OpenAPI schema is available at <http://127.0.0.1:8000/openapi.json>.

## Usage

1. Click the upload area and select an image.
2. Choose any operation from the panel on the right.
3. Adjust operation parameters where applicable.
4. Select a thumbnail to revisit an earlier processing step.
5. Use **Undo** to remove the latest operation or **Clear All** to return to the original image.
6. Use **Download** to save the selected image.

Uploaded and processed images are stored in `data/images/<session_id>/`. The original upload is saved as `original.png`, and each processing run creates a `step_<number>.png` file.

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Render the web interface |
| `POST` | `/upload` | Upload an image and create a processing session |
| `POST` | `/process` | Apply a list of operations to an uploaded image |
| `GET` | `/image/{session_id}/{step}` | Retrieve the original or processed image |
| `GET` | `/download/{session_id}/{step}` | Download an image as an attachment |

### Processing Request Example

```json
{
  "session_id": "20261213_102134_281",
  "ops": [
    {
      "name": "grayscale",
      "params": {}
    },
    {
      "name": "gaussian_blur",
      "params": {
        "ksize": 5,
        "sigma": 1
      }
    }
  ]
}
```

## Configuration

Upload and storage settings are defined in `backend/app/config.py`:

| Setting | Current value |
| --- | --- |
| Maximum upload size | 20 MB |
| Allowed extensions | `.png`, `.jpg`, `.jpeg`, `.bmp`, `.tiff` |
| Uploaded image directory | `data/images` |
