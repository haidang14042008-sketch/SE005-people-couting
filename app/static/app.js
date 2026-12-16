// ---- DOM elements ----
const tabUpload = document.getElementById("tabUpload");
const tabCamera = document.getElementById("tabCamera");
const uploadPane = document.getElementById("uploadPane");
const cameraPane = document.getElementById("cameraPane");
const inputSubtitle = document.getElementById("inputSubtitle");

const imageInput = document.getElementById("imageInput");
const dropzone = document.getElementById("dropzone");
const placeholder = document.getElementById("placeholder");
const previewImage = document.getElementById("previewImage");
const fileBar = document.getElementById("fileBar");
const fileName = document.getElementById("fileName");
const clearBtn = document.getElementById("clearBtn");
const modeSelect = document.getElementById("modeSelect");
const confidenceRange = document.getElementById("confidenceRange");
const confidenceValue = document.getElementById("confidenceValue");
const confidenceSummary = document.getElementById("confidenceSummary");
const countBtn = document.getElementById("countBtn");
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

// Result elements
const countNumber = document.getElementById("countNumber");
const countLabel = document.getElementById("countLabel");
const metaChips = document.getElementById("metaChips");
const emptyResult = document.getElementById("emptyResult");
const resultImage = document.getElementById("resultImage");
const viewToggle = document.getElementById("viewToggle");
const toggleBtns = viewToggle.querySelectorAll(".toggle-btn");
const detailsPanel = document.getElementById("detailsPanel");
const detailsCount = document.getElementById("detailsCount");
const detectionsBody = document.getElementById("detectionsBody");

// ---- State ----
let selectedFile = null;
let originalPreviewUrl = null;
let annotatedDataUrl = null;
let activeView = "annotated";

let cameraStream = null;
let facingMode = "user"; // "user" (front/webcam) or "environment" (rear phone camera)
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

// ---- Shared Result Rendering ----
function updateCountDisplay(data, isLive = false) {
  countNumber.textContent = data.count;
  countLabel.textContent =
    data.count === 0
      ? "Không phát hiện người nào (0 people detected)"
      : `${data.count} người được phát hiện (${data.count} ${data.count === 1 ? "person" : "people"} detected)`;

  const fps = data.inference_ms > 0 ? (1000 / data.inference_ms).toFixed(1) : "—";
  metaChips.innerHTML = `
    <span class="chip">Model: ${data.model}</span>
    <span class="chip">${data.strategy || (data.tiling_used ? "Quét chia ô 2×2" : "Đa tỉ lệ")}</span>
    <span class="chip">Thời gian: ${data.inference_ms} ms${isLive ? ` (~${fps} FPS)` : ""}</span>
    <span class="chip">Ngưỡng: ${data.confidence_threshold.toFixed(2)}</span>
    <span class="chip">Kích thước: ${data.image_size.width}×${data.image_size.height}</span>
  `;

  detailsCount.textContent = data.detections.length;
  detectionsBody.innerHTML = data.detections
    .map(
      (d) => `
        <tr>
          <td>#${d.id}</td>
          <td>${d.label}</td>
          <td>${(d.confidence * 100).toFixed(1)}%</td>
          <td>[${d.bbox.join(", ")}]</td>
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

  uploadPane.classList.toggle("hidden", !isUpload);
  cameraPane.classList.toggle("hidden", isUpload);

  if (isUpload) {
    stopCamera();
    inputSubtitle.textContent = "Tải lên một ảnh chụp nhóm người hoặc đám đông (JPG, PNG, WEBP).";
  } else {
    inputSubtitle.textContent = "Đếm người trực tiếp bằng webcam máy tính hoặc camera điện thoại.";
  }
}

tabUpload.addEventListener("click", () => switchTab("upload"));
tabCamera.addEventListener("click", () => switchTab("camera"));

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
  originalPreviewUrl = URL.createObjectURL(file);
  previewImage.src = originalPreviewUrl;
  previewImage.classList.remove("hidden");
  placeholder.classList.add("hidden");
  fileName.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
  fileBar.classList.remove("hidden");
  countBtn.disabled = false;
}

function resetSelection() {
  selectedFile = null;
  imageInput.value = "";
  if (originalPreviewUrl) {
    URL.revokeObjectURL(originalPreviewUrl);
    originalPreviewUrl = null;
  }
  previewImage.src = "";
  previewImage.classList.add("hidden");
  placeholder.classList.remove("hidden");
  fileBar.classList.add("hidden");
  countBtn.disabled = true;
  clearError();
}

function renderResultImage() {
  if (!annotatedDataUrl) return;
  resultImage.src = activeView === "annotated" ? annotatedDataUrl : originalPreviewUrl;
  resultImage.classList.remove("hidden");
  emptyResult.classList.add("hidden");
}

imageInput.addEventListener("change", (event) => {
  const [file] = event.target.files;
  setSelectedFile(file);
});

clearBtn.addEventListener("click", (event) => {
  event.preventDefault();
  resetSelection();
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
  const formatted = Number(confidenceRange.value).toFixed(2);
  confidenceValue.textContent = formatted;
  confidenceSummary.textContent = formatted;
});

toggleBtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    activeView = btn.dataset.view;
    toggleBtns.forEach((b) => b.classList.toggle("active", b === btn));
    renderResultImage();
  });
});

async function runImageCount(file, modeOverride = null) {
  if (!file) return;

  clearError();
  countBtn.disabled = true;
  spinner.classList.remove("hidden");
  btnText.textContent = "Đang phân tích ảnh...";

  const formData = new FormData();
  formData.append("file", file);
  formData.append("confidence", confidenceRange.value);
  formData.append("mode", modeOverride || modeSelect.value);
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
    renderResultImage();
  } catch (err) {
    showError(err.message || "Đã xảy ra lỗi khi gọi API đếm người.");
  } finally {
    countBtn.disabled = !selectedFile;
    spinner.classList.add("hidden");
    btnText.textContent = "Đếm người (Count People)";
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

  // Match object-fit: contain letterbox math so boxes align tightly over the video
  const scale = Math.min(cameraOverlay.width / frameWidth, cameraOverlay.height / frameHeight);
  const drawW = frameWidth * scale;
  const drawH = frameHeight * scale;
  const offsetX = (cameraOverlay.width - drawW) / 2;
  const offsetY = (cameraOverlay.height - drawH) / 2;

  ctx.lineWidth = detections.length > 12 ? 2 : 2.5;
  ctx.font = "600 12px 'Segoe UI', system-ui, sans-serif";

  for (const det of detections) {
    const [bx1, by1, bx2, by2] = det.bbox;
    const x = offsetX + bx1 * scale;
    const y = offsetY + by1 * scale;
    const w = (bx2 - bx1) * scale;
    const h = (by2 - by1) * scale;
    const isFace = det.label.includes("face");

    ctx.strokeStyle = isFace ? "#f59e0b" : "#14b8a6";
    ctx.strokeRect(x, y, w, h);

    const tag = detections.length > 15 ? `#${det.id}` : `#${det.id} ${Math.round(det.confidence * 100)}%`;
    const textW = ctx.measureText(tag).width;
    const badgeW = textW + 10;
    const badgeH = 19;
    const badgeY = Math.max(0, y - badgeH);

    ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
    ctx.fillRect(x, badgeY, badgeW, badgeH);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(tag, x + 5, badgeY + 13);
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
    const cctx = captureCanvas.getContext("2d");
    cctx.drawImage(cameraVideo, 0, 0, cw, ch);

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
    liveBadgeText.textContent = `LIVE · ${data.count} người`;
    updateCountDisplay(data, true);
    emptyResult.textContent = `Đang đếm trực tiếp trên camera (${data.count} người). Bấm "📸 Chụp & Phân tích kỹ" để lưu ảnh đóng băng.`;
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
      "Trình duyệt chặn mở camera trực tiếp trên địa chỉ HTTP mạng LAN. Trên máy tính hãy mở http://localhost:8000; trên điện thoại hãy mở qua HTTPS (Cloudflare Tunnel) hoặc bấm nút 'Chụp nhanh bằng app Camera điện thoại' bên dưới."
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
    liveBadgeText.textContent = "LIVE · Đang nhận diện...";
    toggleCameraText.textContent = "⏹ Dừng Camera";
    toggleCameraBtn.classList.add("btn-danger");
    switchCameraBtn.disabled = false;
    snapshotBtn.disabled = false;

    liveRunning = true;
    processLiveFrame();
  } catch (err) {
    stopCamera();
    if (err.name === "NotAllowedError") {
      showError("Bạn chưa cấp quyền truy cập Camera cho trình duyệt. Vui lòng bấm Cho phép (Allow) và thử lại.");
    } else if (err.name === "NotFoundError") {
      showError("Không tìm thấy webcam hoặc camera nào trên thiết bị này.");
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
  toggleCameraText.textContent = "▶ Bật Camera & Đếm trực tiếp";
  toggleCameraBtn.classList.remove("btn-danger");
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

  const snapFile = new File([blob], `camera_snapshot_${Date.now()}.jpg`, {
    type: "image/jpeg",
  });
  stopCamera();
  switchTab("upload");
  setSelectedFile(snapFile);
  await runImageCount(snapFile, "auto");
});

// Fallback mobile native camera capture (works even on plain HTTP LAN)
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
