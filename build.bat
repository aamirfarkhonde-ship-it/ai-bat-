@echo off
chcp 65001 >nul
python -m pip install -r requirements.txt
python -m pip install PyInstaller==4.5.1
pyinstaller --noconfirm --clean --windowed --name AI-BAT-v2 --add-data "images;images" --hidden-import=certifi --hidden-import=PIL --hidden-import=PIL.ImageTk --hidden-import=pdfminer --hidden-import=docx --hidden-import=openpyxl --hidden-import=pptx AI-BAT-v2.py
pause
