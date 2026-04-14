import cv2
import numpy as np
import os
from typing import List, Dict

def load_image(path: str):
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"Could not load image from {path}")
    return img


def save_img(path: str, img):
    ext = os.path.splitext(path)[1].lower()
    ext_no_dot = ".png" if ext == "" else ext
    success, buff = cv2.imencode(ext_no_dot, img)

    if not success:
        raise ValueError("Could not encode image")
    
    with open(path, "wb") as f:
        f.write(buff)


# ========================= HELPERS =========================
def _pos_int(val, default=1, min_val=1, max_val=None):
    try:
        v = int(val)
    except Exception:
        return default
    if v < min_val:
        return min_val
    if max_val is not None:
        return min(v, max_val)
    return v

def _odd_ksize(val, default=3, min_val=1, max_val=99):
    k = _pos_int(val, default=default, min_val=min_val, max_val=max_val)
    if k % 2 == 0:
        k += 1
    return k

def _levels(val, default=2):
    try:
        lv = int(val)
    except Exception:
        return default
    lv = max(2, min(256, lv))
    return lv

def _safe_interp(val, default=cv2.INTER_LINEAR):
    try:
        return int(val)
    except Exception:
        return default


# ========================= OPERATION IMPLEMENTATIONS =========================
def to_grayscale(img):
    if img is None:
        return img
    if len(img.shape) == 3:
        return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return img


def to_rgb(img):
    if img is None:
        return img
    if len(img.shape) == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    return img


def to_binary(img, thresh=128):
    if img is None:
        return img
    try:
        t = _pos_int(thresh, default=128, min_val=0, max_val=255)
    except Exception:
        t = 128
    gray = to_grayscale(img)
    _, binary = cv2.threshold(gray, t, 255, cv2.THRESH_BINARY)
    return binary


def negate(img):
    if img is None:
        return img
    return 255 - img


def log_transform(img, c=1.0):
    if img is None:
        return img
    try:
        c = float(c)
    except Exception:
        c = 1.0
    img_float = img.astype(np.float32) / 255.0
    result = c * np.log1p(img_float)
    return np.uint8(np.clip(result * 255.0, 0, 255))


def power_law(img, gamma=1.0, c=1.0):
    if img is None:
        return img
    try:
        gamma = float(gamma)
        c = float(c)
    except Exception:
        gamma, c = 1.0, 1.0
    img_float = img.astype(np.float32) / 255.0
    result = c * np.power(img_float, gamma)
    return np.uint8(np.clip(result * 255.0, 0, 255))


def resize_img(img, width=None, height=None, interp=cv2.INTER_LINEAR):
    if img is None:
        return img
    h, w = img.shape[:2]
    width = None if width in (None, "") else _pos_int(width, default=None, min_val=1)
    height = None if height in (None, "") else _pos_int(height, default=None, min_val=1)
    if width is None and height is None:
        return img
    if width is None:
        ratio = height / h
        width = max(1, int(w * ratio))
    elif height is None:
        ratio = width / w
        height = max(1, int(h * ratio))
    interp = _safe_interp(interp, default=cv2.INTER_LINEAR)
    return cv2.resize(img, (width, height), interpolation=interp)


def quantize(img, levels=4):
    if img is None:
        return img
    levels = _levels(levels, default=4)
    bins = max(1, 256 // levels)
    img_quantized = (img // bins) * bins
    return np.uint8(np.clip(img_quantized, 0, 255))


def add_dithering(img, levels=2):
    if img is None:
        return img
    levels = _levels(levels, default=2)
    gray = to_grayscale(img)
    result = gray.copy().astype(np.float32)
    h, w = gray.shape[:2]
    for i in range(h):
        for j in range(w):
            old_pixel = result[i, j]
            new_pixel = (old_pixel // (256 // levels)) * (256 // levels)
            result[i, j] = new_pixel
            quant_error = old_pixel - new_pixel
            if j + 1 < w:
                result[i, j + 1] += quant_error * 7 / 16
            if i + 1 < h:
                if j - 1 >= 0:
                    result[i + 1, j - 1] += quant_error * 3 / 16
                result[i + 1, j] += quant_error * 5 / 16
                if j + 1 < w:
                    result[i + 1, j + 1] += quant_error * 1 / 16
    return np.uint8(np.clip(result, 0, 255))


def remove_dithering(img):
    if img is None:
        return img
    return gaussian_blur(img, ksize=5, sigma=1.0)


def mean_blur(img, ksize=3):
    if img is None:
        return img
    ksize = _odd_ksize(ksize, default=3)
    return cv2.blur(img, (ksize, ksize))


def gaussian_blur(img, ksize=3, sigma=0):
    if img is None:
        return img
    ksize = _odd_ksize(ksize, default=3)
    try:
        sigma = float(sigma)
    except Exception:
        sigma = 0
    return cv2.GaussianBlur(img, (ksize, ksize), sigma)


def sobel_edge(img, ksize=3):
    if img is None:
        return img
    ksize = _odd_ksize(ksize, default=3)
    gray = to_grayscale(img)
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=ksize)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=ksize)
    magnitude = np.sqrt(sobelx**2 + sobely**2)
    return np.uint8(np.clip(magnitude, 0, 255))


def laplacian_edge(img, ksize=3):
    if img is None:
        return img
    ksize = _odd_ksize(ksize, default=3)
    gray = to_grayscale(img)
    laplacian = cv2.Laplacian(gray, cv2.CV_64F, ksize=ksize)
    return np.uint8(np.clip(np.absolute(laplacian), 0, 255))


def high_pass(img, ksize=3):
    if img is None:
        return img
    ksize = _pos_int(ksize, default=3)
    if len(img.shape) == 3:
        img_g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        img_g = img
    blurred = cv2.blur(img_g, (ksize, ksize))
    high_pass_result = cv2.subtract(img_g, blurred)
    high_pass_result = high_pass_result + 128
    return np.uint8(np.clip(high_pass_result, 0, 255))


def morphological(img, op="erode", kernel_size=3, ksize=None, iterations=1):
    if img is None:
        return img

    # prefer explicit ksize if provided
    k = ksize if ksize is not None else kernel_size
    k = _odd_ksize(k, default=3)
    iterations = _pos_int(iterations, default=1, min_val=1, max_val=10)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))

    if op == "erode":
        return cv2.erode(img, kernel, iterations=iterations)
    elif op == "dilate":
        return cv2.dilate(img, kernel, iterations=iterations)
    elif op == "open":
        return cv2.morphologyEx(img, cv2.MORPH_OPEN, kernel, iterations=iterations)
    elif op == "close":
        return cv2.morphologyEx(img, cv2.MORPH_CLOSE, kernel, iterations=iterations)
    elif op == "gradient":
        return cv2.morphologyEx(img, cv2.MORPH_GRADIENT, kernel)

    return img


def threshold_fill_holes(img):
    gray = to_grayscale(img)
    _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    filled = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    return filled


def bounding_boxes(img):
    gray = to_grayscale(img)
    _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        cv2.rectangle(result, (x, y), (x + w, y + h), (0, 255, 0), 2)
    
    return result


def segmentation_kmeans(img, k=3):
    if len(img.shape) == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    
    data = img.reshape((-1, 3)).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    _, labels, centers = cv2.kmeans(data, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    
    centers = np.uint8(centers)
    result = centers[labels.flatten()].reshape(img.shape)
    return result


def face_detection(img):
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    gray = to_grayscale(img)
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    
    result = img.copy()
    for (x, y, w, h) in faces:
        cv2.rectangle(result, (x, y), (x + w, y + h), (255, 0, 0), 2)
    
    return result


def apply_operations(input_path: str, output_path: str, ops: List[Dict]):
    """Apply a series of operations to an image and save result"""
    img = load_image(input_path)
    if img is None:
        raise ValueError("Could not load input image")

    for op in ops:
        try:
            name = op.get("name")
            params = op.get("params", {}) or {}
            if name == "grayscale":
                img = to_grayscale(img)
            elif name == "rgb":
                img = to_rgb(img)
            elif name == "binary":
                img = to_binary(img, **params)
            elif name == "negate":
                img = negate(img)
            elif name == "log":
                img = log_transform(img, **params)
            elif name == "power":
                img = power_law(img, **params)
            elif name == "resize":
                img = resize_img(img, **params)
            elif name == "quantize":
                img = quantize(img, **params)
            elif name == "dither":
                img = add_dithering(img, **params)
            elif name == "remove_dither":
                img = remove_dithering(img)
            elif name == "mean_blur":
                img = mean_blur(img, **params)
            elif name == "gaussian_blur":
                img = gaussian_blur(img, **params)
            elif name == "sobel":
                img = sobel_edge(img, **params)
            elif name == "laplacian":
                img = laplacian_edge(img, **params)
            elif name == "highpass":
                img = high_pass(img, **params)
            elif name == "morph":
                img = morphological(img, **params)
            elif name == "fill_holes":
                img = threshold_fill_holes(img)
            elif name == "bbox":
                img = bounding_boxes(img)
            elif name == "segment":
                img = segmentation_kmeans(img, **params)
            elif name == "face_detect":
                img = face_detection(img)
        except Exception as e:
            # do not crash; raise a descriptive error to be handled by API layer
            raise ValueError(f"Error applying operation '{op.get('name') or 'unknown'}': {e}")

    save_img(output_path, img)