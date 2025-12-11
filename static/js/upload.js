let selectedFile = null;

const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadBtn = document.getElementById('uploadBtn');

uploadArea.addEventListener('click', () => fileInput.click());

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.style.borderColor = '#3498db';
    uploadArea.style.background = '#f8f9fa';
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.style.borderColor = '#ccc';
    uploadArea.style.background = 'white';
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.style.borderColor = '#ccc';
    uploadArea.style.background = 'white';

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect(files[0]);
    }
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileSelect(e.target.files[0]);
    }
});

function handleFileSelect(file) {
    if (!file.type.startsWith('image/')) {
        showNotification('Please select an image file', 'error');
        return;
    }

    selectedFile = file;

    const reader = new FileReader();
    reader.onload = (e) => {
        uploadArea.innerHTML = `
            <img src="${e.target.result}" style="max-width: 100%; max-height: 300px; border-radius: 4px;">
            <p style="margin-top: 1rem;">${file.name}</p>
        `;
    };
    reader.readAsDataURL(file);

    showNotification('Image loaded successfully', 'success');
}

uploadBtn.addEventListener('click', async () => {
    if (!selectedFile) {
        showNotification('Please select an image first', 'error');
        return;
    }

    uploadBtn.textContent = 'Uploading...';
    uploadBtn.disabled = true;

    try {
        const result = await API.uploadImage(selectedFile);

        if (result.success) {
            sessionStorage.setItem('currentImage', result.path);
            sessionStorage.setItem('imageFilename', result.filename);
            window.location.href = '/editor';
        } else {
            showNotification(result.error || 'Upload failed', 'error');
        }
    } catch (error) {
        showNotification('Upload failed: ' + error.message, 'error');
    } finally {
        uploadBtn.textContent = 'Open in Editor';
        uploadBtn.disabled = false;
    }
});
