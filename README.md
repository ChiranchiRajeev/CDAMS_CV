# Centralized Digital Asset Management System (CDAMS)

## 1. Problem Statement
Most organizations still manage physical and digital assets using Excel sheets, siloed tools, or partially configured ERP modules. This leads to:

- Fragmented asset records across departments  
- Manual data entry errors and inconsistent information  
- No real-time visibility into asset health, cost, or location  
- Maintenance being done only after breakdowns (reactive, not proactive)  
- Delays in audits and compliance reporting due to scattered logs  

**CDAMS** is built to solve these issues by providing a unified, database-driven, AI-enabled asset management platform.

---

## 2. Project Overview
**CDAMS (Centralized Digital Asset Management System)** is a Streamlit-based web application connected to a MySQL backend that allows organizations to:

- Register and manage all assets in a single system  
- Track assets using QR codes  
- Monitor asset health, maintenance schedules, and warranty expiry  
- Use computer vision (YOLO + OpenCV) for condition analysis  
- Enforce role-based access for Executives, Finance, Operations, and Users  

---

## 3. Key Features

### 3.1 Authentication & Role-Based Access
- Login system with MySQL `users` table  
- Roles: **Executive, Finance, Operations, User**  
- Each role has defined permissions and module access  

### 3.2 Asset Management
- Add, view, and update assets  
- Asset fields include:  
  - `asset_id`, `name`, `location`, `status`  
  - `last_maintenance`, `next_maintenance`, `warranty_expiry`  
  - `cost`, `photo`  
- Displays assets table with images  

### 3.3 QR Code–Based Asset Tracking
- Generate QR code for each asset  
- QR contains asset metadata  
- QR shown directly in UI for printing  

### 3.4 Analytics & Cost Dashboards
- Status-wise asset count  
- Cost trend visualizations  
- Total portfolio cost display  
- Developed using Pandas + Streamlit charts  

### 3.5 Maintenance Management
- Alerts for maintenance due within 7 days  
- Raise maintenance requests  
- Alerts for overdue maintenance and warranty expiry  

### 3.6 AI-Based Object Detection & Condition Analysis
- YOLOv8-based object detection  
- Edge-density estimation using OpenCV  
- Bounding boxes and labels drawn on assets  
- Alerts shown when potential wear is detected  

---

## 4. Tech Stack
- **Frontend:** Streamlit  
- **Backend:** MySQL  
- **Data Handling:** Pandas, SQL  
- **Computer Vision:** YOLOv8, OpenCV  
- **QR Tools:** qrcode, pyzbar  
- **Utilities:** PIL, datetime, io, os  

---

## 5. System Architecture (High-Level)

1. **Streamlit UI** – login, dashboards, asset forms  
2. **Application Logic** – authentication, role permissions, helper functions  
3. **Database Layer (MySQL)** – users, assets, logs  
4. **AI/CV Layer** – YOLO inference, edge detection  
5. **QR Layer** – QR generation and decoding  

---

## 6. Database Schema (Summary)

### `users` Table
- `username` (PK)  
- `password`  
- `role`  

### `assets` Table
- `asset_id` (PK)  
- `name`  
- `location`  
- `status`  
- `last_maintenance`  
- `next_maintenance`  
- `warranty_expiry`  
- `cost`  
- `photo`  

### `logs` Table
- `log_id` (PK, auto-increment)  
- `asset_id`  
- `action`  
- `user`  
- `timestamp`  

---

## Conclusion
CDAMS provides a complete, centralized solution for modern asset management by integrating database systems, user access control, analytics, and computer vision into a single streamlined platform.  
It improves operational efficiency, enhances audit readiness, ensures proactive maintenance, and supports informed decision-making through real-time insights.  

This project demonstrates how Python, Streamlit, MySQL, and AI techniques can be combined to build a practical, scalable asset management application suitable for organizations of all sizes.

---
