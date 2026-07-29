const files = { 1: null, 2: null };
let previewBlobUrl = null;
let latestPreviewBlob = null;
let debounceTimer = null;

const angleInput = document.getElementById("angle");
const angleValue = document.getElementById("angle-value");
const blendWidthInput = document.getElementById("blend-width");
const blendWidthValue = document.getElementById("blend-width-value");
const flipInput = document.getElementById("flip");
const preview = document.getElementById("preview");
const previewPlaceholder = document.getElementById("preview-placeholder");
const loading = document.getElementById("loading");
const downloadButton = document.getElementById("download");

function setupDropZone(zoneId, inputId, thumbId, imageNumber) {
  const zone = document.getElementById(zoneId);
  const input = document.getElementById(inputId);
  const thumb = document.getElementById(thumbId);

  zone.addEventListener("click", () => input.click());

  zone.addEventListener("dragover", (event) => {
    event.preventDefault();
    zone.classList.add("drag-over");
  });

  zone.addEventListener("dragleave", () => {
    zone.classList.remove("drag-over");
  });

  zone.addEventListener("drop", (event) => {
    event.preventDefault();
    zone.classList.remove("drag-over");
    const file = event.dataTransfer.files[0];
    if (file && file.type.startsWith("image/")) {
      setImage(imageNumber, file, thumb, zone);
    }
  });

  input.addEventListener("change", () => {
    const file = input.files[0];
    if (file) {
      setImage(imageNumber, file, thumb, zone);
    }
  });
}

function setImage(imageNumber, file, thumb, zone) {
  files[imageNumber] = file;
  thumb.src = URL.createObjectURL(file);
  thumb.classList.remove("hidden");
  zone.querySelector(".drop-hint").classList.add("hidden");
  scheduleBlend();
}

function updateLabels() {
  angleValue.textContent = `${angleInput.value}°`;
  blendWidthValue.textContent = `${blendWidthInput.value}px`;
}

function scheduleBlend() {
  updateLabels();
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(runBlend, 300);
}

function setLoading(isLoading) {
  loading.classList.toggle("hidden", !isLoading);
}

async function runBlend() {
  if (!files[1] || !files[2]) {
    return;
  }

  setLoading(true);
  downloadButton.disabled = true;

  const formData = new FormData();
  formData.append("image1", files[1]);
  formData.append("image2", files[2]);
  formData.append("blend_width", blendWidthInput.value);
  formData.append("angle_degrees", angleInput.value);
  formData.append("flip", flipInput.checked ? "true" : "false");

  try {
    const response = await fetch("/api/blend", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Blend failed (${response.status})`);
    }

    const blob = await response.blob();
    if (previewBlobUrl) {
      URL.revokeObjectURL(previewBlobUrl);
    }

    previewBlobUrl = URL.createObjectURL(blob);
    latestPreviewBlob = blob;
    preview.src = previewBlobUrl;
    preview.classList.remove("hidden");
    previewPlaceholder.classList.add("hidden");
    downloadButton.disabled = false;
  } catch (error) {
    console.error(error);
    previewPlaceholder.textContent = "Blend failed. Check the images and try again.";
    previewPlaceholder.classList.remove("hidden");
    preview.classList.add("hidden");
  } finally {
    setLoading(false);
  }
}

function downloadPreview() {
  if (!latestPreviewBlob) {
    return;
  }

  const link = document.createElement("a");
  link.href = URL.createObjectURL(latestPreviewBlob);
  link.download = "diagonal-blend.png";
  link.click();
  URL.revokeObjectURL(link.href);
}

setupDropZone("drop-zone-1", "file-input-1", "thumb-1", 1);
setupDropZone("drop-zone-2", "file-input-2", "thumb-2", 2);

angleInput.addEventListener("input", scheduleBlend);
blendWidthInput.addEventListener("input", scheduleBlend);
flipInput.addEventListener("change", scheduleBlend);
downloadButton.addEventListener("click", downloadPreview);

document.querySelectorAll(".preset").forEach((button) => {
  button.addEventListener("click", () => {
    angleInput.value = button.dataset.angle;
    scheduleBlend();
  });
});

updateLabels();
