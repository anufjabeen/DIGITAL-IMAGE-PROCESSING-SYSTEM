const API = "http://localhost:8000";

let sessionId = null;
let opsStack = [];
let imageHistory = [];
let selectedHistoryIndex = -1;
let isProcessing = null;

const main = document.getElementById("main-container");
const goBack = document.getElementById("go-back");
const goBackBtn = document.getElementById("go-back-btn");
const history = document.getElementById("history");
const historyContainer = document.querySelector(".history-container");
const image = document.getElementById("image");
const uploadImage = document.getElementById("upload-image");
const uploadBox = document.getElementById("upload-box");
const fileInput = document.getElementById("file-input");
const imageDisplayArea = document.getElementById("image-display-area");
const displayImage = document.getElementById("display-image");
const downloadBtn = document.getElementById("download-btn");
const undoBtn = document.getElementById("undo-btn");
const clearOpsBtn = document.getElementById("clear-ops-btn");
const operations = document.getElementById("operations");

// ==================== UI DISPLAY FUNCTIONS ====================
function showUploaderOnly() {
  image.style.width = "100%";
  image.style.height = "100%";
  uploadImage.style.padding = "0 0 20px 0";
  uploadBox.style.height = "100%";
  imageDisplayArea.style.display = "none";
  history.style.display = "none";
  operations.style.display = "none";
  goBack.style.display = "none";
}

function hideUploader() {
  uploadImage.style.display = "none";
  history.style.display = "flex";
  imageDisplayArea.style.display = "flex";
  operations.style.display = "flex";
  goBack.style.display = "flex";
}


// Loader
const loader = document.querySelector(".loader");
const loaderOverlay = document.querySelector(".loader-overlay");

function showLoader() {
  if (loader) {
    loader.style.display = "none";
  }
  if (loaderOverlay) {
    loaderOverlay.style.display = "flex";
  }
}

function hideLoader() {
  if (loader) {
    loader.style.display = "none";
  }
  if (loaderOverlay) {
    loaderOverlay.style.display = "none";
  }
}


// History Section
function updateHistoryDisplay() {
  historyContainer.innerHTML = "";
  imageHistory.forEach((item, index) => {
    const thumbnail = document.createElement("div");
    thumbnail.className = "history-thumbnail";
    if (index === selectedHistoryIndex) {
      thumbnail.classList.add("active");
    }
    
    const img = document.createElement("img");
    img.src = item.imageUrl;
    img.alt = `Step ${index + 1}`;
    img.title = `After ${item.opCount} operation(s)`;
    
    const label = document.createElement("span");
    label.className = "thumbnail-label";
    label.textContent = `Step ${index + 1}`;
    
    thumbnail.appendChild(img);
    thumbnail.appendChild(label);
    thumbnail.addEventListener("click", () => selectHistoryVersion(index));
    historyContainer.appendChild(thumbnail);
  });
}

function selectHistoryVersion(index) {
  selectedHistoryIndex = index;
  const item = imageHistory[index];
  displayImage.src = item.imageUrl;
  downloadBtn.href = item.imageUrl;
  downloadBtn.download = `processed_${sessionId}_step${index + 1}.png`;
  opsStack = opsStack.slice(0, item.opCount);
  updateHistoryDisplay();
}

function addToHistory(imageUrl) {
  imageHistory.push({ imageUrl, opCount: opsStack.length });
  selectedHistoryIndex = imageHistory.length - 1;
  updateHistoryDisplay();
}


// ==================== FILE UPLOAD ====================
uploadBox.addEventListener("click", () => {
  fileInput.click();
});

fileInput.addEventListener("change", async () => {
  if (fileInput.files.length === 0) return;
  
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  
  try {
    console.log("Uploading file...");
    const res = await fetch(API + "/upload", {
      method: "POST",
      body: formData
    });
    
    if (!res.ok) {
      const text = await res.text();
      alert("Upload failed: " + text);
      return;
    }
    
    const json = await res.json();
    sessionId = json.session_id;
    opsStack = [];
    imageHistory = [];
    selectedHistoryIndex = -1;
    
    // Get original image
    showLoader();
    const imgRes = await fetch(API + "/process", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ 
        session_id: sessionId, 
        ops: []
      })
    });
    hideLoader();
    
    if (!imgRes.ok) {
      const text = await imgRes.text();
      console.error("Process error:", text);
      alert("Failed to process image: " + text);
      return;
    }
    
    const blob = await imgRes.blob();
    const url = URL.createObjectURL(blob);
    addToHistory(url);
    
    hideUploader();
    displayImage.src = url;
    downloadBtn.href = url;
    downloadBtn.download = `processed_${sessionId}_original.png`;
  } catch (error) {
    hideLoader();
    console.error("Error:", error);
    alert("Error uploading image: " + error.message);
  }
});

// ==================== IMAGE PROCESSING ====================
async function refreshProcessedImage() {
  if (!sessionId) {
    showUploaderOnly();
    return;
  }

  // guard: ignore repeated requests
  if (isProcessing) return;
  isProcessing = true;  

  // keep a snapshot so we can revert on failure (prevents stuck bad op)
  const snapshot = opsStack.slice();
  showLoader();

  try {
    const payload = {
      session_id: sessionId,
      ops: opsStack.map(op => ({ name: op.name, params: op.params || {} }))
    };

    const res = await fetch(API + "/process", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      // restore ops stack to previous state to avoid persistent failure
      opsStack = snapshot;

      let text;
      try {
        text = await res.text();
        // try parse JSON error
        const parsed = JSON.parse(text);
        text = parsed.detail || JSON.stringify(parsed);
      } catch (e) {
        // keep raw text
      }

      alert("Processing failed: " + (text || res.statusText));
      return;
    }

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    addToHistory(url);

    displayImage.src = url;
    downloadBtn.href = url;
    downloadBtn.download = `processed_${sessionId}_step${imageHistory.length}.png`;
  
  } catch (error) {
    // on network/exception restore ops stack
    opsStack = snapshot;
    console.error("Processing error:", error);
    alert("Error processing image: " + error.message);
  
  } finally {
    hideLoader();
    isProcessing = false;
  }
}


// ==================== OPERATION BUTTONS ====================

// Simple operations (no params)
document.querySelectorAll(".opBtn[data-op]").forEach(btn => {
  btn.addEventListener("click", () => {
    if (!sessionId) {
      alert("Please upload an image first");
      return;
    }
    if (isProcessing) return; // ignore while processing
    const op = JSON.parse(btn.getAttribute("data-op"));
    opsStack.push(op);
    refreshProcessedImage();
  });
});


// Log Transform
document.getElementById("logBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const c = parseFloat(document.getElementById("logC").value) || 1.0;
  opsStack.push({ name: "log", params: { c } });
  refreshProcessedImage();
});

// Power Law
document.getElementById("powerBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const gamma = parseFloat(document.getElementById("powerGamma").value) || 1.0;
  const c = parseFloat(document.getElementById("powerC").value) || 1.0;
  opsStack.push({ name: "power", params: { gamma, c } });
  refreshProcessedImage();
});

// Resize
document.getElementById("resizeBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const w = parseInt(document.getElementById("resizeW").value) || null;
  const h = parseInt(document.getElementById("resizeH").value) || null;
  const interp = document.getElementById("interp").value;
  
  const interpMap = {
    INTER_NEAREST: 0,
    INTER_LINEAR: 1,
    INTER_AREA: 3,
    INTER_CUBIC: 2
  };
  
  if (w === null && h === null) {
    alert("Please enter width or height");
    return;
  }
  
  opsStack.push({ name: "resize", params: { width: w, height: h, interp: interpMap[interp] } });
  refreshProcessedImage();
});

// Quantize
document.getElementById("quantizeBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const levels = parseInt(document.getElementById("quantizeLevels").value) || 4;
  opsStack.push({ name: "quantize", params: { levels } });
  refreshProcessedImage();
});

// Dither
document.getElementById("ditherBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const levels = parseInt(document.getElementById("ditherLevels").value) || 2;
  opsStack.push({ name: "dither", params: { levels } });
  refreshProcessedImage();
});

// Mean Blur
document.getElementById("meanBlurBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const ksize = parseInt(document.getElementById("meanKsize").value) || 3;
  opsStack.push({ name: "mean_blur", params: { ksize } });
  refreshProcessedImage();
});

// Gaussian Blur
document.getElementById("gaussBlurBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const ksize = parseInt(document.getElementById("gaussKsize").value) || 3;
  const sigma = parseFloat(document.getElementById("gaussSigma").value) || 0;
  opsStack.push({ name: "gaussian_blur", params: { ksize, sigma } });
  refreshProcessedImage();
});

// Sobel
document.getElementById("sobelBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const ksize = parseInt(document.getElementById("sobelKsize").value) || 3;
  opsStack.push({ name: "sobel", params: { ksize } });
  refreshProcessedImage();
});

// Laplacian
document.getElementById("laplacianBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const ksize = parseInt(document.getElementById("laplacianKsize").value) || 3;
  opsStack.push({ name: "laplacian", params: { ksize } });
  refreshProcessedImage();
});

// High Pass
document.getElementById("highpassBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const ksize = parseInt(document.getElementById("highpassKsize").value) || 3;
  opsStack.push({ name: "highpass", params: { ksize } });
  refreshProcessedImage();
});

// Morphological
document.getElementById("morphBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const op = document.getElementById("morphOp").value;
  const ksize = parseInt(document.getElementById("morphKsize").value) || 3;
  const iterations = parseInt(document.getElementById("morphIterations").value) || 1;
  opsStack.push({ name: "morph", params: { op, ksize, iterations } });
  refreshProcessedImage();
});

// Segmentation
document.getElementById("segmentBtn").addEventListener("click", () => {
  if (!sessionId) {
    alert("Please upload an image first");
    return;
  }
  if (isProcessing) return; // ignore while processing
  const k = parseInt(document.getElementById("segmentK").value) || 3;
  opsStack.push({ name: "segment", params: { k } });
  refreshProcessedImage();
});


// Download, Undo, & Clear
// Download 
downloadBtn.addEventListener("click", async () => {
  if (!displayImage.src) return;
  try {
    const res = await fetch(displayImage.src);
    if (!res.ok) throw new Error("Failed to fetch image for download");
    const blob = await res.blob();
    const a = document.createElement("a");
    const url = URL.createObjectURL(blob);
    a.href = url;
    const step = selectedHistoryIndex >= 0 ? selectedHistoryIndex + 1 : "original";
    a.download = `processed_${sessionId}_step${step}.png`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  } catch (err) {
    console.error(err);
    alert("Download failed");
  }
});

// Undo
undoBtn.addEventListener("click", () => {
  if (imageHistory.length > 1) {
    imageHistory.pop();
    selectedHistoryIndex = imageHistory.length - 1;
    const item = imageHistory[selectedHistoryIndex];
    displayImage.src = item.imageUrl;
    downloadBtn.href = item.imageUrl;
    downloadBtn.download = `processed_${sessionId}_step${selectedHistoryIndex + 1}.png`;
    opsStack = opsStack.slice(0, item.opCount);
    updateHistoryDisplay();
  }
});

// Clear All Operations
clearOpsBtn.addEventListener("click", () => {
  opsStack = [];
  imageHistory = imageHistory.slice(0, 1);
  selectedHistoryIndex = 0;
  const item = imageHistory[0];
  displayImage.src = item.imageUrl;
  downloadBtn.href = item.imageUrl;
  downloadBtn.download = `processed_${sessionId}_original.png`;
  updateHistoryDisplay();
});

// Initialize
window.addEventListener("load", () => {
  showUploaderOnly();
});