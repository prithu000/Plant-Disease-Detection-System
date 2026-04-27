import os
import json
import numpy as np
from flask import Flask, request, render_template, jsonify
from werkzeug.utils import secure_filename
import tensorflow as tf
from tensorflow.keras.preprocessing import image

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'bmp'}

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ─── Load Model & Class Names ───────────────────────────────────────────────
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model.keras')
CLASS_NAMES_PATH = os.path.join(os.path.dirname(__file__), 'class_names.json')

print("🔄 Loading model...")
model = tf.keras.models.load_model(MODEL_PATH)
print("✅ Model loaded successfully!")

with open(CLASS_NAMES_PATH) as f:
    class_indices = json.load(f)
class_names = list(class_indices.keys())

# ─── Disease Info Database ───────────────────────────────────────────────────
DISEASE_INFO = {
    "Apple___Apple_scab": {
        "description": "Apple scab is caused by the fungus Venturia inaequalis. It leads to dark, scabby lesions on leaves, fruit, and sometimes twigs.",
        "treatment": [
            "Apply fungicides like Captan or Mancozeb during early spring",
            "Remove and destroy fallen infected leaves",
            "Prune trees to improve air circulation",
            "Plant scab-resistant apple varieties"
        ],
        "severity": "Moderate"
    },
    "Apple___Black_rot": {
        "description": "Black rot is caused by the fungus Botryosphaeria obtusa. It causes leaf spots, fruit rot, and cankers on limbs.",
        "treatment": [
            "Remove all infected fruit, dead wood, and cankers",
            "Apply fungicides during bloom period",
            "Maintain proper tree nutrition and vigor",
            "Ensure good air circulation through pruning"
        ],
        "severity": "High"
    },
    "Apple___Cedar_apple_rust": {
        "description": "Cedar apple rust is caused by Gymnosporangium juniperi-virginianae. It creates bright orange spots on apple leaves.",
        "treatment": [
            "Remove nearby cedar or juniper trees if possible",
            "Apply fungicides in spring when flower buds show color",
            "Plant rust-resistant apple varieties",
            "Remove galls from cedar trees in winter"
        ],
        "severity": "Moderate"
    },
    "Apple___healthy": {
        "description": "The apple plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Continue regular watering and fertilization",
            "Monitor for early signs of disease",
            "Maintain proper pruning schedule",
            "Apply preventive fungicide sprays as needed"
        ],
        "severity": "None"
    },
    "Blueberry___healthy": {
        "description": "The blueberry plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Maintain acidic soil pH (4.5-5.5)",
            "Provide consistent moisture",
            "Apply mulch around base of plants",
            "Prune old canes annually"
        ],
        "severity": "None"
    },
    "Cherry_(including_sour)___Powdery_mildew": {
        "description": "Powdery mildew on cherry is caused by Podosphaera clandestina. White powdery patches appear on leaves and shoots.",
        "treatment": [
            "Apply sulfur-based or potassium bicarbonate fungicides",
            "Improve air circulation through pruning",
            "Avoid overhead watering",
            "Remove infected plant parts"
        ],
        "severity": "Moderate"
    },
    "Cherry_(including_sour)___healthy": {
        "description": "The cherry plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Continue proper care and monitoring",
            "Maintain adequate spacing between trees",
            "Regular pruning for air circulation",
            "Balanced fertilization program"
        ],
        "severity": "None"
    },
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "description": "Gray leaf spot is caused by Cercospora zeae-maydis. It creates rectangular gray/tan lesions on corn leaves.",
        "treatment": [
            "Rotate crops — avoid planting corn after corn",
            "Use resistant hybrids",
            "Apply foliar fungicides at tasseling",
            "Manage crop residue through tillage"
        ],
        "severity": "High"
    },
    "Corn_(maize)___Common_rust_": {
        "description": "Common rust is caused by Puccinia sorghi. Small reddish-brown pustules appear on both leaf surfaces.",
        "treatment": [
            "Plant rust-resistant corn hybrids",
            "Apply foliar fungicides if detected early",
            "Monitor fields regularly during humid conditions",
            "Ensure proper plant spacing"
        ],
        "severity": "Moderate"
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "description": "Northern leaf blight is caused by Exserohilum turcicum. Large cigar-shaped gray-green lesions develop on leaves.",
        "treatment": [
            "Use resistant corn hybrids",
            "Apply fungicides at early tassel stage",
            "Rotate with non-host crops",
            "Manage crop residue effectively"
        ],
        "severity": "High"
    },
    "Corn_(maize)___healthy": {
        "description": "The corn plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Maintain balanced nitrogen fertilization",
            "Ensure adequate irrigation",
            "Scout regularly for pests and diseases",
            "Practice crop rotation"
        ],
        "severity": "None"
    },
    "Grape___Black_rot": {
        "description": "Grape black rot is caused by Guignardia bidwellii. Brown circular leaf spots and mummified berries are key symptoms.",
        "treatment": [
            "Remove mummified fruit and infected leaves",
            "Apply fungicides from bud break to veraison",
            "Ensure good canopy management",
            "Improve air circulation through pruning"
        ],
        "severity": "High"
    },
    "Grape___Esca_(Black_Measles)": {
        "description": "Esca (Black Measles) is caused by a complex of fungi. Tiger-striped leaf patterns and dark berries are symptoms.",
        "treatment": [
            "Remove and destroy severely affected vines",
            "Apply wound protectants after pruning",
            "Avoid large pruning wounds",
            "No effective chemical control — focus on prevention"
        ],
        "severity": "High"
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "description": "Isariopsis leaf spot causes dark brown to black spots with yellow halos on grape leaves.",
        "treatment": [
            "Apply copper-based fungicides",
            "Remove infected leaves promptly",
            "Improve canopy ventilation",
            "Avoid overhead irrigation"
        ],
        "severity": "Moderate"
    },
    "Grape___healthy": {
        "description": "The grape plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Continue regular canopy management",
            "Monitor for early disease signs",
            "Balanced fertilization program",
            "Proper irrigation management"
        ],
        "severity": "None"
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "description": "Citrus greening (HLB) is caused by Candidatus Liberibacter bacteria spread by Asian citrus psyllid. It causes asymmetric yellowing of leaves.",
        "treatment": [
            "Control Asian citrus psyllid with insecticides",
            "Remove and destroy infected trees",
            "Plant certified disease-free nursery stock",
            "Apply enhanced nutritional programs"
        ],
        "severity": "Critical"
    },
    "Peach___Bacterial_spot": {
        "description": "Bacterial spot on peach is caused by Xanthomonas arboricola. Water-soaked lesions appear on leaves and fruit.",
        "treatment": [
            "Apply copper-based bactericides in spring",
            "Plant resistant varieties when possible",
            "Avoid overhead irrigation",
            "Remove heavily infected shoots"
        ],
        "severity": "Moderate"
    },
    "Peach___healthy": {
        "description": "The peach plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Continue regular care and monitoring",
            "Prune annually for good structure",
            "Apply dormant sprays in winter",
            "Thin fruit for better quality"
        ],
        "severity": "None"
    },
    "Pepper,_bell___Bacterial_spot": {
        "description": "Bacterial spot on bell pepper is caused by Xanthomonas species. Dark, raised lesions appear on leaves and fruit.",
        "treatment": [
            "Use certified disease-free seeds",
            "Apply copper-based sprays preventively",
            "Rotate crops — avoid planting peppers in same location",
            "Remove and destroy infected plant debris"
        ],
        "severity": "Moderate"
    },
    "Pepper,_bell___healthy": {
        "description": "The bell pepper plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Maintain consistent watering",
            "Apply balanced fertilizer",
            "Monitor for pests regularly",
            "Ensure adequate spacing between plants"
        ],
        "severity": "None"
    },
    "Potato___Early_blight": {
        "description": "Early blight is caused by Alternaria solani. Dark concentric ring lesions (target spots) appear on older leaves.",
        "treatment": [
            "Apply chlorothalonil or mancozeb fungicides",
            "Practice crop rotation (3-year cycle)",
            "Remove infected plant debris",
            "Avoid overhead irrigation"
        ],
        "severity": "Moderate"
    },
    "Potato___Late_blight": {
        "description": "Late blight is caused by Phytophthora infestans. Water-soaked, dark lesions spread rapidly on leaves and tubers.",
        "treatment": [
            "Apply metalaxyl or chlorothalonil fungicides immediately",
            "Destroy infected plants to prevent spread",
            "Plant certified disease-free seed potatoes",
            "Improve field drainage and air circulation"
        ],
        "severity": "Critical"
    },
    "Potato___healthy": {
        "description": "The potato plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Continue proper hilling and irrigation",
            "Monitor for signs of blight regularly",
            "Apply balanced fertilization",
            "Practice good field sanitation"
        ],
        "severity": "None"
    },
    "Raspberry___healthy": {
        "description": "The raspberry plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Remove spent canes after fruiting",
            "Maintain proper spacing",
            "Apply mulch for moisture retention",
            "Provide trellis support for canes"
        ],
        "severity": "None"
    },
    "Soybean___healthy": {
        "description": "The soybean plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Monitor for pest pressure",
            "Maintain proper soil fertility",
            "Practice crop rotation",
            "Scout regularly during reproductive stages"
        ],
        "severity": "None"
    },
    "Squash___Powdery_mildew": {
        "description": "Powdery mildew on squash is caused by Podosphaera xanthii. White powdery coating appears on leaf surfaces.",
        "treatment": [
            "Apply neem oil or potassium bicarbonate sprays",
            "Ensure good air circulation between plants",
            "Water at the base, avoid wetting foliage",
            "Plant resistant varieties when available"
        ],
        "severity": "Moderate"
    },
    "Strawberry___Leaf_scorch": {
        "description": "Leaf scorch is caused by Diplocarpon earlianum. Dark purple spots with tan centers appear on leaves.",
        "treatment": [
            "Remove and destroy infected leaves",
            "Apply fungicides in early spring",
            "Renovate strawberry beds after harvest",
            "Ensure proper spacing for air circulation"
        ],
        "severity": "Moderate"
    },
    "Strawberry___healthy": {
        "description": "The strawberry plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Maintain proper mulching",
            "Remove runners as needed",
            "Provide consistent moisture",
            "Apply balanced fertilization"
        ],
        "severity": "None"
    },
    "Tomato___Bacterial_spot": {
        "description": "Bacterial spot is caused by Xanthomonas species. Small, dark, water-soaked spots appear on leaves and fruit.",
        "treatment": [
            "Use certified disease-free seeds and transplants",
            "Apply copper-based bactericides",
            "Rotate crops with non-solanaceous plants",
            "Avoid working with wet plants"
        ],
        "severity": "Moderate"
    },
    "Tomato___Early_blight": {
        "description": "Early blight is caused by Alternaria solani. Concentric ring (bullseye) lesions appear on lower leaves first.",
        "treatment": [
            "Apply chlorothalonil or copper fungicides",
            "Remove lower infected leaves",
            "Mulch around plants to prevent soil splash",
            "Stake or cage plants for better airflow"
        ],
        "severity": "Moderate"
    },
    "Tomato___Late_blight": {
        "description": "Late blight is caused by Phytophthora infestans. Large, dark, water-soaked lesions spread rapidly in cool, wet conditions.",
        "treatment": [
            "Apply metalaxyl-based fungicides immediately",
            "Remove and destroy infected plants",
            "Improve air circulation and drainage",
            "Avoid overhead irrigation"
        ],
        "severity": "Critical"
    },
    "Tomato___Leaf_Mold": {
        "description": "Leaf mold is caused by Passalora fulva. Pale green to yellow spots on upper leaf surfaces with olive-green mold beneath.",
        "treatment": [
            "Improve greenhouse ventilation",
            "Reduce humidity levels",
            "Apply fungicides like chlorothalonil",
            "Remove and destroy infected leaves"
        ],
        "severity": "Moderate"
    },
    "Tomato___Septoria_leaf_spot": {
        "description": "Septoria leaf spot is caused by Septoria lycopersici. Small circular spots with dark borders and gray centers on leaves.",
        "treatment": [
            "Remove infected lower leaves",
            "Apply chlorothalonil or copper fungicides",
            "Mulch to prevent soil splash",
            "Avoid overhead watering"
        ],
        "severity": "Moderate"
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "description": "Two-spotted spider mites cause stippling on leaves, webbing, and eventual leaf browning and drop.",
        "treatment": [
            "Spray with miticides or insecticidal soap",
            "Increase humidity around plants",
            "Introduce predatory mites (Phytoseiulus persimilis)",
            "Avoid dusty conditions near plants"
        ],
        "severity": "Moderate"
    },
    "Tomato___Target_Spot": {
        "description": "Target spot is caused by Corynespora cassiicola. Brown spots with concentric rings appear on leaves, stems, and fruit.",
        "treatment": [
            "Apply chlorothalonil or mancozeb fungicides",
            "Remove infected plant material",
            "Improve air circulation",
            "Practice crop rotation"
        ],
        "severity": "Moderate"
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "description": "TYLCV is transmitted by whiteflies. Leaves curl upward, become yellow and stunted, and plants produce few or no fruit.",
        "treatment": [
            "Control whitefly populations with insecticides",
            "Use reflective mulches to repel whiteflies",
            "Remove and destroy infected plants",
            "Plant TYLCV-resistant tomato varieties"
        ],
        "severity": "Critical"
    },
    "Tomato___Tomato_mosaic_virus": {
        "description": "TMV causes mottled light and dark green patterns on leaves, leaf distortion, and reduced fruit quality.",
        "treatment": [
            "Remove and destroy infected plants immediately",
            "Disinfect tools with 10% bleach solution",
            "Wash hands thoroughly after handling tobacco products",
            "Plant TMV-resistant tomato varieties"
        ],
        "severity": "High"
    },
    "Tomato___healthy": {
        "description": "The tomato plant appears healthy with no visible signs of disease.",
        "treatment": [
            "Continue regular watering and fertilization",
            "Stake or cage for support",
            "Monitor for early disease signs",
            "Maintain proper spacing between plants"
        ],
        "severity": "None"
    },
}

# ─── Helper Functions ────────────────────────────────────────────────────────
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def preprocess_image(img_path):
    """Load and preprocess image for model prediction."""
    img = image.load_img(img_path, target_size=(160, 160))
    img_array = image.img_to_array(img)
    img_array = img_array / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

def predict_disease(img_path):
    """Run prediction and return structured results."""
    img_array = preprocess_image(img_path)
    predictions = model.predict(img_array, verbose=0)

    # Top 3 predictions
    top3_indices = np.argsort(predictions[0])[-3:][::-1]
    top3_results = []
    for idx in top3_indices:
        class_name = class_names[idx]
        confidence = float(predictions[0][idx]) * 100
        crop, disease = class_name.split("___")
        crop_display = crop.replace("_", " ").replace(",", ", ")
        disease_display = "Healthy" if disease == "healthy" else disease.replace("_", " ")
        is_healthy = disease == "healthy"
        top3_results.append({
            "class_name": class_name,
            "crop": crop_display,
            "disease": disease_display,
            "confidence": round(confidence, 2),
            "is_healthy": is_healthy
        })

    # Primary result
    primary = top3_results[0]
    info = DISEASE_INFO.get(primary["class_name"], {
        "description": "No detailed information available for this condition.",
        "treatment": ["Consult a local agricultural expert for guidance."],
        "severity": "Unknown"
    })

    return {
        "primary": primary,
        "top3": top3_results,
        "info": info
    }

# ─── Routes ──────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Allowed: png, jpg, jpeg, webp, bmp"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    try:
        result = predict_disease(filepath)
        result['image_url'] = f'/static/uploads/{filename}'
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/about')
def about():
    return render_template('about.html')

# ─── Run ─────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True, port=5000)
