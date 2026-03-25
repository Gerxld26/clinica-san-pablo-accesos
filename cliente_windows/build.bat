rmdir /s /q build
rmdir /s /q dist
del /q AccesosClinica.spec
pyinstaller --noconfirm --windowed --name AccesosClinica --add-data "config.json;." app.py
copy /y config.json dist\AccesosClinica\config.json