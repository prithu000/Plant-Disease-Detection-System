// ═══════════════════════════════════════════════════════════════
// PlantGuard AI — Application Logic
// ═══════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {
    // ─── Elements ───────────────────────────────────────────
    const fileInput = document.getElementById('file-input');
    const uploadArea = document.getElementById('upload-area');
    const uploadDefault = document.getElementById('upload-default');
    const uploadPreview = document.getElementById('upload-preview');
    const previewImg = document.getElementById('preview-img');
    const uploadBtn = document.getElementById('upload-btn');
    const changeBtn = document.getElementById('change-btn');
    const analyzeBtn = document.getElementById('analyze-btn');
    const analyzeBtnText = analyzeBtn.querySelector('.analyze-btn-text');
    const analyzeBtnLoading = analyzeBtn.querySelector('.analyze-btn-loading');
    const resultsSection = document.getElementById('results-section');
    const uploadSection = document.getElementById('upload-section');
    const heroSection = document.getElementById('hero');
    const scanAgainBtn = document.getElementById('scan-again-btn');
    const navbar = document.getElementById('navbar');

    let selectedFile = null;

    // ─── Particles ──────────────────────────────────────────
    const particlesContainer = document.getElementById('particles');
    if (particlesContainer) {
        for (let i = 0; i < 6; i++) {
            const p = document.createElement('div');
            p.classList.add('particle');
            const size = Math.random() * 200 + 80;
            p.style.width = size + 'px';
            p.style.height = size + 'px';
            p.style.left = Math.random() * 100 + '%';
            p.style.top = Math.random() * 100 + '%';
            p.style.animationDelay = Math.random() * 10 + 's';
            p.style.animationDuration = (Math.random() * 15 + 15) + 's';
            particlesContainer.appendChild(p);
        }
    }

    // ─── Navbar Scroll ──────────────────────────────────────
    window.addEventListener('scroll', () => {
        navbar.classList.toggle('scrolled', window.scrollY > 50);
    });

    // ─── File Upload ────────────────────────────────────────
    uploadBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });

    uploadArea.addEventListener('click', () => {
        if (!selectedFile) fileInput.click();
    });

    changeBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });

    // Drag & Drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        if (e.dataTransfer.files.length) handleFile(e.dataTransfer.files[0]);
    });

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length) handleFile(fileInput.files[0]);
    });

    function handleFile(file) {
        const allowed = ['image/png', 'image/jpeg', 'image/webp', 'image/bmp'];
        if (!allowed.includes(file.type)) {
            alert('Please upload a valid image (PNG, JPG, WEBP, BMP)');
            return;
        }
        selectedFile = file;
        const reader = new FileReader();
        reader.onload = (e) => {
            previewImg.src = e.target.result;
            uploadDefault.classList.add('hidden');
            uploadPreview.classList.remove('hidden');
            analyzeBtn.classList.remove('hidden');
        };
        reader.readAsDataURL(file);
    }

    // ─── Analyze ────────────────────────────────────────────
    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile) return;

        // Loading state
        analyzeBtn.disabled = true;
        analyzeBtnText.classList.add('hidden');
        analyzeBtnLoading.classList.remove('hidden');

        const formData = new FormData();
        formData.append('file', selectedFile);

        try {
            const res = await fetch('/predict', { method: 'POST', body: formData });
            const data = await res.json();

            if (data.error) {
                alert('Error: ' + data.error);
                return;
            }

            displayResults(data);
        } catch (err) {
            alert('Something went wrong. Please try again.');
            console.error(err);
        } finally {
            analyzeBtn.disabled = false;
            analyzeBtnText.classList.remove('hidden');
            analyzeBtnLoading.classList.add('hidden');
        }
    });

    // ─── Display Results ────────────────────────────────────
    function displayResults(data) {
        const { primary, top3, info } = data;

        // Hide upload, show results
        heroSection.classList.add('hidden');
        uploadSection.classList.add('hidden');
        document.getElementById('features').classList.add('hidden');
        resultsSection.classList.remove('hidden');

        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });

        // Image
        document.getElementById('result-img').src = data.image_url;

        // Badge
        const badge = document.getElementById('result-badge');
        badge.className = 'result-badge ' + (primary.is_healthy ? 'healthy' : 'diseased');
        document.getElementById('result-badge-icon').textContent = primary.is_healthy ? '✅' : '⚠️';
        document.getElementById('result-badge-text').textContent = primary.is_healthy ? 'Healthy' : 'Disease Detected';

        // Crop & Disease
        document.getElementById('diagnosis-crop').textContent = primary.crop;
        const diseaseEl = document.getElementById('diagnosis-disease');
        diseaseEl.textContent = primary.disease;
        diseaseEl.className = 'diagnosis-disease ' + (primary.is_healthy ? 'healthy' : 'diseased');

        // Confidence Ring (SVG circle)
        const conf = primary.confidence;
        document.getElementById('confidence-value').textContent = conf.toFixed(1) + '%';

        // We need an SVG gradient — inject it
        const svg = document.querySelector('.confidence-ring svg');
        if (!svg.querySelector('defs')) {
            const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
            const grad = document.createElementNS('http://www.w3.org/2000/svg', 'linearGradient');
            grad.id = 'ringGrad';
            const s1 = document.createElementNS('http://www.w3.org/2000/svg', 'stop');
            s1.setAttribute('offset', '0%');
            s1.setAttribute('stop-color', '#22c55e');
            const s2 = document.createElementNS('http://www.w3.org/2000/svg', 'stop');
            s2.setAttribute('offset', '100%');
            s2.setAttribute('stop-color', '#06b6d4');
            grad.appendChild(s1);
            grad.appendChild(s2);
            defs.appendChild(grad);
            svg.prepend(defs);
        }

        const ringFill = document.getElementById('ring-fill');
        const circumference = 2 * Math.PI * 35; // r=35
        ringFill.style.strokeDasharray = circumference;
        setTimeout(() => {
            ringFill.style.strokeDashoffset = circumference - (circumference * conf / 100);
        }, 100);

        // Severity
        const severityBadge = document.getElementById('severity-badge');
        const sev = (info.severity || 'Unknown').toLowerCase();
        severityBadge.textContent = info.severity;
        severityBadge.className = 'severity-badge ' + sev;

        // Description
        document.getElementById('info-description').textContent = info.description;

        // Treatment
        const treatmentList = document.getElementById('treatment-list');
        treatmentList.innerHTML = '';
        (info.treatment || []).forEach(t => {
            const li = document.createElement('li');
            li.textContent = t;
            treatmentList.appendChild(li);
        });

        // Top 3 Predictions
        const predList = document.getElementById('predictions-list');
        predList.innerHTML = '';
        top3.forEach((pred, i) => {
            const item = document.createElement('div');
            item.className = 'prediction-item';
            item.innerHTML = `
                <div class="prediction-rank ${i === 0 ? 'rank-1' : ''}">${i + 1}</div>
                <div class="prediction-info">
                    <div class="prediction-name">${pred.crop} — ${pred.disease}</div>
                    <div class="prediction-bar-bg">
                        <div class="prediction-bar" style="width: 0%"></div>
                    </div>
                </div>
                <div class="prediction-conf">${pred.confidence.toFixed(1)}%</div>
            `;
            predList.appendChild(item);

            // Animate bar
            setTimeout(() => {
                item.querySelector('.prediction-bar').style.width = pred.confidence + '%';
            }, 200 + i * 150);
        });
    }

    // ─── Scan Again ─────────────────────────────────────────
    scanAgainBtn.addEventListener('click', () => {
        selectedFile = null;
        fileInput.value = '';
        previewImg.src = '';
        uploadDefault.classList.remove('hidden');
        uploadPreview.classList.add('hidden');
        analyzeBtn.classList.add('hidden');
        resultsSection.classList.add('hidden');
        heroSection.classList.remove('hidden');
        uploadSection.classList.remove('hidden');
        document.getElementById('features').classList.remove('hidden');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
});
