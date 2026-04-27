# Plant Disease Detection Web App 🌿🔬

A robust web application that uses deep learning to identify plant diseases from leaf images. Built with **Flask** and **TensorFlow/Keras**, this tool allows farmers, gardeners, and agricultural enthusiasts to quickly diagnose plant health issues and receive actionable treatment advice.

## ✨ Features

- **Accurate Disease Detection**: Powered by a trained deep learning model (`model.keras`), capable of classifying multiple plant diseases across various crops (e.g., Apple, Corn, Grape, Potato, Tomato).
- **Detailed Diagnosis Report**: Provides not only the top prediction but also the top 3 possibilities with confidence scores.
- **Actionable Advice**: For each detected condition, the app provides a description of the disease, recommended treatments, and severity level.
- **User-Friendly Interface**: Modern, responsive web design that works perfectly on both desktop and mobile devices.
- **Fast & Secure**: Instant image processing with secure local file handling.

## 🛠️ Tech Stack

- **Backend**: Python, Flask, Werkzeug
- **Machine Learning**: TensorFlow, Keras, NumPy
- **Image Processing**: Pillow (PIL)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap/Tailwind (as per existing styling)

## 🚀 Getting Started

### Prerequisites

Make sure you have **Python 3.8+** installed on your system.

### 1. Clone the Repository

```bash
git clone <your-github-repo-url>
cd "Disease Detection"
```

### 2. Create a Virtual Environment (Optional but Recommended)

```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`. Open this URL in your web browser.

## 📁 Project Structure

```
Disease Detection/
│
├── app.py                 # Main Flask application logic
├── model.keras            # Trained deep learning model
├── class_names.json       # Mapping of model output indices to disease names
├── requirements.txt       # Python dependencies
├── .gitignore             # Ignored files for Git
│
├── static/                # Static assets (CSS, JS, Uploaded images)
│   ├── css/
│   ├── js/
│   └── uploads/           # Directory for temporarily storing uploaded images
│
└── templates/             # HTML templates
    ├── index.html         # Main dashboard and upload interface
    └── about.html         # About page
```

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!
Feel free to check [issues page](https://github.com/your-username/your-repo-name/issues).

## 📝 License

This project is open-source and available under the [MIT License](LICENSE).
