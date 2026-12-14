const dropZone = document.getElementById("dropZone");
const fileInput = document.getElementById("fileInput");
const fileBadge = document.getElementById("fileBadge");
const markdownOutput = document.getElementById("markdownOutput");
const statsBar = document.getElementById("statsBar");
const errorBanner = document.getElementById("errorBanner");
const copyBtn = document.getElementById("copyBtn");
const downloadBtn = document.getElementById("downloadBtn");
const downloadZipBtn = document.getElementById("downloadZipBtn");
const convertBtn = document.getElementById("convertBtn");
const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");
const ipynbOptions = document.getElementById("ipynbOptions");
const pdfOptions = document.getElementById("pdfOptions");

const optionInputs = {
  strip_base64_images: document.getElementById("stripImages"),
  include_outputs: document.getElementById("includeOutputs"),
  include_errors: document.getElementById("includeErrors"),
  include_metadata_header: document.getElementById("includeHeader"),
  include_execution_count: document.getElementById("includeExecCount"),
  skip_empty_cells: document.getElementById("skipEmpty"),
  max_output_lines: document.getElementById("maxOutputLines"),
  include_page_numbers: document.getElementById("includePageNumbers"),
  include_pdf_images: document.getElementById("includePdfImages"),
  compress_images: document.getElementById("compressImages"),
  skip_cover: document.getElementById("skipCover"),
  exclude_header_footer: document.getElementById("excludeHeaderFooter"),
  max_pages: document.getElementById("maxPages"),
};

let currentFile = null;
let currentOutputFilename = "converted.md";
let currentZipFilename = "converted.zip";

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  themeIcon.textContent = theme === "dark" ? "☀️" : "🌙";
  localStorage.setItem("ipynb2md_theme", theme);
}

applyTheme(localStorage.getItem("ipynb2md_theme") || "light");

themeToggle.addEventListener("click", () => {
  const current = document.documentElement.getAttribute("data-theme") || "light";
  applyTheme(current === "dark" ? "light" : "dark");
});

function showError(message) {
  errorBanner.textContent = message;
  errorBanner.classList.remove("hidden");
}

function clearError() {
  errorBanner.textContent = "";
  errorBanner.classList.add("hidden");
}

function buildFormData() {
  const formData = new FormData();
  formData.append("file", currentFile);
  formData.append("strip_base64_images", optionInputs.strip_base64_images.checked);
  formData.append("include_outputs", optionInputs.include_outputs.checked);
  formData.append("include_errors", optionInputs.include_errors.checked);
  formData.append("include_metadata_header", optionInputs.include_metadata_header.checked);
  formData.append("include_execution_count", optionInputs.include_execution_count.checked);
  formData.append("skip_empty_cells", optionInputs.skip_empty_cells.checked);
  formData.append("max_output_lines", optionInputs.max_output_lines.value || "80");
  formData.append("include_page_numbers", optionInputs.include_page_numbers.checked);
  formData.append("include_pdf_images", optionInputs.include_pdf_images.checked);
  formData.append("compress_images", optionInputs.compress_images.checked);
  formData.append("skip_cover", optionInputs.skip_cover.checked);
  formData.append("exclude_header_footer", optionInputs.exclude_header_footer.checked);
  formData.append("max_pages", optionInputs.max_pages.value || "0");
  return formData;
}

function renderStats(stats, fileType) {
  const pills = [`<strong>~${stats.estimated_tokens.toLocaleString()}</strong> tokens`];
  if (fileType === "pdf") {
    pills.push(`<strong>${stats.pages_converted}/${stats.total_pages}</strong> pages`);
  } else {
    pills.push(`<strong>${stats.code_cells}</strong> code`);
    pills.push(`<strong>${stats.markdown_cells}</strong> markdown`);
  }
  pills.push(`<strong>${stats.line_count.toLocaleString()}</strong> lines`);
  if (stats.images_extracted > 0) {
    pills.push(`<strong>${stats.images_extracted}</strong> images in <code>images/</code>`);
  }
  if (stats.images_stripped > 0) {
    pills.push(`<strong>${stats.images_stripped}</strong> images stripped`);
  }
  if (stats.outputs_truncated > 0) {
    pills.push(`<strong>${stats.outputs_truncated}</strong> outputs truncated`);
  }
  statsBar.innerHTML = pills.map((p) => `<span class="stat-pill">${p}</span>`).join("");
}

async function convertCurrentFile() {
  if (!currentFile) return;
  clearError();

  statsBar.innerHTML = `<span class="stat-pill">Converting…</span>`;
  convertBtn.disabled = true;
  convertBtn.textContent = "Converting…";

  try {
    const res = await fetch("/api/convert", { method: "POST", body: buildFormData() });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Conversion failed.");
    }
    markdownOutput.value = data.markdown;
    currentOutputFilename = data.output_filename || "converted.md";
    currentZipFilename = data.zip_filename || "converted.zip";
    renderStats(data.stats, data.file_type);
    const hasContent = Boolean(data.markdown);
    copyBtn.disabled = !hasContent;
    downloadBtn.disabled = !hasContent;
    downloadZipBtn.disabled = !hasContent;
  } catch (err) {
    showError(err.message || "Unexpected error while converting file.");
    markdownOutput.value = "";
    copyBtn.disabled = true;
    downloadBtn.disabled = true;
    downloadZipBtn.disabled = true;
  } finally {
    convertBtn.disabled = !currentFile;
    convertBtn.textContent = "Convert";
  }
}

function handleFileSelect(file) {
  if (!file) return;
  currentFile = file;
  const isPdf = file.name.toLowerCase().endsWith(".pdf") || file.type === "application/pdf";
  ipynbOptions.classList.toggle("hidden", isPdf);
  pdfOptions.classList.toggle("hidden", !isPdf);
  fileBadge.textContent = file.name;
  fileBadge.classList.remove("hidden");
  convertBtn.disabled = false;
  clearError();
  statsBar.innerHTML = `<span class="stat-pill">Ready — adjust options and click <strong>Convert</strong></span>`;
}

dropZone.addEventListener("click", () => fileInput.click());
dropZone.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    fileInput.click();
  }
});

fileInput.addEventListener("change", (e) => {
  if (e.target.files && e.target.files[0]) {
    handleFileSelect(e.target.files[0]);
  }
});

dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("drag-over");
});

dropZone.addEventListener("dragleave", () => {
  dropZone.classList.remove("drag-over");
});

dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("drag-over");
  if (e.dataTransfer.files && e.dataTransfer.files[0]) {
    handleFileSelect(e.dataTransfer.files[0]);
  }
});

convertBtn.addEventListener("click", convertCurrentFile);

copyBtn.addEventListener("click", async () => {
  if (!markdownOutput.value) return;
  await navigator.clipboard.writeText(markdownOutput.value);
  const original = copyBtn.textContent;
  copyBtn.textContent = "Copied!";
  copyBtn.classList.add("btn-copied");
  setTimeout(() => {
    copyBtn.textContent = original;
    copyBtn.classList.remove("btn-copied");
  }, 1500);
});

downloadBtn.addEventListener("click", () => {
  if (!markdownOutput.value) return;
  const blob = new Blob([markdownOutput.value], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = currentOutputFilename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
});

downloadZipBtn.addEventListener("click", async () => {
  if (!currentFile) return;
  clearError();
  const original = downloadZipBtn.textContent;
  downloadZipBtn.disabled = true;
  downloadZipBtn.textContent = "Packaging…";
  try {
    const res = await fetch("/api/convert/zip", { method: "POST", body: buildFormData() });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.detail || "Failed to build ZIP archive.");
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = currentZipFilename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  } catch (err) {
    showError(err.message || "Failed to download ZIP.");
  } finally {
    downloadZipBtn.disabled = !markdownOutput.value;
    downloadZipBtn.textContent = original;
  }
});
