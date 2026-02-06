const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const progressSection = document.getElementById('progressSection');
const resultsSection = document.getElementById('resultsSection');
const errorSection = document.getElementById('errorSection');

let currentResults = null;

// Prevent default drag behaviors
['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    dropZone.addEventListener(eventName, preventDefaults, false);
    document.body.addEventListener(eventName, preventDefaults, false);
});

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

// Highlight drop zone when dragging over
['dragenter', 'dragover'].forEach(eventName => {
    dropZone.addEventListener(eventName, highlight, false);
});

['dragleave', 'drop'].forEach(eventName => {
    dropZone.addEventListener(eventName, unhighlight, false);
});

function highlight() {
    dropZone.classList.add('drag-over');
}

function unhighlight() {
    dropZone.classList.remove('drag-over');
}

// Handle dropped files
dropZone.addEventListener('drop', handleDrop, false);

function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;
    handleFiles(files);
}

// Handle file input change
fileInput.addEventListener('change', function () {
    handleFiles(this.files);
});

function handleFiles(files) {
    if (files.length === 0) return;

    const file = files[0];

    // Validate file type
    const validTypes = ['video/mp4', 'video/avi', 'video/quicktime', 'video/x-matroska', 'video/webm'];
    if (!validTypes.includes(file.type)) {
        showError('Invalid file type. Please upload a video file (MP4, AVI, MOV, MKV, WEBM).');
        return;
    }

    // Validate file size (500MB)
    const maxSize = 500 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('File is too large. Maximum size is 500MB.');
        return;
    }

    uploadAndAnalyze(file);
}

function uploadAndAnalyze(file) {
    // Hide other sections
    document.querySelector('.upload-section').style.display = 'none';
    resultsSection.style.display = 'none';
    errorSection.style.display = 'none';

    // Show progress
    progressSection.style.display = 'block';
    document.getElementById('progressFill').style.width = '100%';
    document.getElementById('progressText').textContent = 'Analyzing video...';

    const formData = new FormData();
    formData.append('video', file);

    fetch('/api/analyze', {
        method: 'POST',
        body: formData
    })
        .then(response => {
            if (!response.ok) {
                return response.json().then(data => {
                    throw new Error(data.error || 'Analysis failed');
                });
            }
            return response.json();
        })
        .then(data => {
            currentResults = data;
            displayResults(data);
        })
        .catch(error => {
            showError(error.message || 'An error occurred during analysis');
        });
}

function displayResults(data) {
    progressSection.style.display = 'none';
    resultsSection.style.display = 'block';

    // Update stats
    document.getElementById('duration').textContent = `${data.duration}s`;
    document.getElementById('frames').textContent = data.total_frames.toLocaleString();
    document.getElementById('shotCuts').textContent = data.shot_cuts;
    document.getElementById('motion').textContent = data.average_motion.toFixed(2);

    // Update details
    document.getElementById('textRatio').textContent = `${(data.text_present_ratio * 100).toFixed(1)}%`;
    document.getElementById('keywords').textContent = data.detected_keywords.length > 0
        ? data.detected_keywords.join(', ')
        : 'None detected';

    document.getElementById('people').textContent = data.people_detected;
    document.getElementById('objects').textContent = data.objects_detected;
    document.getElementById('personRatio').textContent = `${(data.person_vs_object_ratio * 100).toFixed(1)}%`;

    // Update JSON output
    document.getElementById('jsonOutput').textContent = JSON.stringify(data, null, 2);
}

function showError(message) {
    progressSection.style.display = 'none';
    resultsSection.style.display = 'none';
    document.querySelector('.upload-section').style.display = 'none';

    errorSection.style.display = 'block';
    document.getElementById('errorText').textContent = message;
}

function resetAnalyzer() {
    document.querySelector('.upload-section').style.display = 'block';
    progressSection.style.display = 'none';
    resultsSection.style.display = 'none';
    errorSection.style.display = 'none';
    fileInput.value = '';
    currentResults = null;
}

function copyJSON() {
    const jsonText = JSON.stringify(currentResults, null, 2);
    navigator.clipboard.writeText(jsonText).then(() => {
        const btn = document.querySelector('.copy-btn');
        const originalText = btn.textContent;
        btn.textContent = 'Copied!';
        setTimeout(() => {
            btn.textContent = originalText;
        }, 2000);
    });
}
