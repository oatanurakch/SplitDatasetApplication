from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QFileDialog
from ui import Ui_MainWindow
from zipfile import ZipFile
import sys
import os
import random
import shutil as sh

app = QtWidgets.QApplication(sys.argv)
MainWindow = QtWidgets.QMainWindow()

dataset_path = None
dataset_label_path = None

class myApp(Ui_MainWindow):
    def __init__(self):
        super().setupUi(MainWindow)
        MainWindow.setWindowTitle('Extract and Split Dataset from Label-Studio By: Anurak F4')
        self.initSlider()
        self.initSignal()

    def initSlider(self):
        self.train_percent.setText(str(70))
        self.validation_percent.setText(str(20))
        self.test_percent.setText(str(10))
        self.test_percent.setEnabled(False)

    def initSignal(self):
        self.zip_bt.clicked.connect(self.select_zipfile)
        self.extract_to_bt.clicked.connect(self.extract_zip_to_path)
        self.select_dataset_bt.clicked.connect(self.select_dataset)
        self.train_percent.editingFinished.connect(self.update_train_valid_qty)
        self.validation_percent.editingFinished.connect(self.update_valid_test_qty)
        self.folder_des.clicked.connect(self.select_folder_destination)
        self.split_bt.clicked.connect(self.split_dataset_process)

    def select_zipfile(self):
        directory = QFileDialog.getOpenFileName(None, "Select Zip File", "", "Zip Files (*.zip)")
        if directory != ('', ''):
            self.zip_path.setText(directory[0])
        else:
            self.zip_path.setText('')

    def extract_zip_to_path(self):
        zip_path = self.zip_path.text()
        if zip_path == '':
            print('Please select a zip file')
            return
        directory = QFileDialog.getExistingDirectory(None, "Select Directory for Extracting Zip File")
        if directory != '':
            with ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(directory)
            print('Extracting to:', directory)
        else:
            print('Please select a directory to extract the zip file')
            return
        
    def select_dataset(self):
        directory = QFileDialog.getExistingDirectory(None, "Select Directory for Splitting Dataset")
        if directory != '':
            self.dataset_path.setText(directory)
            self.scan_dataset_folder(base_path = directory)
        else:
            self.dataset_path.setText('')

    def scan_dataset_folder(self, base_path):
        global dataset_path
        global dataset_label_path
        dataset_path = os.path.join(base_path, 'images')
        dataset_label_path = os.path.join(base_path, 'labels')
        if not os.path.exists(dataset_path):
            print('Dataset folder not found')
            return
        else:
            self.image_qty.setNum(len(os.listdir(dataset_path)))
            self.initial_dataset_qty()
        
    def initial_dataset_qty(self):
        global dataset_qty
        dataset_qty = len(os.listdir(dataset_path))
        train_qty = int(dataset_qty * int(self.train_percent.text()) / 100)
        validation_qty = int(dataset_qty * int(self.validation_percent.text()) / 100)
        test_qty = dataset_qty - train_qty - validation_qty
        self.train_qty_img.setNum(train_qty)
        self.valid_qty_img.setNum(validation_qty)
        self.test_qty_img.setNum(test_qty)

    def update_train_valid_qty(self):
        train_qty = int(dataset_qty * int(self.train_percent.text()) / 100)
        validation_change = 100 - (int(self.train_percent.text()) + int(self.test_percent.text()))
        validation_qty = int(dataset_qty * validation_change / 100)
        self.validation_percent.setText(str(validation_change))
        self.train_qty_img.setNum(train_qty)
        self.valid_qty_img.setNum(validation_qty)
        # check qty of all dataset is equal to original dataset
        self.check_dataset_qty()
    
    def update_valid_test_qty(self):
        validation_qty = int(dataset_qty * int(self.validation_percent.text()) / 100)
        test_change = 100 - (int(self.train_percent.text()) + int(self.validation_percent.text()))
        test_qty = int(dataset_qty * test_change / 100)
        self.test_percent.setText(str(test_change))
        self.valid_qty_img.setNum(validation_qty)
        self.test_qty_img.setNum(test_qty)
        # check qty of all dataset is equal to original dataset
        self.check_dataset_qty()

    def check_dataset_qty(self):
        diff_org_dataset_compare_split = dataset_qty - int(self.train_qty_img.text()) - int(self.valid_qty_img.text()) - int(self.test_qty_img.text())
        if  diff_org_dataset_compare_split != 0:
            self.train_qty_img.setNum(int(self.train_qty_img.text()) + diff_org_dataset_compare_split)
            return
        
    def select_folder_destination(self):
        directory = QFileDialog.getExistingDirectory(None, "Select Directory for Saving Dataset after Splitting")
        if directory != '':
            self.destination_folder_split.setText(directory)
        else:
            self.destination_folder_split.setText('')

    def split_dataset_process(self):
        if self.destination_folder_split.text() == '':
            print('Please select a folder for saving the dataset after splitting')
            return
        else:
            destination_folder = self.destination_folder_split.text()
            # Make folder for saving the dataset
            self.make_folder(destination_folder = destination_folder)
            # Random training, testing and validation dataset
            dataset = os.listdir(dataset_path)
            train_set = random.sample(dataset, int(self.train_qty_img.text()))
            valid_set = random.sample(list(set(dataset) - set(train_set)), int(self.valid_qty_img.text()))
            test_set = list(set(dataset) - set(train_set) - set(valid_set))
            # Extract file name for each set
            train_set_file_name = [i.split('.')[0] for i in train_set]
            valid_set_file_name = [i.split('.')[0] for i in valid_set]
            test_set_file_name = [i.split('.')[0] for i in test_set]
            # Find label file
            label_files = os.listdir(dataset_label_path)
            train_label_set = [i for i in label_files if i.split('.')[0] in train_set_file_name]
            valid_label_set = [i for i in label_files if i.split('.')[0] in valid_set_file_name]
            test_label_set = [i for i in label_files if i.split('.')[0] in test_set_file_name]
            # Copy file to destination folder
            for i in train_set_file_name:
                destination_dataset_path = os.path.join(destination_folder, 'train', 'images')
                destination_label_path = os.path.join(destination_folder, 'train', 'labels')
                # images
                sh.copyfile(os.path.join(dataset_path, i + '.jpg'), os.path.join(destination_dataset_path, i + '.jpg'))
                # labels
                sh.copyfile(os.path.join(dataset_label_path, i + '.txt'), os.path.join(destination_label_path, i + '.txt'))
            for i in valid_set_file_name:
                destination_dataset_path = os.path.join(destination_folder, 'valid', 'images')
                destination_label_path = os.path.join(destination_folder, 'valid', 'labels')
                # images
                sh.copyfile(os.path.join(dataset_path, i + '.jpg'), os.path.join(destination_dataset_path, i + '.jpg'))
                # labels
                sh.copyfile(os.path.join(dataset_label_path, i + '.txt'), os.path.join(destination_label_path, i + '.txt'))
            for i in test_set_file_name:
                destination_dataset_path = os.path.join(destination_folder, 'test', 'images')
                destination_label_path = os.path.join(destination_folder, 'test', 'labels')
                # images
                sh.copyfile(os.path.join(dataset_path, i + '.jpg'), os.path.join(destination_dataset_path, i + '.jpg'))
                # labels
                sh.copyfile(os.path.join(dataset_label_path, i + '.txt'), os.path.join(destination_label_path, i + '.txt'))
            print('Splitting dataset completed')
    
    def make_folder(self, destination_folder):
        for i in ['train', 'test', 'valid']:
            for j in ['images', 'labels']:
                folder_path = os.path.join(destination_folder, i, j)
                if not os.path.exists(folder_path):
                    os.makedirs(folder_path)

if __name__ == '__main__': 
    obj = myApp()
    MainWindow.show()
    sys.exit(app.exec_())