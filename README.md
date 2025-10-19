# Face Recognition System

Detekcija i Prepoznavanje Lica u Realnom Vremenu

**Autor:** Harun Hubljar  
**Mentor:** Redovni profesor Siniša Tomić  
**Akademska godina:** 2024/2025

---

## Opis Projekta

Face Recognition System je web aplikacija razvijena u Python Flask framework-u koja omogućava:
- **Real-time prepoznavanje lica** putem web kamere
- **Detekciju lica na slikama** sa automatskim prepoznavanjem
- **Detekciju lica na video snimcima** sa live prepoznavanjem
- **Administraciju poznatih lica** putem admin panela
- **Konfiguraciju sistema** kroz settings stranicu

---

## Tehnologije

- **Backend:** Python 3.11+, Flask
- **Face Recognition:** face_recognition library (dlib)
- **Computer Vision:** OpenCV (cv2)
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript
- **Ostalo:** NumPy, Pillow

---

## Preduvjeti

Prije instalacije, potrebno je imati instalirano:

### 1. Python 3.11 ili noviji
- **Download:** https://www.python.org/downloads/
- Prilikom instalacije čekirajte "Add Python to PATH"

### 2. CMake (za dlib)
- **Windows:** https://cmake.org/download/
- Ili putem Chocolatey: `choco install cmake`

### 3. Visual Studio Build Tools (za dlib na Windows-u)
- **Download:** https://visualstudio.microsoft.com/downloads/
- Odaberite "Desktop development with C++"

### 4. Git (opciono)
- **Download:** https://git-scm.com/downloads

---

## Instalacija

### 1. Klonirajte ili preuzmite projekat

```bash
git clone https://github.com/harunhubljar/face-recognition-diplomski.git
cd face-recognition-diplomski
```

### 2. Kreirajte virtuelno okruženje

```bash
python -m venv venv
```

### 3. Aktivirajte virtuelno okruženje

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Instalirajte zavisnosti

```bash
pip install -r requirements.txt
```

**Napomena:** Instalacija `dlib` biblioteke može potrajati nekoliko minuta.

### 5. Dodajte poznata lica

Postavite slike poznatih lica u folder `known_faces/`:
- Format: `Ime_Prezime.jpg` (npr. `Harun_Hubljar.jpg`)
- Jedna slika po osobi
- Jasna slika lica, okrenuto prema kameri

---

## Pokretanje Aplikacije

### Windows:
```bash
run.bat
```

### Linux/Mac:
```bash
python app.py
```

Aplikacija će biti dostupna na: **http://localhost:5000**

---

## Funkcionalnosti

### 1. Real-Time Detekcija
- Pokreće web kameru
- Live prepoznavanje lica u realnom vremenu
- Označava poznata lica (zeleno) i nepoznata lica (crveno)

### 2. Upload Slike
- Upload slike sa računara
- Automatska detekcija svih lica
- Prikazuje rezultate sa confidence procentom

### 3. Upload Videa
- Upload video fajla
- Live face detection tokom playback-a
- Prikazuje sve detektovane osobe sa brojem pojavljivanja

### 4. Admin Panel
- Dodavanje novih poznatih lica u bazu
- Brisanje postojećih lica
- Pregled svih registrovanih osoba

### 5. Settings
- Podešavanje praga prepoznavanja (tolerance)
- Izbor modela detekcije (HOG/CNN)
- Podešavanje brzine video procesiranja
- Kontrola oštrine, svjetline i kontrasta

---

## Konfiguracija

Parametri sistema se mogu podesiti u `config.py`:

```python
TOLERANCE = 0.65        # Prag prepoznavanja (niže = strožije)
MODEL = 'hog'          # 'hog' (brži) ili 'cnn' (tačniji)
FRAME_SKIP = 5         # Procesira svaki N-ti frame
SHARPNESS = 1.0        # Oštrina slike
BRIGHTNESS = 1.0       # Svjetlina slike
CONTRAST = 1.0         # Kontrast slike
```

---

## Struktura Projekta

```
face-recognition-diplomski/
│
├── app.py                          # Glavna Flask aplikacija
├── face_recognition_module.py     # Face recognition logika
├── config.py                       # Konfiguracija
├── requirements.txt                # Python zavisnosti
├── run.bat                         # Windows pokretanje
│
├── templates/                      # HTML template-i
│   ├── base.html
│   ├── index.html
│   ├── upload_image.html
│   ├── upload_video.html
│   ├── realtime.html
│   ├── admin.html
│   └── settings.html
│
├── known_faces/                    # Slike poznatih lica
├── uploads/                        # Uploadovane slike/videi
└── static/results/                 # Procesiran output
```

---

## Testiranje

1. Dodajte testne slike u `known_faces/`
2. Pokrenite aplikaciju
3. Testirajte Real-Time detekciju sa kamerom
4. Upload-ujte testnu sliku sa više lica
5. Provjerite admin panel

---

## Troubleshooting

### Problem: `dlib` se ne instalira
**Rješenje:** Provjerite da li imate CMake i Visual Studio Build Tools instalirano.

### Problem: Kamera ne radi
**Rješenje:** Dozvolite pristup kameri u browser-u i provjerite da li je kamera dostupna.

### Problem: Sporo procesiranje videa
**Rješenje:** Povećajte `FRAME_SKIP` u settings-u ili config.py fajlu.

---

## Autor

**Harun Hubljar**  
Fakultet  
Akademska godina: 2024/2025

**Mentor:** Redovni profesor Siniša Tomić

---

## Licenca

Ovaj projekat je razvijen u edukativne svrhe.
