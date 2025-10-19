"""
Face Recognition Web Aplikacija - Diplomski Rad
Detekcija i Prepoznavanje Lica u Realnom Vremenu

Autor: Harun Hubljar
Mentor: Redovni profesor Siniša Tomić
Godina: 2024/2025
"""

from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for, flash, Response
import os
from werkzeug.utils import secure_filename
import json
from datetime import datetime
import cv2
import face_recognition
import numpy as np

from config import Config
from face_recognition_module import FaceRecognitionSystem

# Inicijalizacija Flask aplikacije
app = Flask(__name__)
app.config.from_object(Config)

# Inicijalizacija face recognition sistema
face_system = FaceRecognitionSystem(
    known_faces_folder=app.config['KNOWN_FACES_FOLDER'],
    tolerance=app.config['TOLERANCE'],
    model=app.config['MODEL']
)

# Kreiranje potrebnih foldera
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['KNOWN_FACES_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULTS_FOLDER'], exist_ok=True)


def allowed_file(filename, file_type='image'):
    """Provjera da li je fajl dozvoljen"""
    if file_type == 'image':
        extensions = app.config['ALLOWED_IMAGE_EXTENSIONS']
    elif file_type == 'video':
        extensions = app.config['ALLOWED_VIDEO_EXTENSIONS']
    else:
        extensions = app.config['ALLOWED_IMAGE_EXTENSIONS'] | app.config['ALLOWED_VIDEO_EXTENSIONS']

    return '.' in filename and filename.rsplit('.', 1)[1].lower() in extensions


@app.route('/')
def index():
    """Početna stranica"""
    stats = face_system.get_statistics()
    return render_template('index.html', stats=stats)


@app.route('/upload-image', methods=['GET', 'POST'])
def upload_image():
    """Upload i prepoznavanje lica na slici"""
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Nema fajla u zahtjevu', 'error')
            return redirect(request.url)

        file = request.files['file']

        if file.filename == '':
            flash('Nije izabran fajl', 'error')
            return redirect(request.url)

        if file and allowed_file(file.filename, 'image'):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Procesiranje slike
            result = face_system.process_image(filepath)

            if result['success']:
                flash(f'Pronađeno {result["face_count"]} lica!', 'success')
                return render_template('results_image.html', result=result)
            else:
                flash(result['error'], 'error')
                return redirect(request.url)
        else:
            flash('Nedozvoljena ekstenzija fajla', 'error')
            return redirect(request.url)

    return render_template('upload_image.html')


@app.route('/upload-video', methods=['GET', 'POST'])
def upload_video():
    """Upload videa (samo sačuva, ne procesira)"""
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'Nema fajla u zahtjevu'})

        file = request.files['file']

        if file.filename == '':
            return jsonify({'success': False, 'error': 'Nije izabran fajl'})

        if file and allowed_file(file.filename, 'video'):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            video_id = timestamp
            filename = f"{video_id}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            return jsonify({
                'success': True,
                'message': 'Video uspješno uploadovan',
                'video_id': video_id,
                'filename': filename
            })
        else:
            return jsonify({'success': False, 'error': 'Nedozvoljena ekstenzija fajla'})

    return render_template('upload_video.html')


@app.route('/realtime')
def realtime():
    """Real-time detekcija sa kamere"""
    stats = face_system.get_statistics()
    return render_template('realtime.html', stats=stats)


@app.route('/admin')
def admin():
    """Admin panel za upravljanje poznatim licima"""
    known_people = face_system.get_known_people()
    return render_template('admin.html', known_people=known_people)


@app.route('/admin/add-person', methods=['POST'])
def add_person():
    """Dodavanje nove osobe u bazu poznatih lica"""
    if 'file' not in request.files or 'name' not in request.form:
        return jsonify({'success': False, 'error': 'Nedostaju podaci'})

    file = request.files['file']
    name = request.form['name']

    if file.filename == '':
        return jsonify({'success': False, 'error': 'Nije izabran fajl'})

    if file and allowed_file(file.filename, 'image'):
        filename = secure_filename(f"{name}.jpg")
        filepath = os.path.join(app.config['KNOWN_FACES_FOLDER'], filename)
        file.save(filepath)

        # Reload face recognition sistema sa novim licem
        face_system.load_known_faces()

        return jsonify({'success': True, 'message': f'Osoba {name} uspješno dodana!'})

    return jsonify({'success': False, 'error': 'Nedozvoljena ekstenzija'})


@app.route('/admin/delete-person/<name>', methods=['DELETE'])
def delete_person(name):
    """Brisanje osobe iz baze poznatih lica"""
    filepath = os.path.join(app.config['KNOWN_FACES_FOLDER'], f"{name}.jpg")

    if os.path.exists(filepath):
        os.remove(filepath)
        face_system.load_known_faces()
        return jsonify({'success': True, 'message': f'Osoba {name} obrisana'})

    return jsonify({'success': False, 'error': 'Osoba ne postoji'})


@app.route('/api/stats')
def api_stats():
    """API endpoint za statistiku"""
    stats = face_system.get_statistics()
    return jsonify(stats)


@app.route('/settings')
def settings():
    """Settings stranica"""
    return render_template('settings.html', config=app.config)


@app.route('/api/update-settings', methods=['POST'])
def update_settings():
    """Update postavki sistema"""
    try:
        data = request.get_json()

        # Update config values
        if 'tolerance' in data:
            app.config['TOLERANCE'] = float(data['tolerance'])
            face_system.tolerance = float(data['tolerance'])

        if 'model' in data:
            app.config['MODEL'] = data['model']
            face_system.model = data['model']

        if 'frame_skip' in data:
            app.config['FRAME_SKIP'] = int(data['frame_skip'])

        if 'sharpness' in data:
            app.config['SHARPNESS'] = float(data['sharpness'])

        if 'brightness' in data:
            app.config['BRIGHTNESS'] = float(data['brightness'])

        if 'contrast' in data:
            app.config['CONTRAST'] = float(data['contrast'])

        if 'max_file_size' in data:
            app.config['MAX_CONTENT_LENGTH'] = int(data['max_file_size']) * 1024 * 1024

        return jsonify({
            'success': True,
            'message': 'Postavke uspješno ažurirane!'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/reset-settings', methods=['POST'])
def reset_settings():
    """Reset postavki na default vrijednosti"""
    try:
        # Default values
        app.config['TOLERANCE'] = 0.6
        app.config['MODEL'] = 'hog'
        app.config['FRAME_SKIP'] = 5
        app.config['SHARPNESS'] = 1.0
        app.config['BRIGHTNESS'] = 1.0
        app.config['CONTRAST'] = 1.0
        app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

        # Update face system
        face_system.tolerance = 0.6
        face_system.model = 'hog'

        return jsonify({
            'success': True,
            'message': 'Postavke resetovane na default vrijednosti!'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/results/<filename>')
def serve_result(filename):
    """Serviranje rezultata (slike/videa)"""
    return send_from_directory(app.config['RESULTS_FOLDER'], filename)


@app.route('/known_faces/<filename>')
def serve_known_face(filename):
    """Serviranje slika poznatih lica"""
    return send_from_directory(app.config['KNOWN_FACES_FOLDER'], filename)


# Globalne varijable
camera = None
video_captures = {}  # Dictionary za uploadovane videe
video_detected_faces = {}  # Čuva detektovana lica po video_id

def get_camera():
    """Dobij instancu kamere"""
    global camera
    if camera is None:
        camera = cv2.VideoCapture(0)
        # Postavi veličinu frame-a
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return camera


def generate_frames():
    """Generator funkcija koja stream-uje frames sa face recognition"""
    camera = get_camera()

    while True:
        success, frame = camera.read()
        if not success:
            break

        # Procesuj frame za face recognition
        processed_frame = face_system.process_realtime_frame(frame)

        # Enkoduj frame u JPEG
        ret, buffer = cv2.imencode('.jpg', processed_frame)
        frame_bytes = buffer.tobytes()

        # Yield frame u multipart format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/stop_camera')
def stop_camera():
    """Zaustavi kameru"""
    global camera
    if camera is not None:
        camera.release()
        camera = None
    return jsonify({'success': True, 'message': 'Kamera zaustavljena'})


@app.route('/view-video/<video_id>')
def view_video(video_id):
    """Prikaži video player sa live face detection"""
    # Pronađi video fajl
    uploads_dir = app.config['UPLOAD_FOLDER']
    video_files = [f for f in os.listdir(uploads_dir) if f.startswith(video_id)]

    if not video_files:
        flash('Video nije pronađen', 'error')
        return redirect(url_for('upload_video'))

    video_filename = video_files[0]
    stats = face_system.get_statistics()

    # Resetuj dictionary za detektovana lica svaki put kada se učita stranica
    video_detected_faces[video_id] = {}

    return render_template('view_video.html', video_id=video_id, stats=stats)


def generate_video_frames(video_id):
    """Generator funkcija koja stream-uje frames iz videa sa face recognition"""
    global video_captures, video_detected_faces

    # Pronađi video fajl
    uploads_dir = app.config['UPLOAD_FOLDER']
    video_files = [f for f in os.listdir(uploads_dir) if f.startswith(video_id)]

    if not video_files:
        return

    video_path = os.path.join(uploads_dir, video_files[0])

    # Otvori video
    if video_id not in video_captures or video_captures[video_id] is None:
        video_captures[video_id] = cv2.VideoCapture(video_path)

    cap = video_captures[video_id]

    while True:
        success, frame = cap.read()

        if not success:
            # Restart video (loop)
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        # Procesuj frame za face recognition
        processed_frame = face_system.process_realtime_frame(frame)

        # Detektuj lica i čuvaj u dictionary
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame, model='hog')

        if len(face_locations) > 0:
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(
                    face_system.known_face_encodings,
                    face_encoding,
                    tolerance=face_system.tolerance
                )

                if True in matches:
                    face_distances = face_recognition.face_distance(
                        face_system.known_face_encodings,
                        face_encoding
                    )
                    best_match_index = np.argmin(face_distances)

                    if matches[best_match_index]:
                        name = face_system.known_face_names[best_match_index]

                        # Ažuriraj broj pojavljivanja
                        if name in video_detected_faces[video_id]:
                            video_detected_faces[video_id][name]['count'] += 1
                        else:
                            # Čuvaj i sliku za svako lice
                            known_face_image = f"{name}.jpg"
                            video_detected_faces[video_id][name] = {
                                'count': 1,
                                'image': known_face_image
                            }
                            # Debug log - spremi u fajl
                            with open('debug_faces.txt', 'a') as f:
                                f.write(f"NOVO LICE: {name} za video {video_id}\n")
                                f.write(f"Lista: {list(video_detected_faces[video_id].keys())}\n\n")

        # Enkoduj frame u JPEG
        ret, buffer = cv2.imencode('.jpg', processed_frame)
        frame_bytes = buffer.tobytes()

        # Yield frame u multipart format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


@app.route('/video_stream/<video_id>')
def video_stream(video_id):
    """Video streaming route za uploadovani video"""
    return Response(generate_video_frames(video_id),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/stop_video/<video_id>')
def stop_video(video_id):
    """Zaustavi video stream"""
    global video_captures
    if video_id in video_captures and video_captures[video_id] is not None:
        video_captures[video_id].release()
        video_captures[video_id] = None
    return jsonify({'success': True, 'message': 'Video zaustavljen'})


@app.route('/get_detected_faces/<video_id>')
def get_detected_faces(video_id):
    """Vrati detektovana lica za video"""
    faces = video_detected_faces.get(video_id, {})
    # Kreiraj listu sa imenima, slikama i brojevima
    faces_list = []
    for name, data in faces.items():
        faces_list.append({
            'name': name,
            'count': data['count'],
            'image': data['image']
        })
    # Sortiraj po broju pojavljivanja
    faces_list.sort(key=lambda x: x['count'], reverse=True)

    # Debug log - spremi u fajl
    with open('debug_faces.txt', 'a') as f:
        f.write(f"[{video_id}] Detected faces: {list(faces.keys())}\n")
        f.write(f"[{video_id}] Response: {faces_list}\n\n")

    return jsonify({'faces': faces_list})


@app.errorhandler(413)
def too_large(e):
    """Handler za prevelike fajlove"""
    flash('Fajl je prevelik! Maksimalna veličina je 16MB.', 'error')
    return redirect(url_for('index'))


if __name__ == '__main__':
    print("=" * 60)
    print("  FACE RECOGNITION SYSTEM - DIPLOMSKI RAD")
    print("=" * 60)
    print(f"  Server pokrenut na: http://{app.config['HOST']}:{app.config['PORT']}")
    print(f"  Poznata lica: {len(face_system.known_face_encodings)}")
    print("=" * 60)

    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
