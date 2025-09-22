@echo off
echo 📦 Installing DB Cloud Platform dependencies...
echo ================================================
echo.

:: بررسی وجود Python
python --version >nul 2>&1
if errorlevel 1 (
    python3 --version >nul 2>&1
    if errorlevel 1 (
        echo ❌ Python is not installed. Please install Python 3.8+ first.
        pause
        exit /b 1
    )
    set PYTHON_CMD=python3
) else (
    set PYTHON_CMD=python
)

echo 🐍 Using Python:
%PYTHON_CMD% --version

:: ایجاد virtual environment
echo 🛠️ Creating virtual environment...
%PYTHON_CMD% -m venv venv

:: فعال کردن virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

:: نصب dependencies
echo 📦 Installing dependencies from requirements.txt...
pip install --upgrade pip
pip install -r requirements.txt

:: ایجاد پوشه instance
echo 📁 Creating instance directory...
if not exist instance mkdir instance

:: ایجاد فایل .env اگر وجود ندارد
if not exist .env (
    echo ⚙️ Creating .env file...
    if exist .env.example (
        copy .env.example .env
        echo ⚠️ Please edit .env file and set your SECRET_KEY
    ) else (
        echo SECRET_KEY=your-super-secret-key-change-this-in-production > .env
        echo DATABASE_PATH=instance/cloud_db_platform.db >> .env
        echo FLASK_ENV=development >> .env
        echo FLASK_APP=app.py >> .env
        echo ⚠️ Please edit .env file and set your SECRET_KEY
    )
) else (
    echo ✅ .env file already exists
)

echo.
echo ================================================
echo ✅ Installation completed successfully!
echo.
echo 🚀 To run the application:
echo    venv\Scripts\activate
echo    python app.py
echo.
echo 🔧 To deactivate virtual environment:
echo    deactivate
echo.
echo 📖 Don't forget to:
echo    1. Edit .env file and set a strong SECRET_KEY
echo    2. Run 'python app.py' to start the server
echo ================================================
pause