@echo off
echo "Convert split_dataset.ui -> ui.py"
pyuic5 -x split_dataset.ui -o ui.py
pause