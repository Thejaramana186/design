class ImageEditor {
    constructor() {
        this.mainCanvas = document.getElementById('mainCanvas');
        this.selectionCanvas = document.getElementById('selectionCanvas');
        this.mainCtx = this.mainCanvas.getContext('2d');
        this.selectionCtx = this.selectionCanvas.getContext('2d');

        this.currentImage = null;
        this.currentImagePath = null;
        this.replacementImage = null;
        this.replacementPath = null;
        this.selectionMask = null;
        this.selectionBounds = null;

        this.currentTool = 'select';
        this.isDrawing = false;
        this.selectionPoints = [];

        this.init();
    }

    init() {
        const imagePath = sessionStorage.getItem('currentImage');
        if (imagePath) {
            this.loadImage(imagePath);
        }

        this.setupEventListeners();
    }

    setupEventListeners() {
        document.getElementById('selectTool').addEventListener('click', () => this.setTool('select'));
        document.getElementById('magicSelectTool').addEventListener('click', () => this.setTool('magic'));
        document.getElementById('replaceTool').addEventListener('click', () => this.replaceTool());
        document.getElementById('cloneTool').addEventListener('click', () => this.setTool('clone'));

        document.getElementById('loadReplacementBtn').addEventListener('click', () => {
            document.getElementById('replacementInput').click();
        });

        document.getElementById('replacementInput').addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.loadReplacementImage(e.target.files[0]);
            }
        });

        document.getElementById('convertFormatBtn').addEventListener('click', () => this.convertFormat());
        document.getElementById('export1bitBtn').addEventListener('click', () => this.exportBMP(1));
        document.getElementById('export8bitBtn').addEventListener('click', () => this.exportBMP(8));
        document.getElementById('export24bitBtn').addEventListener('click', () => this.exportBMP(24));
        document.getElementById('exportPunchcardBtn').addEventListener('click', () => this.exportPunchcard());

        this.mainCanvas.addEventListener('mousedown', (e) => this.handleMouseDown(e));
        this.mainCanvas.addEventListener('mousemove', (e) => this.handleMouseMove(e));
        this.mainCanvas.addEventListener('mouseup', (e) => this.handleMouseUp(e));
    }

    setTool(tool) {
        this.currentTool = tool;
        document.querySelectorAll('.tool-btn').forEach(btn => btn.classList.remove('active'));
        document.getElementById(tool + 'Tool').classList.add('active');
    }

    loadImage(path) {
        const img = new Image();
        img.onload = () => {
            this.currentImage = img;
            this.currentImagePath = path;
            this.mainCanvas.width = img.width;
            this.mainCanvas.height = img.height;
            this.selectionCanvas.width = img.width;
            this.selectionCanvas.height = img.height;
            this.mainCtx.drawImage(img, 0, 0);
            showNotification('Image loaded', 'success');
        };
        img.src = '/' + path;
    }

    async loadReplacementImage(file) {
        try {
            const result = await API.uploadReplacement(file);
            if (result.success) {
                this.replacementPath = result.path;
                const img = new Image();
                img.onload = () => {
                    this.replacementImage = img;
                    document.getElementById('replacementPreview').innerHTML =
                        `<img src="/${result.path}" alt="Replacement">`;
                    showNotification('Replacement image loaded', 'success');
                };
                img.src = '/' + result.path;
            }
        } catch (error) {
            showNotification('Failed to load replacement image', 'error');
        }
    }

    handleMouseDown(e) {
        this.isDrawing = true;
        const rect = this.mainCanvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        if (this.currentTool === 'select') {
            this.selectionPoints = [{x, y}];
        } else if (this.currentTool === 'magic') {
            this.magicSelect(x, y);
        }
    }

    handleMouseMove(e) {
        if (!this.isDrawing || this.currentTool !== 'select') return;

        const rect = this.mainCanvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        this.selectionPoints.push({x, y});
        this.drawSelection();
    }

    handleMouseUp(e) {
        if (this.isDrawing && this.currentTool === 'select') {
            this.finalizeSelection();
        }
        this.isDrawing = false;
    }

    drawSelection() {
        this.selectionCtx.clearRect(0, 0, this.selectionCanvas.width, this.selectionCanvas.height);
        this.selectionCtx.strokeStyle = '#3498db';
        this.selectionCtx.lineWidth = 2;
        this.selectionCtx.setLineDash([5, 5]);

        this.selectionCtx.beginPath();
        this.selectionCtx.moveTo(this.selectionPoints[0].x, this.selectionPoints[0].y);

        for (let i = 1; i < this.selectionPoints.length; i++) {
            this.selectionCtx.lineTo(this.selectionPoints[i].x, this.selectionPoints[i].y);
        }

        this.selectionCtx.closePath();
        this.selectionCtx.stroke();
    }

    async finalizeSelection() {
        if (this.selectionPoints.length < 3) return;

        try {
            const coordinates = this.selectionPoints.map(p => [p.x, p.y]);
            const result = await API.selectRegion({
                filepath: this.currentImagePath,
                type: 'polygon',
                coordinates: coordinates,
                feather: parseInt(document.getElementById('featherSlider').value)
            });

            if (result.success) {
                this.selectionMask = result.mask_path;
                this.selectionBounds = result.bounds;
                showNotification('Region selected', 'success');
            }
        } catch (error) {
            showNotification('Selection failed', 'error');
        }
    }

    async magicSelect(x, y) {
        try {
            const result = await API.selectRegion({
                filepath: this.currentImagePath,
                type: 'magic',
                seed_point: [Math.floor(x), Math.floor(y)],
                tolerance: 30,
                feather: parseInt(document.getElementById('featherSlider').value)
            });

            if (result.success) {
                this.selectionMask = result.mask_path;
                this.selectionBounds = result.bounds;
                showNotification('Magic selection complete', 'success');
            }
        } catch (error) {
            showNotification('Magic selection failed', 'error');
        }
    }

    async replaceTool() {
        if (!this.selectionMask) {
            showNotification('Please select a region first', 'error');
            return;
        }

        if (!this.replacementImage) {
            showNotification('Please load a replacement image first', 'error');
            return;
        }

        try {
            const result = await API.replaceRegion({
                base_filepath: this.currentImagePath,
                replacement_filepath: this.replacementPath,
                mask_filepath: this.selectionMask,
                blend_edges: true,
                feather_amount: parseInt(document.getElementById('featherSlider').value)
            });

            if (result.success) {
                this.loadImage(result.path);
                this.currentImagePath = result.path;
                showNotification('Region replaced successfully', 'success');
            }
        } catch (error) {
            showNotification('Replacement failed', 'error');
        }
    }

    async convertFormat() {
        const targetPicks = parseInt(document.getElementById('formatSelect').value);

        try {
            const result = await API.convertFormat(this.currentImagePath, targetPicks);
            if (result.success) {
                this.loadImage(result.path);
                this.currentImagePath = result.path;
                showNotification(`Converted to ${targetPicks} picks format`, 'success');
            }
        } catch (error) {
            showNotification('Format conversion failed', 'error');
        }
    }

    async exportBMP(bitDepth) {
        try {
            const result = await API.exportBMP(this.currentImagePath, bitDepth);
            if (result.success) {
                window.open('/api/export/download/' + result.path.split('/').pop());
                showNotification(`Exported as ${bitDepth}-bit BMP`, 'success');
            }
        } catch (error) {
            showNotification('Export failed', 'error');
        }
    }

    async exportPunchcard() {
        try {
            const result = await API.exportPunchcard(this.currentImagePath);
            if (result.success) {
                showNotification('Punchcard files generated', 'success');
                window.open('/api/export/download/' + result.visual_path.split('/').pop());
            }
        } catch (error) {
            showNotification('Punchcard export failed', 'error');
        }
    }
}

const editor = new ImageEditor();
