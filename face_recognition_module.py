"""
Face Recognition Module - Osnovna logika za detekciju i prepoznavanje lica

Autor: Harun Hubljar
Mentor: Redovni profesor Siniša Tomić

Koristi face_recognition biblioteku (baziranu na dlib)
"""

import face_recognition
import cv2
import numpy as np
import os
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime


class FaceRecognitionSystem:
    """Klasa za face recognition sistem"""

    def __init__(self, known_faces_folder, tolerance=0.6, model='hog'):
        """
        Inicijalizacija sistema

        Args:
            known_faces_folder: Folder sa poznatim licima
            tolerance: Prag za prepoznavanje (niže = strožije)
            model: 'hog' (brži) ili 'cnn' (tačniji)
        """
        self.known_faces_folder = known_faces_folder
        self.tolerance = tolerance
        self.model = model

        self.known_face_encodings = []
        self.known_face_names = []

        # Load poznata lica
        self.load_known_faces()

    def load_known_faces(self):
        """Učitavanje poznatih lica iz foldera"""
        self.known_face_encodings = []
        self.known_face_names = []

        if not os.path.exists(self.known_faces_folder):
            os.makedirs(self.known_faces_folder)
            print(f"Kreiran folder: {self.known_faces_folder}")
            return

        print(f"Učitavam poznata lica iz: {self.known_faces_folder}")

        for filename in os.listdir(self.known_faces_folder):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                filepath = os.path.join(self.known_faces_folder, filename)
                name = os.path.splitext(filename)[0]

                try:
                    # Učitaj sliku
                    image = face_recognition.load_image_file(filepath)

                    # Nađi lice encoding
                    encodings = face_recognition.face_encodings(image)

                    if len(encodings) > 0:
                        self.known_face_encodings.append(encodings[0])
                        self.known_face_names.append(name)
                        print(f"  ✓ Učitano: {name}")
                    else:
                        print(f"  ✗ Nema lica na slici: {filename}")

                except Exception as e:
                    print(f"  ✗ Greška kod {filename}: {e}")

        print(f"Ukupno učitano: {len(self.known_face_encodings)} lica\n")

    def process_image(self, image_path):
        """
        Procesiranje slike - detekcija i prepoznavanje lica

        Args:
            image_path: Putanja do slike

        Returns:
            dict: Rezultat sa informacijama o pronađenim licima
        """
        try:
            # Učitaj sliku
            image = face_recognition.load_image_file(image_path)
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

            # Pronađi lica na slici
            face_locations = face_recognition.face_locations(rgb_image, model=self.model)
            face_encodings = face_recognition.face_encodings(rgb_image, face_locations)

            # Lista prepoznatih lica
            recognized_faces = []

            # Za svako lice, pokušaj prepoznavanje
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                matches = face_recognition.compare_faces(
                    self.known_face_encodings,
                    face_encoding,
                    tolerance=self.tolerance
                )
                name = "Nepoznato"
                confidence = 0.0

                # Pronađi najbolje poklapanje
                if True in matches:
                    face_distances = face_recognition.face_distance(
                        self.known_face_encodings,
                        face_encoding
                    )
                    best_match_index = np.argmin(face_distances)

                    if matches[best_match_index]:
                        name = self.known_face_names[best_match_index]
                        confidence = 1 - face_distances[best_match_index]

                recognized_faces.append({
                    'name': name,
                    'confidence': round(confidence * 100, 2),
                    'location': {'top': top, 'right': right, 'bottom': bottom, 'left': left}
                })

            # Crtaj pravougaonike oko lica
            output_image = self.draw_faces_on_image(rgb_image, recognized_faces)

            # Sačuvaj rezultat
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            result_filename = f"result_{timestamp}.jpg"
            result_path = os.path.join('static/results', result_filename)

            cv2.imwrite(result_path, cv2.cvtColor(output_image, cv2.COLOR_RGB2BGR))

            return {
                'success': True,
                'face_count': len(recognized_faces),
                'faces': recognized_faces,
                'result_image': result_filename,
                'original_image': os.path.basename(image_path)
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def process_video(self, video_path, frame_skip=5):
        """
        Procesiranje videa - detekcija i prepoznavanje lica frame po frame

        Args:
            video_path: Putanja do videa
            frame_skip: Procesira svaki N-ti frame (za performanse)

        Returns:
            dict: Rezultat sa informacijama i output video
        """
        try:
            # Otvori video
            video_capture = cv2.VideoCapture(video_path)

            # Video parametri
            fps = int(video_capture.get(cv2.CAP_PROP_FPS))
            width = int(video_capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(video_capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(video_capture.get(cv2.CAP_PROP_FRAME_COUNT))

            # Output video
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            result_filename = f"result_{timestamp}.mp4"
            result_path = os.path.join('static/results', result_filename)

            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(result_path, fourcc, fps, (width, height))

            frame_count = 0
            processed_frames = 0
            all_recognized_faces = {}
            face_thumbnails = {}  # Čuvaj thumbnail za svako lice

            print(f"Procesiram video: {total_frames} frameova")

            while True:
                ret, frame = video_capture.read()

                if not ret:
                    break

                frame_count += 1

                # Procesira samo svaki N-ti frame
                if frame_count % frame_skip == 0:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                    # Detekcija lica
                    face_locations = face_recognition.face_locations(rgb_frame, model=self.model)
                    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

                    recognized_faces = []

                    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                        matches = face_recognition.compare_faces(
                            self.known_face_encodings,
                            face_encoding,
                            tolerance=self.tolerance
                        )
                        name = "Nepoznato"

                        if True in matches:
                            face_distances = face_recognition.face_distance(
                                self.known_face_encodings,
                                face_encoding
                            )
                            best_match_index = np.argmin(face_distances)

                            if matches[best_match_index]:
                                name = self.known_face_names[best_match_index]

                        recognized_faces.append({
                            'name': name,
                            'location': {'top': top, 'right': right, 'bottom': bottom, 'left': left}
                        })

                        # Broji pojavljivanja
                        if name in all_recognized_faces:
                            all_recognized_faces[name] += 1
                        else:
                            all_recognized_faces[name] = 1

                        # Sačuvaj thumbnail (samo prvu pojavu svakog lica)
                        if name not in face_thumbnails:
                            # Iseci lice iz frame-a
                            margin = 20  # Dodaj malo prostora oko lica
                            top_m = max(0, top - margin)
                            bottom_m = min(height, bottom + margin)
                            left_m = max(0, left - margin)
                            right_m = min(width, right + margin)

                            face_img = rgb_frame[top_m:bottom_m, left_m:right_m]

                            # Sačuvaj thumbnail
                            thumbnail_filename = f"face_{name}_{timestamp}.jpg"
                            thumbnail_path = os.path.join('static/results', thumbnail_filename)
                            cv2.imwrite(thumbnail_path, cv2.cvtColor(face_img, cv2.COLOR_RGB2BGR))

                            face_thumbnails[name] = thumbnail_filename

                    # Crtaj na frameu
                    frame = cv2.cvtColor(self.draw_faces_on_image(rgb_frame, recognized_faces), cv2.COLOR_RGB2BGR)
                    processed_frames += 1

                # Piši frame u output video
                out.write(frame)

                # Progress
                if frame_count % 30 == 0:
                    progress = (frame_count / total_frames) * 100
                    print(f"  Progress: {progress:.1f}%")

            video_capture.release()
            out.release()

            print("Video procesiranje završeno!\n")

            # Kreiraj listu prepoznatih lica sa thumbnails i brojem pojavljivanja
            recognized_faces_list = []
            for name, count in all_recognized_faces.items():
                recognized_faces_list.append({
                    'name': name,
                    'count': count,
                    'thumbnail': face_thumbnails.get(name, None)
                })

            # Sortiraj po broju pojavljivanja (najčešća lica prva)
            recognized_faces_list.sort(key=lambda x: x['count'], reverse=True)

            return {
                'success': True,
                'total_frames': total_frames,
                'processed_frames': processed_frames,
                'total_faces': sum(all_recognized_faces.values()),
                'recognized_people': all_recognized_faces,  # Za backward compatibility
                'recognized_faces_list': recognized_faces_list,  # Nova lista sa thumbnails
                'result_video': result_filename,
                'original_video': os.path.basename(video_path)
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def draw_faces_on_image(self, image, faces):
        """
        Crta pravougaonike i labele oko lica

        Args:
            image: NumPy array slike
            faces: Lista prepoznatih lica

        Returns:
            NumPy array: Slika sa nacrtanim licima
        """
        output_image = image.copy()

        for face in faces:
            loc = face['location']
            top, right, bottom, left = loc['top'], loc['right'], loc['bottom'], loc['left']
            name = face['name']
            confidence = face.get('confidence', 0)

            # Boja: zelena za poznate, crvena za nepoznate
            color = (0, 255, 0) if name != "Nepoznato" else (255, 0, 0)

            # Crtaj pravougaonik
            cv2.rectangle(output_image, (left, top), (right, bottom), color, 2)

            # Crtaj labelu
            label = f"{name}"
            if confidence > 0:
                label += f" ({confidence:.1f}%)"

            # Background za tekst
            cv2.rectangle(output_image, (left, bottom - 35), (right, bottom), color, cv2.FILLED)

            # Tekst
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(output_image, label, (left + 6, bottom - 6), font, 0.6, (0, 0, 0), 1)

        return output_image

    def process_realtime_frame(self, frame):
        """
        Procesuj jedan frame u realnom vremenu

        Args:
            frame: OpenCV frame (BGR format)

        Returns:
            Procesiran frame sa označenim licima
        """
        # Konvertuj BGR u RGB (face_recognition koristi RGB)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Pronađi lica na frame-u (koristimo HOG model za brzinu)
        face_locations = face_recognition.face_locations(rgb_frame, model='hog')

        if len(face_locations) == 0:
            return frame

        # Generiši face encodings
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        # Procesuj svako lice
        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # Uporedi sa poznatim licima
            matches = face_recognition.compare_faces(
                self.known_face_encodings,
                face_encoding,
                tolerance=self.tolerance
            )

            name = "Nepoznato"
            confidence = 0
            color = (0, 0, 255)  # Crveno za nepoznato

            if True in matches:
                # Pronađi najbolje poklapanje
                face_distances = face_recognition.face_distance(
                    self.known_face_encodings,
                    face_encoding
                )

                best_match_index = face_distances.argmin()

                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]
                    confidence = (1 - face_distances[best_match_index]) * 100
                    color = (0, 255, 0)  # Zeleno za poznato

            # Nacrtaj pravougaonik oko lica
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            # Nacrtaj labelu sa imenom i confidence
            label = f"{name}"
            if confidence > 0:
                label += f" ({confidence:.1f}%)"

            # Background za tekst
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)

            # Tekst
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(frame, label, (left + 6, bottom - 6), font, 0.6, (0, 0, 0), 1)

        # Dodaj info header
        info_text = f"Lica: {len(face_locations)} | Poznata: {len(self.known_face_encodings)}"
        cv2.rectangle(frame, (0, 0), (640, 30), (0, 0, 0), cv2.FILLED)
        cv2.putText(frame, info_text, (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        return frame

    def get_known_people(self):
        """Vraća listu poznatih osoba"""
        people = []
        for i, name in enumerate(self.known_face_names):
            people.append({
                'name': name,
                'image': f"{name}.jpg"
            })
        return people

    def get_statistics(self):
        """Vraća statistiku sistema"""
        return {
            'total_known_faces': len(self.known_face_encodings),
            'known_people': self.known_face_names,
            'tolerance': self.tolerance,
            'model': self.model
        }
