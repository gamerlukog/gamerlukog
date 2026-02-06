from flask import Flask, render_template, request, redirect, session, url_for, send_file
from models import init_db, get_db
import ml_model
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

UPLOAD_FOLDER = r"C:\Users\dynes_a8o3v6h\.antigravity\startup project\materials-DB\startup\material_db\uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

init_db()

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cur.fetchone()
        conn.close()
        if user:
            session["user"] = username
            return redirect("/")
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# ---------- HOME ----------
@app.route("/")
def index():
    if "user" not in session:
        return redirect("/login")
    
    search = request.args.get("search", "")
    min_force = request.args.get("min_force")
    max_force = request.args.get("max_force")
    min_stress = request.args.get("min_stress")
    max_stress = request.args.get("max_stress")
    min_strain = request.args.get("min_strain")
    max_strain = request.args.get("max_strain")
    min_elasticity = request.args.get("min_elasticity")
    max_elasticity = request.args.get("max_elasticity")

    query = "SELECT * FROM materials WHERE name LIKE ?"
    params = [f"%{search}%"]

    if min_force:
        query += " AND force >= ?"
        params.append(float(min_force))
    if max_force:
        query += " AND force <= ?"
        params.append(float(max_force))
    if min_stress:
        query += " AND stress >= ?"
        params.append(float(min_stress))
    if max_stress:
        query += " AND stress <= ?"
        params.append(float(max_stress))
    if min_strain:
        query += " AND strain >= ?"
        params.append(float(min_strain))
    if max_strain:
        query += " AND strain <= ?"
        params.append(float(max_strain))
    if min_elasticity:
        query += " AND elasticity >= ?"
        params.append(float(min_elasticity))
    if max_elasticity:
        query += " AND elasticity <= ?"
        params.append(float(max_elasticity))

    conn = get_db()
    cur = conn.cursor()
    cur.execute(query, params)
    materials = cur.fetchall()
    conn.close()
    return render_template("index.html", materials=materials)

# ---------- CATEGORY PAGE ----------
@app.route("/category/<cat>")
def category(cat):
    if "user" not in session:
        return redirect("/login")
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM materials WHERE category=?", (cat,))
    materials = cur.fetchall()
    conn.close()
    return render_template("category.html", materials=materials, category=cat)

# ---------- UPLOAD ----------
@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return "No file uploaded", 400
    file = request.files["file"]
    if file.filename == "":
        return "No selected file", 400
    
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)
    
    if file.filename.endswith(".csv"):
        df = pd.read_csv(path)
    else:
        df = pd.read_excel(path)

    df.columns = [c.strip().lower() for c in df.columns]
    for col in ["name", "category", "force", "stress", "strain", "elasticity"]:
        if col not in df.columns:
            df[col] = None
            
    conn = get_db()
    cur = conn.cursor()
    for _, r in df.iterrows():
        cur.execute("""
            INSERT INTO materials (name, category, force, stress, strain, elasticity)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (str(r["name"]) if pd.notnull(r["name"]) else "Unknown", 
              str(r["category"]) if pd.notnull(r["category"]) else "Unknown", 
              r["force"] if pd.notnull(r["force"]) else 0,
              r["stress"] if pd.notnull(r["stress"]) else 0, 
              r["strain"] if pd.notnull(r["strain"]) else 0, 
              r["elasticity"] if pd.notnull(r["elasticity"]) else 0))
    conn.commit()
    conn.close()
    return redirect("/")

# ---------- DOWNLOAD ----------
@app.route("/download")
def download():
    conn = get_db()
    df = pd.read_sql("SELECT * FROM materials", conn)
    conn.close()
    output_path = os.path.join(UPLOAD_FOLDER, "materials.xlsx")
    df.to_excel(output_path, index=False)
    return send_file(output_path, as_attachment=True)

@app.route("/download_csv")
def download_csv():
    conn = get_db()
    df = pd.read_sql("SELECT * FROM materials", conn)
    conn.close()
    output_path = os.path.join(UPLOAD_FOLDER, "materials.csv")
    df.to_csv(output_path, index=False)
    return send_file(output_path, as_attachment=True)

# ---------- ADD MATERIAL ----------
@app.route("/add", methods=["POST"])
def add_material():
    name = request.form.get("name")
    category = request.form.get("category")
    force = request.form.get("force", 0)
    stress = request.form.get("stress", 0)
    strain = request.form.get("strain", 0)
    elasticity = request.form.get("elasticity", 0)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO materials (name, category, force, stress, strain, elasticity)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, category, force, stress, strain, elasticity))
    conn.commit()
    conn.close()
    return redirect("/")

# ---------- UPDATE MATERIAL ----------
@app.route("/update/<int:id>", methods=["GET", "POST"])
def update_material(id):
    if request.method == "POST":
        name = request.form.get("name")
        category = request.form.get("category")
        force = request.form.get("force", 0)
        stress = request.form.get("stress", 0)
        strain = request.form.get("strain", 0)
        elasticity = request.form.get("elasticity", 0)
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            UPDATE materials SET name=?, category=?, force=?, stress=?, strain=?, elasticity=?
            WHERE id=?
        """, (name, category, force, stress, strain, elasticity, id))
        conn.commit()
        conn.close()
        return redirect("/")
    else:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM materials WHERE id=?", (id,))
        material = cur.fetchone()
        conn.close()
        return render_template("update.html", material=material)

# ---------- DELETE MATERIAL ----------
@app.route("/delete/<int:id>")
def delete_material(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM materials WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

# ---------- ML ROUTES ----------
@app.route("/train", methods=["POST"])
def train():
    message, accuracy = ml_model.train_model()
    session["ml_message"] = message
    return redirect("/")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        force = float(request.form.get("force", 0))
        stress = float(request.form.get("stress", 0))
        strain = float(request.form.get("strain", 0))
        elasticity = float(request.form.get("elasticity", 0))
        
        prediction = ml_model.predict_category(force, stress, strain, elasticity)
        session["ml_prediction"] = prediction
    except Exception as e:
        session["ml_prediction"] = f"Error: {str(e)}"
    
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
