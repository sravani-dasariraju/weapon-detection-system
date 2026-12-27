About the Project 

This is my final year BTech project, titled Weapon Detection With Audio Alert Using EfficientDet.
It is a deep learning-based application designed to detect weapons from images or video input using the EfficientDet object detection model. The system identifies potential weapons and generates audio alerts when a weapon is detected.
The project aims to support security monitoring by enabling faster weapon identification and alert generation.

Technologies Used

 Programming Language: Python
 
 Deep Learning Model: EfficientDet
 
 Computer Vision Library: OpenCV
 
 Web Frameworks: Django and Flask
 
 Frontend: HTML, CSS, JavaScript
 
 Email Notifications: SMTP( Simple Mail Transfer Protocol)

Key Features

 Weapon Detection: Detects weapons from images and video input using the EfficientDet deep learning model.

 Real-Time Monitoring: Supports video-based monitoring for identifying potential weapons.

 Audio Alerts: Generates audio alerts when a weapon is detected.

 Email Notifications: Uses SMTP to send email alerts.

 Web Interface: Provides a user-friendly interface through Django and Flask.

 Image Processing: Uses OpenCV for image and video processing.

Project Structure

Weapon-Detection-with-Audio-Alert-Using-EfficientDet/
│
├── static/                 # Static files (CSS, JavaScript, images)
├── templates/              # HTML templates
├── utils/                  # Utility functions and supporting modules
├── .gitignore              # Files excluded from Git tracking
├── app.py                  # Main application file
├── detection_alert.png     # Detection alert screenshot
├── registration.png        # Registration page screenshot
├── requirements.txt       # Project dependencies
├── weapon_detextion.png   # Weapon detection screenshot
└── README.md               # Project documentation


Installation

1. Clone the repository:

git clone YOUR_GITHUB_REPOSITORY_URL

2. Navigate to the project folder:

cd Weapon-Detection-with-Audio-Alert-Using-EfficientDet

3. Install the required dependencies:

pip install -r requirements.txt

4. Run the application:

python app.py

5. Open the local URL displayed in the terminal in your web browser.

   
Project Status

Status: Completed

This project was developed as part of my final-year BTech academic work. The weapon detection system uses EfficientDet for weapon identification and provides audio alerts when a weapon is detected.


## Project Screenshots

### 1. User Registration
   ![User Registration](registration.png)

### 2. Weapon Detection
   ![Weapon Detection](weapon_detection.png)

### 3. Detection result and Alert
   ![Detection result and Alert](detection_alert.png)
