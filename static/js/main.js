class API {
    static async uploadImage(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch('/api/upload/image', {
            method: 'POST',
            body: formData
        });

        return await response.json();
    }

    static async uploadReplacement(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch('/api/upload/replacement', {
            method: 'POST',
            body: formData
        });

        return await response.json();
    }

    static async selectRegion(data) {
        const response = await fetch('/api/replace/select-region', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });

        return await response.json();
    }

    static async replaceRegion(data) {
        const response = await fetch('/api/replace/replace-region', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });

        return await response.json();
    }

    static async convertFormat(filepath, targetPicks) {
        const response = await fetch('/api/format/convert-loom', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({filepath, target_picks: targetPicks})
        });

        return await response.json();
    }

    static async exportBMP(filepath, bitDepth) {
        const endpoint = `/api/export/bmp-${bitDepth}bit`;
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({filepath})
        });

        return await response.json();
    }

    static async exportPunchcard(filepath) {
        const response = await fetch('/api/export/punchcard', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({filepath})
        });

        return await response.json();
    }
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'error' ? '#e74c3c' : type === 'success' ? '#27ae60' : '#3498db'};
        color: white;
        border-radius: 4px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        z-index: 9999;
        animation: slideIn 0.3s ease-out;
    `;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

window.API = API;
window.showNotification = showNotification;
