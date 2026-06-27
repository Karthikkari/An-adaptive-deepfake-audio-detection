// frontend/js/script.js

// ============================================================================
// Configuration
// ============================================================================

const API_URL = 'http://localhost:8000';

// Global variables
let selectedFile = null;
let mediaRecorder = null;
let audioChunks = [];
let recordingInterval = null;
let recordingSeconds = 0;
let currentPrediction = null;

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('🎵 Adaptive Deepfake Detector Initialized');
    
    initializeEventListeners();
    checkAPIStatus();
    
    if (window.location.pathname.includes('adaptive.html')) {
        loadAdaptationStatus();
    }
    
    if (document.querySelector('.waveform-bar')) {
        animateWaveform();
    }
    
    addPageAnimations();
});

// ============================================================================
// Event Listeners
// ============================================================================

function initializeEventListeners() {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const removeFile = document.getElementById('removeFile');
    const analyzeBtn = document.getElementById('analyzeBtn');
    
    if (dropZone && fileInput) {
        dropZone.addEventListener('click', function() { fileInput.click(); });
        dropZone.addEventListener('dragover', handleDragOver);
        dropZone.addEventListener('dragleave', handleDragLeave);
        dropZone.addEventListener('drop', handleDrop);
        fileInput.addEventListener('change', handleFileSelect);
    }
    
    if (removeFile) {
        removeFile.addEventListener('click', clearFile);
    }
    
    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', analyzeAudio);
    }
    
    const recordBtn = document.getElementById('recordBtn');
    if (recordBtn) {
        recordBtn.addEventListener('click', toggleRecording);
    }
    
    const fetchUrlBtn = document.getElementById('fetchUrl');
    if (fetchUrlBtn) {
        fetchUrlBtn.addEventListener('click', fetchAudioFromUrl);
    }
    
    const adaptForm = document.getElementById('adaptForm');
    if (adaptForm) {
        adaptForm.addEventListener('submit', handleAdaptSubmit);
    }
    
    const refreshStatus = document.getElementById('refreshStatus');
    if (refreshStatus) {
        refreshStatus.addEventListener('click', loadAdaptationStatus);
    }
}

// ============================================================================
// API Status
// ============================================================================

async function checkAPIStatus() {
    try {
        const response = await fetch(API_URL + '/health', { signal: AbortSignal.timeout(5000) });
        const data = await response.json();
        
        if (data.status === 'healthy') {
            console.log('✓ API Connected');
        }
    } catch (error) {
        console.error('✗ API Connection Failed - Make sure server is running: python main.py');
    }
}

// ============================================================================
// File Handling
// ============================================================================

function handleDragOver(e) {
    e.preventDefault();
    e.currentTarget.classList.add('drag-over');
}

function handleDragLeave(e) {
    e.currentTarget.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    e.currentTarget.classList.remove('drag-over');
    if (e.dataTransfer.files.length > 0) {
        handleFile(e.dataTransfer.files[0]);
    }
}

function handleFileSelect(e) {
    if (e.target.files[0]) {
        handleFile(e.target.files[0]);
    }
}

function handleFile(file) {
    const validExtensions = /\.(wav|mp3|flac|ogg|m4a|weba|webm|opus|aac|wma|aiff|aif)$/i;
    
    if (!file.type.startsWith('audio/') && !file.name.match(validExtensions)) {
        showError('Invalid file type. Please upload an audio file.');
        return;
    }
    
    if (file.size > 50 * 1024 * 1024) {
        showError('File too large. Maximum size is 50MB.');
        return;
    }
    
    selectedFile = file;
    
    const fileSize = (file.size / 1024).toFixed(2);
    document.getElementById('fileName').textContent = file.name + ' (' + fileSize + ' KB)';
    document.getElementById('fileInfo').classList.remove('d-none');
    document.getElementById('analyzeBtn').disabled = false;
    
    console.log('✓ File:', file.name, fileSize + 'KB', file.type);
}

function clearFile() {
    selectedFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('fileInfo').classList.add('d-none');
    document.getElementById('analyzeBtn').disabled = true;
}

// ============================================================================
// Recording
// ============================================================================

async function toggleRecording() {
    if (!mediaRecorder || mediaRecorder.state === 'inactive') {
        await startRecording();
    } else {
        stopRecording();
    }
}

async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            audio: { echoCancellation: true, noiseSuppression: true, channelCount: 1 }
        });
        
        let options = {};
        if (MediaRecorder.isTypeSupported('audio/webm')) {
            options.mimeType = 'audio/webm';
        }
        
        mediaRecorder = new MediaRecorder(stream, options);
        audioChunks = [];
        
        mediaRecorder.addEventListener('dataavailable', function(event) {
            audioChunks.push(event.data);
        });
        
        mediaRecorder.addEventListener('stop', function() {
            const mimeType = mediaRecorder.mimeType || 'audio/webm';
            const audioBlob = new Blob(audioChunks, { type: mimeType });
            const audioUrl = URL.createObjectURL(audioBlob);
            
            const audioPlayback = document.getElementById('audioPlayback');
            if (audioPlayback) {
                audioPlayback.src = audioUrl;
                document.getElementById('recordedAudio').classList.remove('d-none');
            }
            
            let ext = '.webm';
            if (mimeType.includes('wav')) ext = '.wav';
            else if (mimeType.includes('weba')) ext = '.weba';
            else if (mimeType.includes('ogg')) ext = '.ogg';
            
            selectedFile = new File([audioBlob], 'recording' + ext, { type: mimeType });
            document.getElementById('analyzeBtn').disabled = false;
            
            console.log('✓ Recording saved:', selectedFile.name, mimeType);
        });
        
        mediaRecorder.start();
        
        document.getElementById('recordBtn').classList.add('recording');
        document.getElementById('recordStatus').textContent = 'Recording...';
        document.getElementById('recordingTime').classList.remove('d-none');
        
        recordingSeconds = 0;
        recordingInterval = setInterval(function() {
            recordingSeconds++;
            var minutes = Math.floor(recordingSeconds / 60);
            var seconds = recordingSeconds % 60;
            document.getElementById('recordTimer').textContent =
                String(minutes).padStart(2, '0') + ':' + String(seconds).padStart(2, '0');
        }, 1000);
        
    } catch (error) {
        showError('Microphone error: ' + error.message);
    }
}

function stopRecording() {
    if (mediaRecorder && mediaRecorder.state === 'recording') {
        mediaRecorder.stop();
        mediaRecorder.stream.getTracks().forEach(function(track) { track.stop(); });
        
        document.getElementById('recordBtn').classList.remove('recording');
        document.getElementById('recordStatus').textContent = 'Recording saved';
        clearInterval(recordingInterval);
        
        setTimeout(function() {
            document.getElementById('recordingTime').classList.add('d-none');
        }, 2000);
    }
}

// ============================================================================
// Audio Analysis - FIXED
// ============================================================================

async function analyzeAudio() {
    if (!selectedFile) {
        showError('Please select or record an audio file first.');
        return;
    }
    
    var useEnsemble = false;
    var ensembleCheckbox = document.getElementById('ensembleMode');
    if (ensembleCheckbox) {
        useEnsemble = ensembleCheckbox.checked;
    }
    
    var endpoint = useEnsemble ? '/predict/ensemble' : '/predict';
    
    console.log('🔍 Analyzing:', selectedFile.name, 'Ensemble:', useEnsemble);
    
    // Show loading
    showLoading();
    
    // Hide feedback section during loading
    var feedbackSection = document.getElementById('feedbackSection');
    if (feedbackSection) {
        feedbackSection.classList.add('d-none');
    }
    
    try {
        var formData = new FormData();
        formData.append('file', selectedFile);
        
        console.log('Sending request to:', API_URL + endpoint);
        
        var response = await fetch(API_URL + endpoint, {
            method: 'POST',
            body: formData
        });
        
        console.log('Response status:', response.status);
        
        // Read response text first
        var responseText = await response.text();
        console.log('Response length:', responseText.length);
        
        // Parse JSON
        var result;
        try {
            result = JSON.parse(responseText);
        } catch (parseError) {
            console.error('JSON parse error:', parseError);
            console.error('Response text:', responseText.substring(0, 500));
            showError('Server returned invalid response. Check server logs.');
            return;
        }
        
        console.log('Result:', result);
        
        if (!response.ok) {
            var errorMsg = result.detail || result.error || 'Server error: ' + response.status;
            showError(errorMsg);
            return;
        }
        
        if (result.success) {
            displayResults(result);
        } else {
            showError(result.error || 'Prediction failed');
        }
        
    } catch (error) {
        console.error('Analysis error:', error);
        showError('Error: ' + error.message + '. Make sure the server is running.');
    }
}

// ============================================================================
// Display Results - FIXED
// ============================================================================

// frontend/js/script.js

function displayResults(result) {
    console.log('📊 Full result object:', result);
    
    // Hide loading
    var loadingState = document.getElementById('loadingState');
    if (loadingState) {
        loadingState.classList.add('d-none');
        loadingState.style.display = 'none';
    }
    
    // Hide other states
    var emptyState = document.getElementById('emptyState');
    if (emptyState) {
        emptyState.classList.add('d-none');
        emptyState.style.display = 'none';
    }
    
    var errorState = document.getElementById('errorState');
    if (errorState) {
        errorState.classList.add('d-none');
        errorState.style.display = 'none';
    }
    
    // Show results
    var resultsState = document.getElementById('resultsState');
    if (resultsState) {
        resultsState.classList.remove('d-none');
        resultsState.style.display = 'block';
    }
    
    // ============================================
    // CRITICAL FIX: Handle both ensemble and single predictions
    // ============================================
    var prediction, confidence, probabilities;
    
    // Check if this is an ensemble prediction
    if (result.ensemble_prediction !== undefined) {
        prediction = result.ensemble_prediction;
        confidence = result.ensemble_confidence;
        console.log('🎯 Ensemble prediction:', prediction, confidence);
    } else {
        prediction = result.prediction;
        confidence = result.confidence;
        console.log('🎯 Single prediction:', prediction, confidence);
    }
    
    // Store for feedback
    currentPrediction = prediction;
    
    // Determine if fake - handle all possible formats
    var isFake = false;
    if (typeof prediction === 'string') {
        var lowerPred = prediction.toLowerCase().trim();
        isFake = (lowerPred === 'fake' || lowerPred === 'deepfake' || lowerPred === '1');
    } else if (typeof prediction === 'number') {
        isFake = (prediction === 1);
    }
    
    console.log('🔍 Is Fake:', isFake, '(from:', prediction, ')');
    
    // ============================================
    // Update prediction badge
    // ============================================
    var predictionLabel = document.getElementById('predictionLabel');
    var predictionBadge = document.getElementById('predictionBadge');
    
    if (predictionLabel) {
        predictionLabel.textContent = isFake ? 'FAKE' : 'REAL';
    }
    
    if (predictionBadge) {
        // Clear all existing classes
        predictionBadge.className = 'prediction-badge';
        // Add the correct class
        predictionBadge.classList.add(isFake ? 'fake' : 'real');
    }
    
    // ============================================
    // Update confidence
    // ============================================
    var confidencePercent = (confidence * 100).toFixed(1);
    var confidenceElem = document.getElementById('confidenceValue');
    if (confidenceElem) {
        confidenceElem.textContent = confidencePercent + '%';
    }
    
    // ============================================
    // Calculate probabilities
    // ============================================
    var realProb, fakeProb;
    
    if (result.probabilities) {
        // Use provided probabilities
        realProb = (result.probabilities.real * 100).toFixed(1);
        fakeProb = (result.probabilities.fake * 100).toFixed(1);
    } else if (result.raw_prediction !== undefined) {
        // Calculate from raw prediction
        // raw_prediction is typically [real_prob, fake_prob]
        if (Array.isArray(result.raw_prediction)) {
            realProb = (result.raw_prediction[0] * 100).toFixed(1);
            fakeProb = (result.raw_prediction[1] * 100).toFixed(1);
        } else {
            // Single value - assume it's fake probability
            fakeProb = (result.raw_prediction * 100).toFixed(1);
            realProb = (100 - parseFloat(fakeProb)).toFixed(1);
        }
    } else {
        // Fallback: use confidence
        if (isFake) {
            fakeProb = confidencePercent;
            realProb = (100 - parseFloat(confidencePercent)).toFixed(1);
        } else {
            realProb = confidencePercent;
            fakeProb = (100 - parseFloat(confidencePercent)).toFixed(1);
        }
    }
    
    console.log('📊 Probabilities - Real:', realProb + '%, Fake:', fakeProb + '%');
    
    // ============================================
    // Update probability bars
    // ============================================
    var realPercentElem = document.getElementById('realPercent');
    var fakePercentElem = document.getElementById('fakePercent');
    var realBarElem = document.getElementById('realBar');
    var fakeBarElem = document.getElementById('fakeBar');
    
    if (realPercentElem) realPercentElem.textContent = realProb + '%';
    if (fakePercentElem) fakePercentElem.textContent = fakeProb + '%';
    
    // Reset bars
    if (realBarElem) {
        realBarElem.style.width = '0%';
        realBarElem.style.transition = 'none';
    }
    if (fakeBarElem) {
        fakeBarElem.style.width = '0%';
        fakeBarElem.style.transition = 'none';
    }
    
    // Animate bars
    setTimeout(function() {
        if (realBarElem) {
            realBarElem.style.transition = 'width 0.8s ease-out';
            realBarElem.style.width = realProb + '%';
        }
        if (fakeBarElem) {
            fakeBarElem.style.transition = 'width 0.8s ease-out';
            fakeBarElem.style.width = fakeProb + '%';
        }
    }, 100);
    
    // ============================================
    // Display ensemble model predictions if available
    // ============================================
    var modelPredictionsDiv = document.getElementById('modelPredictions');
    if (modelPredictionsDiv && result.predictions) {
        var html = '<h5 class="mb-3">📊 Model Breakdown</h5><div class="table-responsive"><table class="table table-sm"><thead><tr><th>Model</th><th>Prediction</th><th>Confidence</th></tr></thead><tbody>';
        
        for (var modelName in result.predictions) {
            var pred = result.predictions[modelName];
            var modelConf = (pred.confidence * 100).toFixed(1);
            var badgeClass = pred.prediction.toLowerCase() === 'fake' ? 'danger' : 'success';
            
            html += '<tr>';
            html += '<td><strong>' + modelName + '</strong></td>';
            html += '<td><span class="badge bg-' + badgeClass + '">' + pred.prediction + '</span></td>';
            html += '<td>' + modelConf + '%</td>';
            html += '</tr>';
        }
        
        html += '</tbody></table></div>';
        modelPredictionsDiv.innerHTML = html;
        modelPredictionsDiv.style.display = 'block';
    }
    
    // ============================================
    // New generator warning
    // ============================================
    var warning = document.getElementById('newGeneratorWarning');
    if (warning) {
        if (isFake && result.potential_new_generator === true) {
            warning.classList.remove('d-none');
        } else {
            warning.classList.add('d-none');
        }
    }
    
    // ============================================
    // Visualizations
    // ============================================
    if (result.visualizations) {
        var spectrogramImg = document.getElementById('spectrogramImg');
        var waveformImg = document.getElementById('waveformImg');
        var mfccImg = document.getElementById('mfccImg');
        
        if (spectrogramImg && result.visualizations.mel_spectrogram) {
            spectrogramImg.src = 'data:image/png;base64,' + result.visualizations.mel_spectrogram;
            spectrogramImg.parentElement.style.display = 'block';
        }
        if (waveformImg && result.visualizations.waveform) {
            waveformImg.src = 'data:image/png;base64,' + result.visualizations.waveform;
            waveformImg.parentElement.style.display = 'block';
        }
        if (mfccImg && result.visualizations.mfcc) {
            mfccImg.src = 'data:image/png;base64,' + result.visualizations.mfcc;
            mfccImg.parentElement.style.display = 'block';
        }
    }
    
    // ============================================
    // Show feedback section
    // ============================================
    var feedbackSection = document.getElementById('feedbackSection');
    if (feedbackSection) {
        feedbackSection.classList.remove('d-none');
        
        var wrongForm = document.getElementById('wrongPredictionForm');
        if (wrongForm) wrongForm.classList.add('d-none');
        
        var feedbackSuccess = document.getElementById('feedbackSuccess');
        if (feedbackSuccess) feedbackSuccess.classList.add('d-none');
    }
    
    // ============================================
    // Log summary
    // ============================================
    console.log('✅ Results displayed successfully');
    console.log('   Prediction:', isFake ? '🚨 FAKE' : '✓ REAL');
    console.log('   Confidence:', confidencePercent + '%');
    console.log('   Real:', realProb + '% | Fake:', fakeProb + '%');
}

// ============================================================================
// Audio Analysis - IMPROVED ERROR HANDLING
// ============================================================================

async function analyzeAudio() {
    if (!selectedFile) {
        showError('Please select or record an audio file first.');
        return;
    }
    
    var useEnsemble = false;
    var ensembleCheckbox = document.getElementById('ensembleMode');
    if (ensembleCheckbox) {
        useEnsemble = ensembleCheckbox.checked;
    }
    
    var endpoint = useEnsemble ? '/predict/ensemble' : '/predict';
    
    console.log('🔍 Starting analysis...');
    console.log('   File:', selectedFile.name);
    console.log('   Size:', (selectedFile.size / 1024).toFixed(2), 'KB');
    console.log('   Endpoint:', endpoint);
    console.log('   Ensemble:', useEnsemble);
    
    showLoading();
    
    // Hide feedback during analysis
    var feedbackSection = document.getElementById('feedbackSection');
    if (feedbackSection) {
        feedbackSection.classList.add('d-none');
    }
    
    try {
        var formData = new FormData();
        formData.append('file', selectedFile);
        
        var startTime = Date.now();
        
        var response = await fetch(API_URL + endpoint, {
            method: 'POST',
            body: formData
        });
        
        var elapsed = ((Date.now() - startTime) / 1000).toFixed(2);
        console.log('⏱️  Response time:', elapsed, 'seconds');
        console.log('   Status:', response.status, response.statusText);
        
        // Get response text first for better error handling
        var responseText = await response.text();
        console.log('   Response length:', responseText.length, 'bytes');
        
        // Try to parse JSON
        var result;
        try {
            result = JSON.parse(responseText);
        } catch (parseError) {
            console.error('❌ JSON Parse Error:', parseError);
            console.error('   Response preview:', responseText.substring(0, 200));
            throw new Error('Server returned invalid JSON response');
        }
        
        console.log('📦 Parsed result:', result);
        
        // Check HTTP status
        if (!response.ok) {
            var errorMsg = result.detail || result.error || 'HTTP ' + response.status;
            throw new Error(errorMsg);
        }
        
        // Check success flag
        if (result.success === false) {
            throw new Error(result.error || 'Analysis failed');
        }
        
        // Display results
        displayResults(result);
        
    } catch (error) {
        console.error('❌ Analysis error:', error);
        console.error('   Stack:', error.stack);
        
        var errorMsg = error.message;
        if (errorMsg.includes('Failed to fetch')) {
            errorMsg = 'Cannot connect to server. Make sure it\'s running: python main.py';
        }
        
        showError(errorMsg);
    }
}
// ============================================================================
// UI Helper Functions - FIXED
// ============================================================================

function showLoading() {
    // Hide all states
    var emptyState = document.getElementById('emptyState');
    var resultsState = document.getElementById('resultsState');
    var errorState = document.getElementById('errorState');
    var loadingState = document.getElementById('loadingState');
    
    if (emptyState) {
        emptyState.classList.add('d-none');
        emptyState.style.display = 'none';
    }
    if (resultsState) {
        resultsState.classList.add('d-none');
        resultsState.style.display = 'none';
    }
    if (errorState) {
        errorState.classList.add('d-none');
        errorState.style.display = 'none';
    }
    
    // Show loading
    if (loadingState) {
        loadingState.classList.remove('d-none');
        loadingState.style.display = 'block';
    }
    
    console.log('Loading state shown');
}

function showError(message) {
    console.error('Error:', message);
    
    // Hide all states
    var loadingState = document.getElementById('loadingState');
    var emptyState = document.getElementById('emptyState');
    var resultsState = document.getElementById('resultsState');
    var errorState = document.getElementById('errorState');
    
    if (loadingState) {
        loadingState.classList.add('d-none');
        loadingState.style.display = 'none';
    }
    if (emptyState) {
        emptyState.classList.add('d-none');
        emptyState.style.display = 'none';
    }
    if (resultsState) {
        resultsState.classList.add('d-none');
        resultsState.style.display = 'none';
    }
    
    // Show error
    var errorMsg = document.getElementById('errorMessage');
    if (errorMsg) {
        errorMsg.textContent = message;
    }
    if (errorState) {
        errorState.classList.remove('d-none');
        errorState.style.display = 'block';
    }
}

// ============================================================================
// Feedback System
// ============================================================================

function submitFeedback(feedbackType) {
    if (feedbackType === 'correct') {
        showFeedbackSuccess('Thank you for confirming! This helps improve our system.');
        
        setTimeout(function() {
            var feedbackSection = document.getElementById('feedbackSection');
            if (feedbackSection) feedbackSection.classList.add('d-none');
        }, 3000);
        
    } else if (feedbackType === 'incorrect') {
        var wrongForm = document.getElementById('wrongPredictionForm');
        if (wrongForm) wrongForm.classList.remove('d-none');
        
        if (currentPrediction === 'Real') {
            var actualFake = document.getElementById('actualFake');
            if (actualFake) actualFake.checked = true;
        } else {
            var actualReal = document.getElementById('actualReal');
            if (actualReal) actualReal.checked = true;
        }
    }
}

async function submitCorrection() {
    var actualLabel = document.querySelector('input[name="actualLabel"]:checked');
    
    if (!actualLabel) {
        alert('Please select the actual label');
        return;
    }
    
    if (!selectedFile) {
        alert('Audio file not available');
        return;
    }
    
    var generatorName = '';
    var genInput = document.getElementById('feedbackGeneratorName');
    if (genInput) generatorName = genInput.value.trim();
    
    try {
        var formData = new FormData();
        formData.append('file', selectedFile);
        formData.append('true_label', actualLabel.value);
        if (generatorName) {
            formData.append('generator_name', generatorName);
        }
        
        var response = await fetch(API_URL + '/adapt-model', {
            method: 'POST',
            body: formData
        });
        
        var result = await response.json();
        
        if (result.success) {
            showFeedbackSuccess(
                'Correction submitted! Model updated to recognize this as ' +
                actualLabel.value.toUpperCase() + '. Thank you!'
            );
            
            var wrongForm = document.getElementById('wrongPredictionForm');
            if (wrongForm) wrongForm.classList.add('d-none');
            
            setTimeout(function() {
                var feedbackSection = document.getElementById('feedbackSection');
                if (feedbackSection) feedbackSection.classList.add('d-none');
            }, 5000);
        } else {
            alert('Failed: ' + (result.error || 'Unknown error'));
        }
        
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

function cancelFeedback() {
    var wrongForm = document.getElementById('wrongPredictionForm');
    if (wrongForm) wrongForm.classList.add('d-none');
}

function showFeedbackSuccess(message) {
    var successDiv = document.getElementById('feedbackSuccess');
    var messageSpan = document.getElementById('feedbackSuccessMessage');
    
    if (successDiv && messageSpan) {
        messageSpan.textContent = message;
        successDiv.classList.remove('d-none');
    }
}

// ============================================================================
// Adaptive Learning Page
// ============================================================================

async function handleAdaptSubmit(e) {
    e.preventDefault();
    
    var fileInput = document.getElementById('adaptFile');
    var trueLabel = document.querySelector('input[name="trueLabel"]:checked');
    
    if (!fileInput || !fileInput.files[0]) {
        alert('Please select a file');
        return;
    }
    
    if (!trueLabel) {
        alert('Please select the true label');
        return;
    }
    
    var generatorName = '';
    var genInput = document.getElementById('generatorName');
    if (genInput) generatorName = genInput.value.trim();
    
    var adaptBtn = document.getElementById('adaptBtn');
    if (adaptBtn) {
        adaptBtn.disabled = true;
        adaptBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Adapting...';
    }
    
    try {
        var formData = new FormData();
        formData.append('file', fileInput.files[0]);
        formData.append('true_label', trueLabel.value);
        if (generatorName) {
            formData.append('generator_name', generatorName);
        }
        
        var response = await fetch(API_URL + '/adapt-model', {
            method: 'POST',
            body: formData
        });
        
        var result = await response.json();
        
        var adaptResult = document.getElementById('adaptResult');
        var adaptAlert = document.getElementById('adaptAlert');
        var adaptMessage = document.getElementById('adaptMessage');
        
        if (adaptResult) adaptResult.classList.remove('d-none');
        
        if (result.success) {
            if (adaptAlert) adaptAlert.className = 'alert alert-success';
            if (adaptMessage) adaptMessage.textContent = '✓ ' + result.message;
            e.target.reset();
            setTimeout(function() { loadAdaptationStatus(); }, 1000);
        } else {
            if (adaptAlert) adaptAlert.className = 'alert alert-danger';
            if (adaptMessage) adaptMessage.textContent = '✗ ' + (result.error || 'Failed');
        }
        
    } catch (error) {
        var adaptResult = document.getElementById('adaptResult');
        var adaptAlert = document.getElementById('adaptAlert');
        var adaptMessage = document.getElementById('adaptMessage');
        
        if (adaptResult) adaptResult.classList.remove('d-none');
        if (adaptAlert) adaptAlert.className = 'alert alert-danger';
        if (adaptMessage) adaptMessage.textContent = '✗ Error: ' + error.message;
        
    } finally {
        if (adaptBtn) {
            adaptBtn.disabled = false;
            adaptBtn.innerHTML = '<i class="fas fa-paper-plane me-2"></i>Submit for Adaptation';
        }
    }
}

async function loadAdaptationStatus() {
    var statusLoading = document.getElementById('statusLoading');
    if (statusLoading) statusLoading.classList.remove('d-none');
    
    try {
        var response = await fetch(API_URL + '/adaptation-status');
        var status = await response.json();
        
        var totalElem = document.getElementById('totalAdaptations');
        if (totalElem) totalElem.textContent = status.total_adaptations || 0;
        
        var knownElem = document.getElementById('knownGenerators');
        if (knownElem) {
            knownElem.textContent = Object.keys(status.known_generators || {}).length;
        }
        
        var table = document.getElementById('generatorsTable');
        if (table) {
            table.innerHTML = '';
            var generators = status.known_generators || {};
            var keys = Object.keys(generators);
            
            if (keys.length === 0) {
                table.innerHTML = '<tr><td colspan="3" class="text-center text-muted">No data</td></tr>';
            } else {
                keys.forEach(function(name) {
                    var info = generators[name];
                    var row = document.createElement('tr');
                    var lastUpdate = info.last_update ? new Date(info.last_update).toLocaleString() : 'N/A';
                    row.innerHTML = '<td>' + name + '</td><td>' + (info.samples || 0) + '</td><td>' + lastUpdate + '</td>';
                    table.appendChild(row);
                });
            }
        }
        
        var historyContainer = document.getElementById('adaptationHistory');
        if (historyContainer) {
            var history = status.adaptation_history || [];
            if (history.length === 0) {
                historyContainer.innerHTML = '<p class="text-muted">No recent adaptations</p>';
            } else {
                var html = '';
                history.forEach(function(item) {
                    var badgeClass = item.label === 1 ? 'danger' : 'success';
                    var labelText = item.label === 1 ? 'Fake' : 'Real';
                    html += '<div class="history-item">';
                    html += '<strong>' + (item.generator || 'Unknown') + '</strong>';
                    html += ' <span class="badge bg-' + badgeClass + ' ms-2">' + labelText + '</span>';
                    html += '<small class="text-muted d-block">' + new Date(item.timestamp).toLocaleString() + '</small>';
                    html += '</div>';
                });
                historyContainer.innerHTML = html;
            }
        }
        
    } catch (error) {
        console.error('Status error:', error);
    } finally {
        if (statusLoading) statusLoading.classList.add('d-none');
    }
}

// ============================================================================
// URL Fetch
// ============================================================================

async function fetchAudioFromUrl() {
    var urlInput = document.getElementById('audioUrl');
    if (!urlInput) return;
    
    var url = urlInput.value.trim();
    if (!url) {
        showError('Please enter a URL');
        return;
    }
    
    try {
        var response = await fetch(url);
        var blob = await response.blob();
        var filename = url.split('/').pop() || 'downloaded-audio.wav';
        selectedFile = new File([blob], filename, { type: 'audio/wav' });
        
        document.getElementById('fileName').textContent = filename;
        document.getElementById('fileInfo').classList.remove('d-none');
        document.getElementById('analyzeBtn').disabled = false;
        
    } catch (error) {
        showError('Error fetching audio: ' + error.message);
    }
}

// ============================================================================
// Animations
// ============================================================================

function animateWaveform() {
    var bars = document.querySelectorAll('.waveform-bar');
    bars.forEach(function(bar, index) {
        setInterval(function() {
            var height = Math.random() * 80 + 20;
            bar.style.height = height + 'px';
        }, 300 + index * 100);
    });
}

function animateNumber(element, start, end, duration, suffix) {
    if (!suffix) suffix = '';
    var range = end - start;
    var increment = range / (duration / 16);
    var current = start;
    
    var timer = setInterval(function() {
        current += increment;
        if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
            current = end;
            clearInterval(timer);
        }
        element.textContent = Math.round(current) + suffix;
    }, 16);
}

function addPageAnimations() {
    if ('IntersectionObserver' in window) {
        var observer = new IntersectionObserver(function(entries) {
            entries.forEach(function(entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('fade-in');
                }
            });
        });
        
        document.querySelectorAll('.feature-card, .timeline-item, .stat-card').forEach(function(el) {
            observer.observe(el);
        });
    }
}

// ============================================================================
// Console
// ============================================================================

console.log('API:', API_URL);
console.log('Version: 1.0.0');