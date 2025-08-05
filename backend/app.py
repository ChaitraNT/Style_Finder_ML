from flask import Flask, render_template, request, jsonify, send_from_directory
from transformers import AutoModelForCausalLM, AutoTokenizer
from bayes_opt import BayesianOptimization
import numpy as np
import pandas as pd
import os

# Suppress Hugging Face Warnings
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'

# Ensure correct paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
DATA_FILE = os.path.join(BASE_DIR, 'data', 'product_catalog.csv')

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)

# Serve Static Files
@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(app.static_folder, filename)

# Load Model
MODEL_NAME = "gpt2"

def load_model():
    print("Loading HuggingChat model...")
    try:
        model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        print("Model loaded successfully!")
        return model, tokenizer
    except Exception as e:
        print(f"Error loading model: {e}")
        return None, None

model, tokenizer = load_model()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/optimize', methods=['POST'])
def optimize():
    print("Received optimization request...")

    # Check if product catalog exists
    if not os.path.exists(r"C:\Users\Lenovo\Desktop\swift_style_finder\backend\data\product_catalog.csv"):
        return jsonify({"error": "Product catalog not found!"}), 404

    # Load product dataset
    df = pd.read_csv(r"C:\Users\Lenovo\Desktop\swift_style_finder\backend\data\product_catalog.csv")

    # Ensure necessary columns exist
    required_columns = {"name", "category", "price", "image_url"}
    if not required_columns.issubset(df.columns):
        return jsonify({"error": "Dataset is missing required columns!"}), 500

    # Check for rating column, assign default value if missing
    if "rating" not in df.columns:
        df["rating"] = 4  # Default rating if column is missing

    # Bayesian Optimization Function
    def product_value(price, rating):
        """Optimize product selection based on price & rating."""
        return -((price - 100)**2) + (rating * 20)

    pbounds = {'price': (df['price'].min(), df['price'].max()), 'rating': (1, 5)}

    optimizer = BayesianOptimization(
        f=product_value,
        pbounds=pbounds,
        verbose=2,
        random_state=1,
    )

    optimizer.maximize(init_points=2, n_iter=3)

    best_params = optimizer.max['params']

    # Filter the best-matching products based on Bayesian optimization
    best_products = df.loc[
        (df['price'] >= best_params['price'] - 20) & (df['price'] <= best_params['price'] + 20)
    ].to_dict(orient='records')

    return jsonify({"best_params": best_params, "products": best_products})

@app.route('/search', methods=['POST'])
def search():
    """Search products by name/category."""
    data = request.json
    query = data.get("query", "").strip().lower()

    if not query:
        return jsonify({"error": "No search query provided!"}), 400

    # Load product dataset
    df = pd.read_csv(DATA_FILE)

    # Filter based on query
    filtered_products = df[
        df["name"].str.lower().str.contains(query, na=False) |
        df["category"].str.lower().str.contains(query, na=False)
    ].to_dict(orient="records")

    return jsonify({"products": filtered_products})

if __name__ == '__main__':
    print("Starting Flask app...")
    app.run(debug=True, port=5000, use_reloader=False)
