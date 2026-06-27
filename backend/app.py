# backend/app.py

from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
import uvicorn
import os
import sys
import json
import numpy as np
from pathlib import Path
import tempfile
import shutil
import traceback
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.predictor import DeepfakePredictor, convert_to_python_types
from backend.config import API_CONFIG, TEMP_DIR, PROJECT_DIR

# Initialize FastAPI app
app = FastAPI(
    title="Adaptive Deepfake Audio Detection API",
    description="API for detecting deepfake audio using CNN-BiLSTM with One-Shot Learning",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files - FIXED
frontend_dir = PROJECT_DIR / "frontend"
if frontend_dir.exists():
    # Mount CSS directory
    css_dir = frontend_dir / "css"
    if css_dir.exists():
        app.mount("/static/css", StaticFiles(directory=str(css_dir)), name="css")
    
    # Mount JS directory
    js_dir = frontend_dir / "js"
    if js_dir.exists():
        app.mount("/static/js", StaticFiles(directory=str(js_dir)), name="js")
    
    # Mount images if exists
    images_dir = frontend_dir / "images"
    if images_dir.exists():
        app.mount("/static/images", StaticFiles(directory=str(images_dir)), name="images")
    
    print(f"[Setup] Frontend directory: {frontend_dir}")
    print(f"[Setup] CSS mounted: {css_dir.exists()}")
    print(f"[Setup] JS mounted: {js_dir.exists()}")

# Initialize predictor
predictor = None

# Extended list of allowed audio formats
ALLOWED_EXTENSIONS = [
    '.wav', '.wave',  # WAV
    '.mp3',  # MP3
    '.flac',  # FLAC
    '.ogg', '.oga',  # OGG
    '.m4a', '.mp4', '.aac',  # AAC/M4A
    '.weba', '.webm',  # WebM/WebA (browser recording)
    '.opus',  # Opus
    '.wma',  # WMA
    '.aiff', '.aif',  # AIFF
]


@app.on_event("startup")
async def startup_event():
    """Initialize models on startup."""
    global predictor
    print("\n" + "="*60)
    print("INITIALIZING DEEPFAKE DETECTION SYSTEM")
    print("="*60)
    predictor = DeepfakePredictor()
    print("="*60)
    print("✓ System ready!")
    print(f"✓ Supported formats: {', '.join(ALLOWED_EXTENSIONS)}")
    print("="*60 + "\n")


def create_json_response(data):
    """Create JSON response with proper serialization."""
    serialized = convert_to_python_types(data)
    return JSONResponse(content=serialized)


def is_valid_audio_extension(filename):
    """Check if file has valid audio extension."""
    ext = Path(filename).suffix.lower()
    return ext in ALLOWED_EXTENSIONS


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main page."""
    index_path = frontend_dir / "index.html"
    if index_path.exists():
        return HTMLResponse(content=index_path.read_text(encoding='utf-8'))
    return HTMLResponse(content="""
        <html>
            <head><title>Deepfake Audio Detection API</title></head>
            <body>
                <h1>🎵 Deepfake Audio Detection API</h1>
                <p>API is running. Visit <a href="/docs">/docs</a> for documentation.</p>
                <p>⚠️ Frontend not found at: """ + str(frontend_dir) + """</p>
            </body>
        </html>
    """)


@app.get("/detect", response_class=HTMLResponse)
async def detect_page():
    """Serve the detection page."""
    detect_path = frontend_dir / "detect.html"
    if detect_path.exists():
        return HTMLResponse(content=detect_path.read_text(encoding='utf-8'))
    
    # Return embedded detection page
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Audio Detection - Deepfake Detector</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding-top: 80px; }
        .container { max-width: 900px; }
        .card { border-radius: 15px; box-shadow: 0 10px 40px rgba(0,0,0,0.2); }
        .prediction-badge { padding: 20px 40px; border-radius: 10px; font-size: 2em; font-weight: bold; margin: 20px 0; }
        .prediction-badge.real { background: linear-gradient(135deg, #51cf66, #37b24d); color: white; }
        .prediction-badge.fake { background: linear-gradient(135deg, #ff6b6b, #ee5a6f); color: white; }
        .progress { height: 30px; border-radius: 15px; }
        .progress-bar { transition: width 0.8s ease; }
    </style>
</head>
<body>
    <nav class="navbar navbar-dark bg-dark fixed-top">
        <div class="container">
            <a class="navbar-brand" href="/"><i class="fas fa-shield-alt me-2"></i>Deepfake Detector</a>
            <div>
                <a href="/" class="btn btn-sm btn-outline-light me-2">Home</a>
                <a href="/docs" class="btn btn-sm btn-outline-light">API Docs</a>
            </div>
        </div>
    </nav>

    <div class="container">
        <div class="card">
            <div class="card-body p-5">
                <h1 class="text-center mb-4">🎵 Audio Deepfake Detection</h1>
                
                <div class="mb-4">
                    <input type="file" class="form-control" id="audioFile" accept="audio/*">
                    <div class="form-check mt-3">
                        <input class="form-check-input" type="checkbox" id="ensembleMode" checked>
                        <label class="form-check-label" for="ensembleMode">
                            Use Ensemble Mode (recommended)
                        </label>
                    </div>
                    <button class="btn btn-primary btn-lg w-100 mt-3" onclick="analyzeAudio()">
                        <i class="fas fa-microphone me-2"></i>Analyze Audio
                    </button>
                </div>

                <div id="loading" class="text-center d-none">
                    <div class="spinner-border text-primary" role="status"></div>
                    <p class="mt-2">Analyzing audio...</p>
                </div>

                <div id="results" class="d-none">
                    <div class="text-center">
                        <div id="predictionBadge" class="prediction-badge"></div>
                        <p class="lead">Confidence: <span id="confidenceValue"></span></p>
                    </div>
                    
                    <div class="row mt-4">
                        <div class="col-6">
                            <label>Real: <span id="realPercent"></span></label>
                            <div class="progress">
                                <div id="realBar" class="progress-bar bg-success" style="width: 0%"></div>
                            </div>
                        </div>
                        <div class="col-6">
                            <label>Fake: <span id="fakePercent"></span></label>
                            <div class="progress">
                                <div id="fakeBar" class="progress-bar bg-danger" style="width: 0%"></div>
                            </div>
                        </div>
                    </div>

                    <div id="modelPredictions" class="mt-4"></div>
                </div>

                <div id="error" class="alert alert-danger d-none"></div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        async function analyzeAudio() {
            const fileInput = document.getElementById('audioFile');
            const file = fileInput.files[0];
            if (!file) {
                alert('Please select an audio file');
                return;
            }

            const useEnsemble = document.getElementById('ensembleMode').checked;
            const endpoint = useEnsemble ? '/predict/ensemble' : '/predict';

            document.getElementById('loading').classList.remove('d-none');
            document.getElementById('results').classList.add('d-none');
            document.getElementById('error').classList.add('d-none');

            try {
                const formData = new FormData();
                formData.append('file', file);

                const response = await fetch(endpoint, {
                    method: 'POST',
                    body: formData
                });

                const result = await response.json();

                if (!response.ok || !result.success) {
                    throw new Error(result.detail || result.error || 'Analysis failed');
                }

                displayResults(result);
            } catch (error) {
                document.getElementById('error').textContent = error.message;
                document.getElementById('error').classList.remove('d-none');
            } finally {
                document.getElementById('loading').classList.add('d-none');
            }
        }

        function displayResults(result) {
            const prediction = result.ensemble_prediction || result.prediction;
            const confidence = result.ensemble_confidence || result.confidence;
            const isFake = prediction.toLowerCase() === 'fake';

            document.getElementById('predictionBadge').textContent = isFake ? '⚠️ FAKE' : '✓ REAL';
            document.getElementById('predictionBadge').className = 'prediction-badge ' + (isFake ? 'fake' : 'real');
            document.getElementById('confidenceValue').textContent = (confidence * 100).toFixed(1) + '%';

            let realProb, fakeProb;
            if (result.probabilities) { 
                realProb = (result.probabilities.real * 100).toFixed(1);
                fakeProb = (result.probabilities.fake * 100).toFixed(1);
            } else {
                if (isFake) {
                    fakeProb = (confidence * 100).toFixed(1);
                    realProb = (100 - parseFloat(fakeProb)).toFixed(1);
                } else {
                    realProb = (confidence * 100).toFixed(1);
                    fakeProb = (100 - parseFloat(realProb)).toFixed(1);
                }
            }

            document.getElementById('realPercent').textContent = realProb + '%';
            document.getElementById('fakePercent').textContent = fakeProb + '%';
            document.getElementById('realBar').style.width = realProb + '%';
            document.getElementById('fakeBar').style.width = fakeProb + '%';

            if (result.predictions) {
                let html = '<h5>Model Breakdown</h5><table class="table table-sm"><thead><tr><th>Model</th><th>Prediction</th><th>Confidence</th></tr></thead><tbody>';
                for (const [model, pred] of Object.entries(result.predictions)) {
                    html += `<tr><td>${model}</td><td><span class="badge bg-${pred.prediction.toLowerCase() === 'fake' ? 'danger' : 'success'}">${pred.prediction}</span></td><td>${(pred.confidence * 100).toFixed(1)}%</td></tr>`;
                }
                html += '</tbody></table>';
                document.getElementById('modelPredictions').innerHTML = html;
            }

            document.getElementById('results').classList.remove('d-none');
        }
    </script>
</body>
</html>
    """)


@app.get("/adaptive", response_class=HTMLResponse)
async def adaptive_page():
    """Serve the adaptive learning page."""
    adaptive_path = frontend_dir / "adaptive.html"
    if adaptive_path.exists():
        return HTMLResponse(content=adaptive_path.read_text(encoding='utf-8'))
    return HTMLResponse(content="""
        <html>
            <head>
                <title>Adaptive Learning</title>
                <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            </head>
            <body>
                <div class="container mt-5">
                    <h1>Adaptive Learning</h1>
                    <p>This feature allows the model to learn from new examples.</p>
                    <p><a href="/" class="btn btn-primary">Back to Home</a></p>
                </div>
            </body>
        </html>
    """)


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """Serve favicon."""
    favicon_path = frontend_dir / "favicon.ico"
    if favicon_path.exists():
        return FileResponse(favicon_path)
    return JSONResponse({"message": "No favicon"}, status_code=404)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return create_json_response({
        "status": "healthy",
        "model_loaded": predictor is not None and predictor.model is not None,
        "supported_formats": ALLOWED_EXTENSIONS
    })


@app.post("/predict")
async def predict_audio(file: UploadFile = File(...)):
    """Predict if audio is real or deepfake."""
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    print(f"\n[API] Received file: {file.filename}")
    print(f"[API] Content type: {file.content_type}")
    
    # Validate file extension
    if not is_valid_audio_extension(file.filename):
        file_ext = Path(file.filename).suffix.lower()
        print(f"[API] Invalid extension: {file_ext}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{file_ext}'. Supported formats: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Generate temp file path
    temp_path = TEMP_DIR / f"upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    
    try:
        # Read file content
        content = await file.read()
        print(f"[API] File size: {len(content)} bytes")
        
        if len(content) == 0:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
        
        # Save to temp file
        with open(temp_path, "wb") as buffer:
            buffer.write(content)
        
        print(f"[API] Saved to: {temp_path}")
        
        # Get prediction
        result = predictor.predict(str(temp_path))
        
        print(f"[API] Prediction result: {result.get('success', False)}")
        
        if not result['success']:
            error_msg = result.get('error', 'Prediction failed')
            print(f"[API] Error: {error_msg}")
            raise HTTPException(status_code=400, detail=error_msg)
        
        return create_json_response(result)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[API] Exception: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # Cleanup
        if temp_path.exists():
            try:
                os.unlink(temp_path)
                print(f"[API] Cleaned up temp file")
            except Exception as e:
                print(f"[API] Cleanup error: {e}")


@app.post("/predict/ensemble")
async def predict_ensemble(file: UploadFile = File(...)):
    """Ensemble prediction combining main model and adaptive networks."""
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    if not is_valid_audio_extension(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Supported formats: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    temp_path = TEMP_DIR / f"ensemble_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    
    try:
        content = await file.read()
        with open(temp_path, "wb") as buffer:
            buffer.write(content)
        
        result = predictor.ensemble_predict(str(temp_path))
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error', 'Prediction failed'))
        
        return create_json_response(result)
        
    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        if temp_path.exists():
            try:
                os.unlink(temp_path)
            except:
                pass


@app.post("/live-detect")
async def live_detect(file: UploadFile = File(...)):
    """Detect deepfake from live microphone recording."""
    return await predict_audio(file)


@app.post("/adapt-model")
async def adapt_model(
    file: UploadFile = File(...),
    true_label: str = Form(...),
    generator_name: str = Form(None)
):
    """Adapt the model using one-shot learning."""
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    if true_label.lower() not in ['real', 'fake']:
        raise HTTPException(status_code=400, detail="Label must be 'real' or 'fake'")
    
    if not is_valid_audio_extension(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Supported formats: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    temp_path = TEMP_DIR / f"adapt_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
    
    try:
        content = await file.read()
        with open(temp_path, "wb") as buffer:
            buffer.write(content)
        
        result = predictor.adapt_model(str(temp_path), true_label, generator_name)
        
        return create_json_response(result)
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        if temp_path.exists():
            try:
                os.unlink(temp_path)
            except:
                pass


@app.get("/adaptation-status")
async def get_adaptation_status():
    """Get current adaptation status and history."""
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        status = predictor.get_adaptation_status()
        return create_json_response(status)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/feedback")
async def submit_feedback(
    prediction: str = Form(...),
    actual_label: str = Form(...),
    confidence: float = Form(...),
    generator_name: str = Form(None),
    notes: str = Form(None)
):
    """Log user feedback for incorrect predictions."""
    try:
        feedback_log = {
            'timestamp': datetime.now().isoformat(),
            'prediction': prediction,
            'actual_label': actual_label,
            'confidence': confidence,
            'generator_name': generator_name,
            'notes': notes
        }
        
        # Append to feedback log file
        feedback_file = PROJECT_DIR / 'feedback_log.jsonl'
        
        with open(feedback_file, 'a') as f:
            f.write(json.dumps(feedback_log) + '\n')
        
        print(f"[API] Feedback logged: {prediction} → {actual_label}")
        
        return create_json_response({
            'success': True,
            'message': 'Feedback recorded successfully'
        })
        
    except Exception as e:
        print(f"[API] Feedback error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/batch-predict")
async def batch_predict(files: list[UploadFile] = File(...)):
    """Batch prediction for multiple audio files."""
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    results = []
    
    for file in files:
        temp_path = TEMP_DIR / f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
        
        try:
            if not is_valid_audio_extension(file.filename):
                results.append({
                    'filename': file.filename,
                    'success': False,
                    'error': 'Invalid file format'
                })
                continue
            
            content = await file.read()
            with open(temp_path, "wb") as buffer:
                buffer.write(content)
            
            result = predictor.predict(str(temp_path))
            result['filename'] = file.filename
            results.append(result)
            
        except Exception as e:
            results.append({
                'filename': file.filename,
                'success': False,
                'error': str(e)
            })
        
        finally:
            if temp_path.exists():
                try:
                    os.unlink(temp_path)
                except:
                    pass
    
    return create_json_response({'results': results})


@app.get("/api/info")
async def api_info():
    """Get API information and available endpoints."""
    return create_json_response({
        "name": "Adaptive Deepfake Audio Detection API",
        "version": "1.0.0",
        "endpoints": {
            "/predict": "POST - Predict if audio is real or fake",
            "/predict/ensemble": "POST - Ensemble prediction",
            "/live-detect": "POST - Live microphone detection",
            "/adapt-model": "POST - One-shot learning adaptation",
            "/adaptation-status": "GET - Get adaptation status",
            "/feedback": "POST - Submit feedback on predictions",
            "/batch-predict": "POST - Batch prediction"
        },
        "supported_formats": ALLOWED_EXTENSIONS,
        "max_file_size": f"{API_CONFIG['max_file_size'] / (1024*1024):.0f}MB"
    })


def run_server():
    """Run the FastAPI server."""
    uvicorn.run(
        "backend.app:app",
        host=API_CONFIG['host'],
        port=API_CONFIG['port'],
        reload=API_CONFIG['debug']
    )


if __name__ == "__main__":
    run_server()