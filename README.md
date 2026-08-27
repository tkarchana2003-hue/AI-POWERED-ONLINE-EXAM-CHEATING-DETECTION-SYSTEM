# 🤖 AI Powered Online Exam Cheating Detection System

## 📌 Project Overview

The **AI Powered Online Exam Cheating Detection System** is an intelligent web-based examination monitoring system designed to improve the security and integrity of online examinations.

The system uses **Artificial Intelligence, Computer Vision, and Machine Learning techniques** to monitor candidates during online exams and identify suspicious activities such as multiple faces, absence of the candidate, unusual eye movements, and unauthorized activities.

The goal of the system is to provide an automated and efficient solution for online exam proctoring while reducing the need for continuous manual supervision.

---

## 🎯 Objectives

* To develop a secure online examination monitoring system.
* To detect suspicious candidate activities using AI and Computer Vision.
* To verify the identity and presence of the candidate.
* To detect multiple faces or absence of a face during an examination.
* To monitor eye movement and identify potentially suspicious behavior.
* To provide automated alerts for possible cheating activities.
* To maintain examination integrity and reduce manual invigilation.

---

## ✨ Key Features

### 🔐 1. Authentication Module

* Secure user registration and login.
* User authentication.
* Password protection.
* Role-based access for users and administrators.
* OTP/email verification can be integrated for additional security.

### 📝 2. Exam Management Module

* Create and manage online examinations.
* Add and manage questions.
* Schedule examinations.
* Set examination duration.
* Randomize questions and answers.
* Submit examination responses.

### 👤 3. AI Face Detection & Verification

The system uses computer vision techniques to monitor the candidate.

Features include:

* Face detection.
* Candidate presence detection.
* Multiple-face detection.
* No-face detection.
* Face verification.
* Continuous monitoring during the examination.

### 👁️ 4. Eye Tracking Module

The system analyzes the candidate's eye and facial movements to identify potentially suspicious behavior.

It can monitor:

* Eye movement.
* Looking away from the screen.
* Head movement.
* Prolonged absence from the camera view.

### 🌐 5. Browser Monitoring

The system can monitor examination-related browser activities and detect suspicious actions such as:

* Switching browser tabs.
* Leaving the examination page.
* Attempting unauthorized navigation.
* Full-screen exit events.

> Browser-level monitoring capabilities depend on the permissions and APIs available to the web application.

### 🚨 6. Suspicious Activity Detection

The system records suspicious events detected during the examination.

Examples:

* Multiple faces detected.
* Candidate not detected.
* Excessive head movement.
* Looking away from the screen.
* Browser/tab switching.
* Other configured monitoring violations.

---

## 🏗️ System Architecture

```text
                    ┌─────────────────────┐
                    │       Candidate     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Online Exam UI    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Authentication      │
                    │ & Exam Management   │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ AI Proctoring Engine│
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
       ┌────────────┐   ┌────────────┐   ┌─────────────┐
       │Face        │   │Eye/Head    │   │Browser      │
       │Detection   │   │Monitoring  │   │Monitoring   │
       └─────┬──────┘   └─────┬──────┘   └──────┬──────┘
             │                │                  │
             └────────────────┼──────────────────┘
                              ▼
                    ┌─────────────────────┐
                    │ Suspicious Activity │
                    │     Detection       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Results & Reports   │
                    └─────────────────────┘
```

---

## 🧩 System Modules

### Module 1: Authentication

This module manages user authentication and authorization.

Functions:

* Registration.
* Login.
* Logout.
* Password management.
* User roles.
* Authentication validation.

### Module 2: Exam Management

Administrators can:

* Create examinations.
* Add questions.
* Update questions.
* Delete questions.
* Schedule examinations.
* Configure examination duration.
* View examination results.

### Module 3: AI Face Detection

The AI monitoring engine continuously analyzes the camera feed.

The system identifies:

```text
Camera Input
     ↓
Image Capture
     ↓
Image Preprocessing
     ↓
Face Detection
     ↓
Face Count Analysis
     ↓
Suspicious Activity Detection
```

### Module 4: Eye Tracking

The system analyzes facial landmarks and eye-related movements to determine whether the candidate is consistently looking toward the examination screen.

### Module 5: Browser Monitoring

Browser events can be monitored to identify actions such as:

* Tab switching.
* Window changes.
* Full-screen exit.
* Unauthorized navigation.

### Module 6: Result & Report Generation

After the examination, the system can provide:

* Examination score.
* Candidate details.
* Number of suspicious events.
* Detected violations.
* Proctoring summary.
* Examination report.

---

## 🧠 AI & Computer Vision Technologies

The project can use the following AI and Computer Vision technologies:

| Technology      | Purpose                                      |
| --------------- | -------------------------------------------- |
| OpenCV          | Image and video processing                   |
| MediaPipe       | Face and facial landmark detection           |
| CNN             | Image classification and pattern recognition |
| Face Detection  | Detect candidate faces                       |
| Eye Tracking    | Analyze eye movement                         |
| Computer Vision | Real-time visual monitoring                  |
| NumPy           | Numerical and image-data processing          |
| MobileNet / SSD | Object detection                             |

---

## 🔬 Algorithms & Models

### 1. Viola-Jones

Viola-Jones can be used for efficient face detection using Haar Cascade classifiers.

### 2. MediaPipe

MediaPipe provides real-time facial landmark detection and can be used for:

* Face detection.
* Facial landmarks.
* Eye-related analysis.
* Head movement estimation.

### 3. CNN

Convolutional Neural Networks can be used for image-based classification and suspicious behavior recognition.

### 4. MobileNet SSD

MobileNet SSD can be used for lightweight real-time object detection.

---

## 🛠️ Technology Stack

### Programming Languages

* Python
* HTML
* CSS
* JavaScript

### Backend

* Python
* Flask / FastAPI

### AI & Computer Vision

* OpenCV
* MediaPipe
* NumPy
* CNN
* MobileNet SSD

### Database

* MySQL / PostgreSQL

### Development Tools

* Visual Studio Code
* Jupyter Notebook
* Git
* GitHub

---

## 📂 Project Structure

```text
AI-Online-Exam-Cheating-Detection/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── routes/
│   │   ├── auth.py
│   │   ├── exam.py
│   │   └── monitoring.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── exam.py
│   │   └── result.py
│   │
│   ├── ai/
│   │   ├── face_detection.py
│   │   ├── eye_tracking.py
│   │   └── object_detection.py
│   │
│   ├── templates/
│   │   ├── login.html
│   │   ├── exam.html
│   │   └── result.html
│   │
│   └── static/
│       ├── css/
│       └── js/
│
├── models/
│   └── trained_models/
│
├── dataset/
│
├── requirements.txt
├── .gitignore
├── README.md
└── run.py
```

---

## 🔄 System Workflow

```text
Candidate Registration
        ↓
      Login
        ↓
Authentication
        ↓
Select / Start Exam
        ↓
Camera Permission
        ↓
AI Proctoring Starts
        ↓
Face Detection
        ↓
Eye & Head Monitoring
        ↓
Browser Activity Monitoring
        ↓
Suspicious Activity Detection
        ↓
Event Logging
        ↓
Complete Exam
        ↓
Generate Result & Proctoring Report
```

---

## 📊 Suspicious Activity Detection

The system can classify monitoring events into different categories.

| Event           | Description                          |
| --------------- | ------------------------------------ |
| No Face         | Candidate is not visible             |
| Multiple Faces  | More than one person detected        |
| Looking Away    | Candidate frequently looks away      |
| Head Movement   | Unusual head movement detected       |
| Tab Switch      | Candidate leaves the examination tab |
| Fullscreen Exit | Candidate exits fullscreen mode      |

---

## 🗄️ Database Design

### Users

```text
users
-------------------------
id
name
email
password
role
created_at
```

### Exams

```text
exams
-------------------------
id
title
description
duration
start_time
end_time
created_at
```

### Questions

```text
questions
-------------------------
id
exam_id
question
option_a
option_b
option_c
option_d
correct_answer
```

### Results

```text
results
-------------------------
id
user_id
exam_id
score
total_marks
submitted_at
```

### Monitoring Events

```text
monitoring_events
-------------------------
id
user_id
exam_id
event_type
event_time
confidence
description
```

---

## 🚀 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/AI-Online-Exam-Cheating-Detection.git
```

### Step 2: Navigate to the Project

```bash
cd AI-Online-Exam-Cheating-Detection
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Database

Create your database and update the database configuration in the environment file.

Example:

```text
DATABASE_URL=your_database_connection
SECRET_KEY=your_secret_key
```

### Step 7: Run the Application

For Flask:

```bash
python run.py
```

For FastAPI:

```bash
uvicorn app.main:app --reload
```

---

## 📦 Example Requirements

```text
Flask
FastAPI
uvicorn
opencv-python
mediapipe
numpy
pillow
sqlalchemy
pydantic
python-dotenv
```

Install them using:

```bash
pip install -r requirements.txt
```

---

## 🧪 Testing

The system should be tested under different conditions.

### Test Cases

| Test Case               | Expected Result           |
| ----------------------- | ------------------------- |
| Valid login             | User successfully logs in |
| Invalid login           | Access denied             |
| One face detected       | Normal monitoring         |
| No face detected        | Suspicious event recorded |
| Multiple faces detected | Suspicious event recorded |
| Candidate looks away    | Monitoring event recorded |
| Tab switching           | Browser event recorded    |
| Exam submission         | Result generated          |
| Unauthorized access     | Access denied             |

---

## 📈 Expected Results

The system is designed to:

* Monitor candidates during online examinations.
* Detect multiple faces.
* Detect absence of the candidate.
* Analyze eye and head movements.
* Record suspicious activities.
* Improve examination security.
* Reduce manual monitoring effort.
* Generate useful examination and monitoring reports.

---

## ⚠️ Limitations

* AI detection accuracy depends on lighting and camera quality.
* Poor internet connectivity may affect real-time monitoring.
* Face detection may fail when the candidate's face is partially covered.
* Eye tracking may be affected by glasses or extreme head angles.
* Browser monitoring is limited by browser security and available APIs.
* AI detections should be treated as indicators for review rather than automatic proof of cheating.

---

## 🔮 Future Enhancements

Future versions can include:

* YOLO-based real-time object detection.
* Improved face recognition.
* Advanced gaze estimation.
* Voice and audio anomaly detection.
* Mobile application support.
* Cloud-based proctoring.
* Real-time administrator dashboard.
* Automated notification system.
* Advanced behavior classification.
* Improved AI models using larger datasets.
* Detailed analytics and visualization.
* Integration with Learning Management Systems (LMS).

---

## 🔒 Security Considerations

The application should follow secure development practices:

* Password hashing.
* Secure authentication.
* Role-based access control.
* HTTPS communication.
* Input validation.
* Secure session/token management.
* Database access control.
* Protection of examination data.
* Appropriate handling and retention of camera/monitoring data.

---

## 🎓 Academic Project

**Project Title:**
**AI Powered Online Exam Cheating Detection System**

**Project Domain:**
Artificial Intelligence & Machine Learning

**Technologies:**
Python, OpenCV, MediaPipe, CNN, Flask/FastAPI, Database

---

## 👩‍💻 Author

**Archana T K**

Master of Computer Applications (MCA)

---

## 📜 License

This project is developed for academic and educational purposes.
