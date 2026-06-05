# Fake Profile Detection using ML + NLP (Django + React)

This project implements the final year B.Tech major project **"Harnessing Machine Learning and NLP for Fake Profile Detection"**. It uses a Django REST backend (with MySQL) and a React frontend.

## 🚀 Quick Start Guide for New Machines

Follow these steps exactly to set up the project on a new system (e.g., your friend's laptop).

### 📋 Prerequisites

Ensure these are installed on the system:
1.  **Python 3.10+**: [Download Here](https://www.python.org/downloads/)
2.  **Node.js 18+ & npm**: [Download Here](https://nodejs.org/en/download/)
3.  **MySQL Server**: [Download Installer](https://dev.mysql.com/downloads/installer/) (Select "Server only" or "Full")

---

### 1️⃣ Database Setup (MySQL)

1.  Open **MySQL Workbench** or your terminal.
2.  Login as `root`.
3.  Create the database:
    ```sql
    CREATE DATABASE fake_profile_detection;
    ```
4.  **Configure Django Connection**:
    - Open `backend/config/settings.py`.
    - Locate the `DATABASES` section (approx line 87).
    - Update `'USER'` and `'PASSWORD'` to match your local MySQL credentials.
    ```python
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": "fake_profile_detection",
            "USER": "root",            # <--- Update if different
            "PASSWORD": "your_password", # <--- UPDATE THIS
            "HOST": "127.0.0.1",
            "PORT": "3306",
        }
    }
    ```

---

### 2️⃣ Dataset Setup

1.  Navigate to the `datasets` folder in the project root.
2.  Ensure you have the following two files inside `datasets/`:
    - `users.csv` (Real users data)
    - `fusers.csv` (Fake users data)
    *(If these are missing, copy them from your original project source)*

---

### 3️⃣ Backend Setup (Django)

Open a terminal (Command Prompt or PowerShell) and navigate to the `backend` folder.

```bash
cd .\fake-profile-detection\backend
```

**Step 3.1: Install Dependencies**
You can install all required libraries using the requirements file:
```bash
pip install -r requirements.txt
```

**Alternatively, you can install the main libraries individually:**
```bash
pip install django djangorestframework djangorestframework-simplejwt mysqlclient pandas numpy scikit-learn nltk joblib networkx
```

**Key Libraries Used:**
-   **Django** (Backend Framework)
-   **Django REST Framework** (API Toolkit)
-   **MySQLclient** (Database Connector)
-   **Pandas & NumPy** (Data Processing)
-   **Scikit-Learn** (Machine Learning Models)
-   **NLTK** (Natural Language Processing)
-   **NetworkX** (Graph Analysis)

*(Note: If you get errors installing `mysqlclient`, you may need to install the [Visual C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) or use `pip install mysql-connector-python` and change the engine in settings.py, but `mysqlclient` is recommended).*

**Step 3.2: Apply Database Migrations**
This creates the tables in your MySQL database.
```bash
python manage.py migrate
```

**Step 3.3: Create Admin User**
You can run the script to create a default admin (`admin` / `admin123`):
```bash
python create_admin.py
```
**OR** create one manually:
```bash
python manage.py createsuperuser
```

**⚠️ Troubleshooting Information: IntegrityError**
If you see an error like `django.db.utils.IntegrityError: (1062, "Duplicate entry 'admin' for key 'users_user.username'")`:
- **Cause:** It means the user (e.g., 'admin') **already exists** in the database.
- **Fix:** You don't need to do anything! The user is already there. You can proceed to login.
- **Reset:** If you want to start fresh, drop the database (`DROP DATABASE fake_profile_detection; create DATABASE fake_profile_detection;`) and run `python manage.py migrate` again.

**Step 3.4: Train the Machine Learning Model**
This is required before you can make predictions.
```bash
python -m ml_model.train
```
*Wait for it to finish. It will save artifacts to `backend/ml_model/artifacts/`.*

**Step 3.5: Start the Backend Server**
```bash
python manage.py runserver
```
*Keep this terminal window OPEN. The backend is now running at `http://127.0.0.1:8000`.*

---

### 4️⃣ Frontend Setup (React)

Open a **NEW** terminal window (do not close the backend one) and navigate to the `frontend` folder.

```bash
cd .\fake-profile-detection\frontend
```

**Step 4.1: Install Node Modules**
```bash
npm install
```

**Step 4.2: Start the Frontend**
```bash
npm run dev
```
*The frontend is now running at `http://localhost:5173` (or similar).*

---

### 5️⃣ Usage

1.  Open your browser and verify the pages:
    - **Home/Login**: `http://localhost:5173`
    - **Admin Dashboard**: Login as `admin` (password: `admin123`).
2.  **Test Prediction**:
    - Login as a normal user (register first) or use Admin.
    - Go to "Prediction Engine".
    - Enter details and click "Predict".

---

### 🆘 Common Errors & Fixes

| Error | Solution |
| :--- | :--- |
| **IntegrityError / Duplicate Entry** | The user or data you are trying to add already exists. If creating an admin, ignore it. If registering, try a different username. |
| **ModuleNotFoundError: No module named '...'** | Run `pip install -r requirements.txt` again. Ensure you are in the `backend` folder. |
| **Can't connect to MySQL server** | 1. Check if MySQL is running. <br> 2. Verify `USER` and `PASSWORD` in `backend/config/settings.py`. |
| **npm run dev fails** | Run `npm install` again. Delete `node_modules` folder if issues persist. |

---

### 📜 Full Command Cheat Sheet

**Terminal 1 (Backend):**
```powershell
cd backend
pip install -r requirements.txt
python manage.py migrate
python create_admin.py
python -m ml_model.train
python manage.py runserver
```

**Terminal 2 (Frontend):**
```powershell
cd frontend
npm install
npm run dev
```



After setting up the project go to mysql and in the database of fake_profile_creation run the below command 
DROP TABLE IF EXISTS auth_group_permissions, auth_user_groups, auth_group, auth_user_user_permissions;
