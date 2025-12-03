import streamlit as st
import pandas as pd
import mysql.connector
import qrcode
from PIL import Image
import io
import datetime
from datetime import timedelta
import os
import cv2
import numpy as np
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase
from pyzbar.pyzbar import decode
from ultralytics import YOLO

# Database setup
try:
    conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", 3306)),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "Rajeevsonu@2005"),
        database=os.getenv("MYSQL_DATABASE", "cdamsCV"),
        ssl_disabled=True
    )
    c = conn.cursor()
except mysql.connector.Error as err:
    st.error(f"Database connection failed: {err}")
    st.stop()

# Setting up tables
c.execute('''CREATE TABLE IF NOT EXISTS users (
    username VARCHAR(255) PRIMARY KEY, 
    password VARCHAR(255), 
    role VARCHAR(255))''')
c.execute('''CREATE TABLE IF NOT EXISTS assets (
    asset_id VARCHAR(255) PRIMARY KEY, 
    name VARCHAR(255), 
    location VARCHAR(255), 
    status VARCHAR(255), 
    last_maintenance DATE, 
    next_maintenance DATE, 
    warranty_expiry DATE, 
    cost DECIMAL(10,2), 
    photo VARCHAR(255))''')
c.execute('''CREATE TABLE IF NOT EXISTS logs (
    log_id INTEGER PRIMARY KEY AUTO_INCREMENT, 
    asset_id VARCHAR(255), 
    action VARCHAR(255), 
    user VARCHAR(255), 
    timestamp VARCHAR(255))''')
conn.commit()

# Default users
sample_users = [
    ("admin", "admin123", "Executive"),
    ("finance", "fin123", "Finance"),
    ("ops", "ops123", "Operations"),
    ("user", "user123", "User"),
    ("vamshi", "masirthopu", "Executive")
]
for user in sample_users:
    c.execute("INSERT IGNORE INTO users (username, password, role) VALUES (%s, %s, %s)", user)
conn.commit()

# Permissions for each role
role_permissions = {
    "Executive": ["view_all", "analytics", "manage_assets", "view_logs", "track_assets", "view_costs", "request_maintenance", "object_detection"],
    "Finance": ["manage_assets", "view_costs", "request_maintenance"],
    "Operations": ["manage_assets", "track_assets", "request_maintenance"],
    "User": ["view_assets", "request_maintenance", "object_detection"]
}

# Helper functions
def check_login(username, password):
    c.execute("SELECT password, role FROM users WHERE username=%s", (username,))
    result = c.fetchone()
    if result and result[0] == password:
        return result[1]
    return None

def get_assets():
    df = pd.read_sql_query("SELECT * FROM assets", conn)
    for col in ["last_maintenance", "next_maintenance", "warranty_expiry"]:
        df[col] = pd.to_datetime(df[col], errors='coerce')
    return df

def log_action(asset_id, action, user):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO logs (asset_id, action, user, timestamp) VALUES (%s, %s, %s, %s)", 
              (asset_id, action, user, timestamp))
    conn.commit()

# Streamlit App
st.title("Centralized Digital Asset Management System (CDAMS) 🌟")
st.write("Welcome! Manage your stuff easily with this fun tool! 😊")

# Session state for login
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.username = None

# Login Page
if not st.session_state.logged_in:
    st.subheader("Login Time! 🔐")
    st.write("Enter your details to jump in! 👇")
    username = st.text_input("Your Username", help="Try 'admin' or 'user' 😎")
    password = st.text_input("Your Password", type="password", help="Keep it secret! 🤫")
    if st.button("Login 🚀"):
        role = check_login(username, password)
        if role:
            st.session_state.logged_in = True
            st.session_state.role = role
            st.session_state.username = username
            st.success(f"Yay! You're in as {username} ({role}) 🎉")
        else:
            st.error("Oops! Wrong details 😕 Try again!")

# Main App
if st.session_state.logged_in:
    st.sidebar.subheader(f"Hello, {st.session_state.username}! 👋")
    st.sidebar.write(f"You're a {st.session_state.role}! Awesome! 😎")
    if st.sidebar.button("Logout 👋"):
        st.session_state.logged_in = False
        st.session_state.role = None
        st.session_state.username = None
        st.rerun()

    # All tabs with permissions
    all_tabs = {
        "Assets 🗃️": "view_assets",
        "Track Asset 📍": "track_assets",
        "Analytics 📊": "analytics",
        "Costs 💰": "view_costs",
        "Logs 📜": "view_logs",
        "Maintenance 🛠️": "request_maintenance",
        "Object Detection 🔍": "object_detection"
    }

    # Filter tabs based on permissions
    permissions = role_permissions[st.session_state.role]
    visible_tabs = [tab for tab, perm in all_tabs.items() if perm in permissions or "view_all" in permissions]
    if "Assets 🗃️" not in visible_tabs:
        visible_tabs.insert(0, "Assets 🗃️")
    tabs = st.tabs(visible_tabs)

    # Assets Tab
    with tabs[visible_tabs.index("Assets 🗃️")]:
        st.subheader("Your Stuff 🗃️")
        st.write("Here’s all your gear! 👀")
        assets_df = get_assets()
        st.dataframe(assets_df)
        
        if "manage_assets" in permissions:
            st.write("Add or update your gear here! ✏️")
            with st.form("add_asset"):
                asset_id = st.text_input("Asset ID", help="A special code, like 'LAP001' 🔢")
                name = st.text_input("What’s it called?", help="Like 'Laptop' or 'Machine' 📛")
                location = st.text_input("Where is it?", help="Like 'Office' or 'Warehouse' 📍")
                status = st.selectbox("How’s it doing?", ["Active ✅", "Maintenance 🛠️", "Retired 🏁"])
                last_maintenance = st.date_input("Last Check-Up", help="When was it last fixed? 🗓️")
                next_maintenance = st.date_input("Next Check-Up", help="When’s it due next? ⏰")
                warranty_expiry = st.date_input("Warranty Ends", help="When’s the warranty up? 📅")
                cost = st.number_input("How much did it cost?", min_value=0.0, help="In rupees ₹")
                photo = st.file_uploader("Upload Asset Photo", type=["png", "jpg", "jpeg"])
                if st.form_submit_button("Add It! ➕"):
                    photo_path = None
                    if photo:
                        photo_path = f"uploads/{asset_id}_{photo.name}"
                        os.makedirs("uploads", exist_ok=True)
                        with open(photo_path, "wb") as f:
                            f.write(photo.getbuffer())
                    c.execute("INSERT INTO assets (asset_id, name, location, status, last_maintenance, next_maintenance, warranty_expiry, cost, photo) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE name=%s, location=%s, status=%s, last_maintenance=%s, next_maintenance=%s, warranty_expiry=%s, cost=%s, photo=%s", 
                              (asset_id, name, location, status.split(" ")[0], last_maintenance, next_maintenance, warranty_expiry, cost, photo_path, name, location, status.split(" ")[0], last_maintenance, next_maintenance, warranty_expiry, cost, photo_path))
                    conn.commit()
                    log_action(asset_id, "Added/Updated", st.session_state.username)
                    st.success("Sweet! Your gear is added/updated! 🎉")
        
        # Display photos if available
        if "photo" in assets_df.columns:
            for index, row in assets_df.iterrows():
                if row["photo"] and os.path.exists(row["photo"]):
                    st.image(row["photo"], caption=f"Photo of {row['name']}", width=100)

    # Track Asset Tab
    if "Track Asset 📍" in visible_tabs:
        with tabs[visible_tabs.index("Track Asset 📍")]:
            st.subheader("Track Your Stuff! 📍")
            st.write("Create or scan a QR code to track your gear! 🖼️")
            
            # QR code generation
            asset_id = st.text_input("Enter Asset ID for QR Code", help="Type the code of your gear 🔍")
            if st.button("Make QR Code! 🖌️"):
                if asset_id:
                    assets_df = get_assets()
                    asset = assets_df[assets_df["asset_id"] == asset_id]
                    if not asset.empty:
                        asset_info = (
                            f"Asset ID: {asset['asset_id'].iloc[0]}\n"
                            f"Name: {asset['name'].iloc[0]}\n"
                            f"Location: {asset['location'].iloc[0]}\n"
                            f"Status: {asset['status'].iloc[0]}\n"
                            f"Last Maintenance: {asset['last_maintenance'].iloc[0]}\n"
                            f"Next Maintenance: {asset['next_maintenance'].iloc[0]}\n"
                            f"Warranty Expiry: {asset['warranty_expiry'].iloc[0]}\n"
                            f"Cost: ₹{asset['cost'].iloc[0]:.2f}"
                        )
                        qr = qrcode.QRCode(version=1, box_size=10, border=5)
                        qr.add_data(asset_info)
                        qr.make(fit=True)
                        img = qr.make_image(fill_color="black", back_color="white")
                        buf = io.BytesIO()
                        img.save(buf, format="PNG")
                        st.image(buf.getvalue(), caption=f"QR Code for {asset_id} 🌟", use_container_width=True)
                        log_action(asset_id, "Tracked", st.session_state.username)
                    else:
                        st.error("Oops! No gear found with that ID! 😕")
            

    # Analytics Tab
    if "Analytics 📊" in visible_tabs:
        with tabs[visible_tabs.index("Analytics 📊")]:
            st.subheader("Cool Stats! 📊")
            st.write("Check how your gear is doing! 📈")
            assets_df = get_assets()
            st.bar_chart(assets_df.groupby("status").size(), use_container_width=True)
            st.write("See how many are active, in repair, or retired! 🧐")
            st.line_chart(assets_df[["cost"]], use_container_width=True)
            st.write("Here’s the cost of your gear over time! 💸")

    # Costs Tab
    if "Costs 💰" in visible_tabs:
        with tabs[visible_tabs.index("Costs 💰")]:
            st.subheader("Money Talk! 💰")
            st.write("See what your gear costs! 🤑")
            assets_df = get_assets()
            total_cost = assets_df["cost"].sum()
            st.metric("Total Cost", f"₹{total_cost:,.2f}", help="All your gear added up! ₹")
            st.dataframe(assets_df[["asset_id", "name", "cost"]])

    # Logs Tab
    if "Logs 📜" in visible_tabs:
        with tabs[visible_tabs.index("Logs 📜")]:
            st.subheader("What’s Been Happening? 📜")
            st.write("Track every move! 🕵️")
            logs_df = pd.read_sql_query("SELECT * FROM logs", conn)
            st.dataframe(logs_df)

    # Maintenance Tab
    if "Maintenance 🛠️" in visible_tabs:
        with tabs[visible_tabs.index("Maintenance 🛠️")]:
            st.subheader("Fix It Up! 🛠️")
            st.write("Keep your gear in tip-top shape! 🔧")
            assets_df = get_assets()
            today = datetime.date.today()
            upcoming = assets_df[assets_df["next_maintenance"].notna() & 
                                (assets_df["next_maintenance"] <= pd.Timestamp(today + timedelta(days=7)))]
            st.write("Gear needing a check-up soon (next 7 days): ⏰")
            st.dataframe(upcoming)
            
            if "request_maintenance" in permissions or "manage_assets" in permissions:
                with st.form("maintenance_request"):
                    asset_id = st.text_input("Asset ID to Fix", help="Which gear needs help? 🔍")
                    if st.form_submit_button("Ask for Fix! 🔔"):
                        c.execute("UPDATE assets SET status='Maintenance' WHERE asset_id=%s", (asset_id,))
                        conn.commit()
                        log_action(asset_id, "Maintenance Requested", st.session_state.username)
                        st.success("Fix request sent! Someone’s on it! 🚀")

    # Object Detection Tab
    if "Object Detection 🔍" in visible_tabs:
        with tabs[visible_tabs.index("Object Detection 🔍")]:
            st.subheader("Detect Objects in Asset Photos 🔍")
            st.write("Upload a photo to identify objects or analyze condition! 📸")
            with st.form("object_detection"):
                photo = st.file_uploader("Upload Asset Photo", type=["png", "jpg", "jpeg"])
                asset_id = st.text_input("Asset ID for Photo", help="Link photo to an asset")
                if st.form_submit_button("Analyze Photo 🧠"):
                    if photo and asset_id:
                        # Save photo
                        photo_path = f"uploads/{asset_id}_{photo.name}"
                        os.makedirs("uploads", exist_ok=True)
                        with open(photo_path, "wb") as f:
                            f.write(photo.getbuffer())
                        c.execute("UPDATE assets SET photo=%s WHERE asset_id=%s", (photo_path, asset_id))
                        conn.commit()
                        log_action(asset_id, "Photo Analyzed", st.session_state.username)
                        
                        # Load and process image with OpenCV
                        img = cv2.imread(photo_path)
                        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                        edges = cv2.Canny(gray, 100, 200)
                        edge_density = np.sum(edges) / (edges.shape[0] * edges.shape[1])
                        
                        # YOLO object detection
                        model = YOLO("yolov8n.pt")
                        results = model.predict(photo_path)
                        detections = results[0].boxes.data.cpu().numpy()
                        
                        # Draw bounding boxes
                        for det in detections:
                            x1, y1, x2, y2, conf, cls = det
                            label = model.names[int(cls)]
                            cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                            cv2.putText(img, f"{label} {conf:.2f}", (int(x1), int(y1)-10), 
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                        
                        # Display results
                        st.image(img, channels="BGR", caption="Detected Objects", use_container_width=True)
                        st.image(edges, caption="Edge Detection (High edges may indicate wear)", use_container_width=True)
                        st.write(f"**Edge Density**: {edge_density:.2f} (Higher values may suggest wear or complex structure)")
                        if edge_density > 0.1:
                            st.warning("⚠️ Asset may be worn or damaged based on edge analysis.")
                        else:
                            st.success("✅ Asset appears in good condition.")
                        if detections.any():
                            st.write("**Detected Objects**:")
                            for det in detections:
                                label = model.names[int(det[5])]
                                confidence = det[4]
                                st.write(f"- {label} (Confidence: {confidence:.2f})")
                        else:
                            st.info("No objects detected by YOLO.")
                    else:
                        st.error("Please upload a photo and specify an Asset ID! 😕")

    # Alerts
    st.subheader("Heads Up! 🚨")
    assets_df = get_assets()
    today = datetime.date.today()
    for index, row in assets_df.iterrows():
        if pd.notna(row["next_maintenance"]) and row["next_maintenance"] <= pd.Timestamp(today) and row["status"] != "Maintenance":
            st.warning(f"⚠️ Fix {row['name']} (ID: {row['asset_id']}) now! It’s due!")
        if pd.notna(row["warranty_expiry"]) and row["warranty_expiry"] <= pd.Timestamp(today + timedelta(days=30)):
            st.warning(f"⏳ Warranty for {row['name']} (ID: {row['asset_id']}) ends soon!")

# Exit button
if st.button("All Done? Exit! 👋"):
    conn.close()
    st.success("See you next time! 😊")
    st.stop()