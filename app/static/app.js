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

let selectedFile = null;
let originalPreviewUrl = null;
let annotatedDataUrl = null;
let activeView = "annotated";

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function clearError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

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

countBtn.addEventListener("click", async () => {
  if (!selectedFile) return;

  clearError();
  countBtn.disabled = true;
  spinner.classList.remove("hidden");
  btnText.textContent = "Đang phân tích ảnh...";

  const formData = new FormData();
  formData.append("file", selectedFile);
  formData.append("confidence", confidenceRange.value);
  formData.append("mode", modeSelect.value);

  try {
    const response = await fetch("/api/count", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Không thể xử lý ảnh.");
    }

    countNumber.textContent = data.count;
    countLabel.textContent =
      data.count === 0
        ? "Không phát hiện người nào (0 people detected)"
        : `${data.count} người được phát hiện (${data.count} ${data.count === 1 ? "person" : "people"} detected)`;

    metaChips.innerHTML = `
      <span class="chip">Model: ${data.model}</span>
      <span class="chip">${data.strategy || (data.tiling_used ? "Quét chia ô 2×2" : "Đa tỉ lệ")}</span>
      <span class="chip">Thời gian: ${data.inference_ms} ms</span>
      <span class="chip">Ngưỡng: ${data.confidence_threshold.toFixed(2)}</span>
      <span class="chip">Kích thước: ${data.image_size.width}×${data.image_size.height}</span>
    `;

    annotatedDataUrl = data.annotated_image;
    activeView = "annotated";
    toggleBtns.forEach((b) => b.classList.toggle("active", b.dataset.view === "annotated"));
    viewToggle.classList.remove("hidden");
    renderResultImage();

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
  } catch (err) {
    showError(err.message || "Đã xảy ra lỗi khi gọi API đếm người.");
  } finally {
    countBtn.disabled = !selectedFile;
    spinner.classList.add("hidden");
    btnText.textContent = "Đếm người (Count People)";
  }
});
