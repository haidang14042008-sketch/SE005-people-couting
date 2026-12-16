// ---- DOM elements ----
const tabUpload = document.getElementById("tabUpload");
const tabCamera = document.getElementById("tabCamera");
const uploadViewport = document.getElementById("uploadViewport");
const cameraViewport = document.getElementById("cameraViewport");
const uploadControls = document.getElementById("uploadControls");
const cameraControls = document.getElementById("cameraControls");
const modeEyebrow = document.getElementById("modeEyebrow");

const imageInput = document.getElementById("imageInput");
const dropzone = document.getElementById("dropzone");
const placeholder = document.getElementById("placeholder");
const stageImage = document.getElementById("stageImage");
const viewportToolbar = document.getElementById("viewportToolbar");
const fileName = document.getElementById("fileName");
const clearBtn = document.getElementById("clearBtn");
const viewToggle = document.getElementById("viewToggle");
const toggleBtns = viewToggle.querySelectorAll(".toggle-btn, .mini-pill");

const modePills = document.querySelectorAll("#modePills .choice-pill");
const confidenceRange = document.getElementById("confidenceRange");
const confidenceValue = document.getElementById("confidenceValue");
const countBtn = document.getElementById("countBtn");
const ctaArrow = document.getElementById("ctaArrow");
const spinner = document.getElementById("spinner");
const btnText = countBtn.querySelector(".btn-text");
const errorBox = document.getElementById("errorBox");

// Camera elements
const cameraVideo = document.getElementById("cameraVideo");
const cameraOverlay = document.getElementById("cameraOverlay");
const cameraPlaceholder = document.getElementById("cameraPlaceholder");
const liveBadge = document.getElementById("liveBadge");
const liveBadgeText = document.getElementById("liveBadgeText");
const toggleCameraBtn = document.getElementById("toggleCameraBtn");
const toggleCameraText = document.getElementById("toggleCameraText");
const switchCameraBtn = document.getElementById("switchCameraBtn");
const snapshotBtn = document.getElementById("snapshotBtn");
const mobileCameraInput = document.getElementById("mobileCameraInput");
const mobileCaptureBtn = document.getElementById("mobileCaptureBtn");

// Readout elements
const countNumber = document.getElementById("countNumber");
const countLabel = document.getElementById("countLabel");
const metaLine = document.getElementById("metaLine");
const detailsPanel = document.getElementById("detailsPanel");
const detailsCount = document.getElementById("detailsCount");
const detectionsBody = document.getElementById("detectionsBody");

// ---- State ----
let selectedFile = null;
let selectedMode = "auto";
let originalPreviewUrl = null;
let annotatedDataUrl = null;
let activeView = "annotated";

let cameraStream = null;
let facingMode = "user";
let liveRunning = false;
let liveInFlight = false;
let liveTimerId = null;
const captureCanvas = document.createElement("canvas");

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function clearError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

function formatCount(n) {
  return String(n).padStart(2, "0");
}

function updateCountDisplay(data, isLive = false) {
  countNumber.textContent = formatCount(data.count);
  countLabel.textContent = data.count === 0 ? "không có người" : "người được phát hiện";

  const fps = data.inference_ms > 0 ? (1000 / data.inference_ms).toFixed(1) : "—";
  const strategy = data.strategy || (data.tiling_used ? "Chia ô 2×2" : "Đa tỉ lệ");
  metaLine.textContent = `${strategy} · ${data.inference_ms} ms${isLive ? ` (${fps} FPS)` : ""} · ${data.image_size.width}×${data.image_size.height}`;

  detailsCount.textContent = data.detections.length;
  detectionsBody.innerHTML = data.detections
    .map(
      (d) => `
        <tr>
          <td>#${d.id}</td>
          <td>${d.label === "person (face)" ? "mặt" : "người"}</td>
          <td>${(d.confidence * 100).toFixed(0)}%</td>
          <td>${d.bbox.join(", ")}</td>
        </tr>
      `
    )
    .join("");
  detailsPanel.classList.toggle("hidden", data.detections.length === 0);
}

// ---- Tab Switching ----
function switchTab(tab) {
  clearError();
  const isUpload = tab === "upload";
  tabUpload.classList.toggle("active", isUpload);
  tabUpload.setAttribute("aria-selected", String(isUpload));
  tabCamera.classList.toggle("active", !isUpload);
  tabCamera.setAttribute("aria-selected", String(!isUpload));

  uploadViewport.classList.toggle("hidden", !isUpload);
  uploadControls.classList.toggle("hidden", !isUpload);
  cameraViewport.classList.toggle("hidden", isUpload);
  cameraControls.classList.toggle("hidden", isUpload);

  if (isUpload) {
    stopCamera();
    modeEyebrow.textContent = "PHÂN TÍCH HÌNH ẢNH";
  } else {
    modeEyebrow.textContent = "CAMERA TRỰC TIẾP";
  }
}

tabUpload.addEventListener("click", () => switchTab("upload"));
tabCamera.addEventListener("click", () => switchTab("camera"));

// ---- Mode Pill Selector ----
modePills.forEach((pill) => {
  pill.addEventListener("click", () => {
    selectedMode = pill.dataset.mode;
    modePills.forEach((p) => p.classList.toggle("active", p === pill));
  });
});

// ---- Photo Upload Flow ----
function setSelectedFile(file) {
  clearError();
  if (!file) return;

  if (!file.type.startsWith("image/")) {
    showError("Vui lòng chọn tệp hình ảnh hợp lệ (JPG, PNG, WEBP, BMP).");
    return;
  }

  if (originalPreviewUrl) {
    URL.revokeObjectURL(originalPreviewUrl);
  }

  selectedFile = file;
  annotatedDataUrl = null;
  originalPreviewUrl = URL.createObjectURL(file);

  stageImage.src = originalPreviewUrl;
  stageImage.classList.remove("hidden");
  placeholder.classList.add("hidden");
  fileName.textContent = `${file.name} · ${(file.size / 1024).toFixed(0)} KB`;
  viewportToolbar.classList.remove("hidden");
  viewToggle.classList.add("hidden");
  countBtn.disabled = false;
}

function resetSelection() {
  selectedFile = null;
  annotatedDataUrl = null;
  imageInput.value = "";
  if (originalPreviewUrl) {
    URL.revokeObjectURL(originalPreviewUrl);
    originalPreviewUrl = null;
  }
  stageImage.src = "";
  stageImage.classList.add("hidden");
  placeholder.classList.remove("hidden");
  viewportToolbar.classList.add("hidden");
  viewToggle.classList.add("hidden");
  countBtn.disabled = true;
  clearError();
}

function renderStageImage() {
  if (!annotatedDataUrl) return;
  stageImage.src = activeView === "annotated" ? annotatedDataUrl : originalPreviewUrl;
}

imageInput.addEventListener("change", (event) => {
  const [file] = event.target.files;
  setSelectedFile(file);
});

clearBtn.addEventListener("click", (event) => {
  event.preventDefault();
  event.stopPropagation();
  resetSelection();
  imageInput.click();
});

dropzone.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => {
  dropzone.classList.remove("dragover");
});

dropzone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropzone.classList.remove("dragover");
  const [file] = event.dataTransfer.files;
  setSelectedFile(file);
});

confidenceRange.addEventListener("input", () => {
  confidenceValue.textContent = Number(confidenceRange.value).toFixed(2);
});

toggleBtns.forEach((btn) => {
  btn.addEventListener("click", (event) => {
    event.stopPropagation();
    activeView = btn.dataset.view;
    toggleBtns.forEach((b) => b.classList.toggle("active", b === btn));
    renderStageImage();
  });
});

async function runImageCount(file, modeOverride = null) {
  if (!file) return;

  clearError();
  countBtn.disabled = true;
  ctaArrow.classList.add("hidden");
  spinner.classList.remove("hidden");
  btnText.textContent = "Đang phân tích...";

  const formData = new FormData();
  formData.append("file", file);
  formData.append("confidence", confidenceRange.value);
  formData.append("mode", modeOverride || selectedMode);
  formData.append("include_image", "true");

  try {
    const response = await fetch("/api/count", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Không thể xử lý ảnh.");
    }

    updateCountDisplay(data, false);
    annotatedDataUrl = data.annotated_image;
    activeView = "annotated";
    toggleBtns.forEach((b) => b.classList.toggle("active", b.dataset.view === "annotated"));
    viewToggle.classList.remove("hidden");
    renderStageImage();
  } catch (err) {
    showError(err.message || "Đã xảy ra lỗi khi gọi API đếm người.");
  } finally {
    countBtn.disabled = !selectedFile;
    ctaArrow.classList.remove("hidden");
    spinner.classList.add("hidden");
    btnText.textContent = "Đếm người";
  }
}

countBtn.addEventListener("click", () => runImageCount(selectedFile));

// ---- Live Camera Flow ----
function drawOverlayBoxes(detections, frameWidth, frameHeight) {
  const rect = cameraVideo.getBoundingClientRect();
  if (!rect.width || !rect.height || !frameWidth || !frameHeight) return;

  cameraOverlay.width = Math.round(rect.width);
  cameraOverlay.height = Math.round(rect.height);
  const ctx = cameraOverlay.getContext("2d");
  ctx.clearRect(0, 0, cameraOverlay.width, cameraOverlay.height);

  const scale = Math.min(cameraOverlay.width / frameWidth, cameraOverlay.height / frameHeight);
  const drawW = frameWidth * scale;
  const drawH = frameHeight * scale;
  const offsetX = (cameraOverlay.width - drawW) / 2;
  const offsetY = (cameraOverlay.height - drawH) / 2;

  ctx.lineWidth = detections.length > 12 ? 1.5 : 2;
  ctx.font = "500 11px 'Inter', system-ui, sans-serif";

  for (const det of detections) {
    const [bx1, by1, bx2, by2] = det.bbox;
    const x = offsetX + bx1 * scale;
    const y = offsetY + by1 * scale;
    const w = (bx2 - bx1) * scale;
    const h = (by2 - by1) * scale;
    const isFace = det.label.includes("face");

    ctx.strokeStyle = isFace ? "#c88754" : "#e5d5c3";
    ctx.strokeRect(x, y, w, h);

    const tag = detections.length > 15 ? `#${det.id}` : `#${det.id} ${Math.round(det.confidence * 100)}%`;
    const textW = ctx.measureText(tag).width;
    const badgeW = textW + 10;
    const badgeH = 18;
    const badgeY = Math.max(0, y - badgeH);

    ctx.fillStyle = "rgba(15, 13, 12, 0.86)";
    ctx.fillRect(x, badgeY, badgeW, badgeH);
    ctx.fillStyle = "#f3efe9";
    ctx.fillText(tag, x + 5, badgeY + 12.5);
  }
}

function clearOverlay() {
  const ctx = cameraOverlay.getContext("2d");
  ctx.clearRect(0, 0, cameraOverlay.width, cameraOverlay.height);
}

async function processLiveFrame() {
  if (!liveRunning || liveInFlight) return;
  if (cameraVideo.readyState < 2 || !cameraVideo.videoWidth || !cameraVideo.videoHeight) {
    liveTimerId = setTimeout(processLiveFrame, 200);
    return;
  }

  liveInFlight = true;
  try {
    const maxW = 960;
    const vw = cameraVideo.videoWidth;
    const vh = cameraVideo.videoHeight;
    const scale = vw > maxW ? maxW / vw : 1;
    const cw = Math.round(vw * scale);
    const ch = Math.round(vh * scale);

    captureCanvas.width = cw;
    captureCanvas.height = ch;
    captureCanvas.getContext("2d").drawImage(cameraVideo, 0, 0, cw, ch);

    const blob = await new Promise((resolve) =>
      captureCanvas.toBlob(resolve, "image/jpeg", 0.78)
    );
    if (!blob || !liveRunning) return;

    const formData = new FormData();
    formData.append("file", blob, "frame.jpg");
    formData.append("confidence", confidenceRange.value);
    formData.append("mode", "live");
    formData.append("include_image", "false");

    const response = await fetch("/api/count", {
      method: "POST",
      body: formData,
    });
    if (!response.ok) return;
    const data = await response.json();
    if (!liveRunning) return;

    drawOverlayBoxes(data.detections, data.image_size.width, data.image_size.height);
    liveBadgeText.textContent = `LIVE · ${formatCount(data.count)}`;
    updateCountDisplay(data, true);
  } catch (err) {
    if (liveRunning) {
      showError("Mất kết nối tới server khi đọc khung hình camera.");
    }
  } finally {
    liveInFlight = false;
    if (liveRunning) {
      liveTimerId = setTimeout(processLiveFrame, 120);
    }
  }
}

async function startCamera() {
  clearError();

  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    showError(
      "Trình duyệt yêu cầu HTTPS để mở camera trực tiếp từ thiết bị khác. Hãy dùng http://localhost:8000 trên máy tính, hoặc mở qua HTTPS / bấm 'Mở app Camera điện thoại' bên dưới."
    );
    return;
  }

  stopCamera();

  try {
    const constraints = {
      audio: false,
      video: {
        facingMode: { ideal: facingMode },
        width: { ideal: 1280 },
        height: { ideal: 720 },
      },
    };
    cameraStream = await navigator.mediaDevices.getUserMedia(constraints);
    cameraVideo.srcObject = cameraStream;
    await cameraVideo.play();

    cameraPlaceholder.classList.add("hidden");
    liveBadge.classList.remove("hidden");
    liveBadgeText.textContent = "LIVE · ...";
    toggleCameraText.textContent = "Dừng camera";
    toggleCameraBtn.classList.add("is-stop");
    switchCameraBtn.disabled = false;
    snapshotBtn.disabled = false;

    liveRunning = true;
    processLiveFrame();
  } catch (err) {
    stopCamera();
    if (err.name === "NotAllowedError") {
      showError("Chưa cấp quyền Camera cho trình duyệt. Vui lòng cho phép và thử lại.");
    } else if (err.name === "NotFoundError") {
      showError("Không tìm thấy camera trên thiết bị này.");
    } else {
      showError(`Không thể mở camera: ${err.message}`);
    }
  }
}

function stopCamera() {
  liveRunning = false;
  if (liveTimerId) {
    clearTimeout(liveTimerId);
    liveTimerId = null;
  }
  if (cameraStream) {
    cameraStream.getTracks().forEach((track) => track.stop());
    cameraStream = null;
  }
  cameraVideo.srcObject = null;
  clearOverlay();
  cameraPlaceholder.classList.remove("hidden");
  liveBadge.classList.add("hidden");
  toggleCameraText.textContent = "Bật camera";
  toggleCameraBtn.classList.remove("is-stop");
  switchCameraBtn.disabled = true;
  snapshotBtn.disabled = true;
}

toggleCameraBtn.addEventListener("click", () => {
  if (liveRunning) {
    stopCamera();
  } else {
    startCamera();
  }
});

switchCameraBtn.addEventListener("click", () => {
  facingMode = facingMode === "user" ? "environment" : "user";
  if (liveRunning) {
    startCamera();
  }
});

snapshotBtn.addEventListener("click", async () => {
  if (!cameraVideo.videoWidth || !cameraVideo.videoHeight) return;

  captureCanvas.width = cameraVideo.videoWidth;
  captureCanvas.height = cameraVideo.videoHeight;
  captureCanvas.getContext("2d").drawImage(cameraVideo, 0, 0);

  const blob = await new Promise((resolve) =>
    captureCanvas.toBlob(resolve, "image/jpeg", 0.92)
  );
  if (!blob) return;

  const snapFile = new File([blob], `camera_${Date.now()}.jpg`, {
    type: "image/jpeg",
  });
  stopCamera();
  switchTab("upload");
  setSelectedFile(snapFile);
  await runImageCount(snapFile, "auto");
});

mobileCaptureBtn.addEventListener("click", () => mobileCameraInput.click());
mobileCameraInput.addEventListener("change", async (event) => {
  const [file] = event.target.files;
  if (!file) return;
  stopCamera();
  switchTab("upload");
  setSelectedFile(file);
  await runImageCount(file, "auto");
  mobileCameraInput.value = "";
});

window.addEventListener("beforeunload", stopCamera);
