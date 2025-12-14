import sys
import google.generativeai as genai
import re
from PyQt5.QtWidgets import QSizePolicy     
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,QTextBrowser,
    QFileDialog, QLabel, QFrame, QWidget, QComboBox, QDateEdit, QMessageBox, QStackedWidget,QFormLayout,QAction,QMenu,  QTableWidget, QTableWidgetItem
)
from PyQt5.QtCore import Qt, QDate
from joblib import load
import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import sqlite3
from PyQt5.QtGui import QPixmap
from fpdf import FPDF

# Load the saved model model1_pneumonia_classification.joblib
model_save_path = r"model1_pneumonia_classification.joblib"  
try:
    model = load(model_save_path)
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    sys.exit(1)
def initialize_database():
    """Initialize the SQLite database."""
    conn = sqlite3.connect("users2.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (,
            name TEXT NOT NULL,
            id TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)
    users = [
        ("Bereket Fikadu", "SDr/5467/09", "124563"),
        ("Natnael Ashenafi", "SDr/4579/12", "345581"),
        ("Arsema Manderfo", "Dr/7812/16", "712486"),
        ("Bitsiat Yiheys", "Dr/3485/15", "321684"),
        ("Debebe Nigatu", "Rg/6548/13", "485758")
    ]
    cursor.executemany("INSERT OR IGNORE INTO users (name, id, password) VALUES (?, ?, ?)", users)
    conn.commit()
    conn.close()

class HomePage(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sign In Page")
        self.setGeometry(100, 100, 350, 400)
        self.setup_ui()
        self.signed_in_name = None

    def setup_ui(self):
        
        # Widgets
        layout1 = QVBoxLayout()
        self.name_label = QLabel("Name:")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your name")
        self.name_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")

        layout2 = QVBoxLayout()
        layout2.setSpacing(0)
        self.id_label = QLabel("ID:")
        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("Enter your ID")
        self.id_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
   
        layout3 = QVBoxLayout()
        self.password_label = QLabel("Password:")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")

        self.sign_in_button = QPushButton("Sign In")
        self.sign_in_button.setStyleSheet("background-color: #6c7cdb; color: white; border: none; border-radius: 5px; padding: 8px; font-weight: bold;")
        self.sign_in_button.clicked.connect(self.handle_sign_in)

        self.change_password_label = QLabel("<a href='#'>Change the password?</a>")
        self.change_password_label.setAlignment(Qt.AlignCenter)
        self.change_password_label.setOpenExternalLinks(False)
        self.change_password_label.linkActivated.connect(self.open_change_password_page)

      
        layout = QVBoxLayout()
        layout1.addWidget(self.name_label)
        layout1.addWidget(self.name_input)
        layout.addLayout(layout1)

        layout2.addWidget(self.id_label)
        layout2.addWidget(self.id_input)
        layout.addLayout(layout2)

        layout3.addWidget(self.password_label)
        layout3.addWidget(self.password_input)
        layout.addLayout(layout3)

        layout.addWidget(self.sign_in_button)
        layout.addWidget(self.change_password_label)
        
        self.setLayout(layout)


    def handle_sign_in(self):
        name = self.name_input.text().strip()
        user_id = self.id_input.text().strip()
        password = self.password_input.text()

        if not name or not user_id or not password:
            QMessageBox.warning(self, "Input Error", "All fields are required.")
            return

        conn = sqlite3.connect("users2.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE name = ? AND id = ? AND password = ?", (name, user_id, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            QMessageBox.information(self, "Success", "Welcome back!")
            self.signed_in_name = name
            self.open_page1()
        else:
            QMessageBox.critical(self, "Error", "Invalid credentials.")

    def open_change_password_page(self):
        self.change_password_page = ChangePasswordPage()
        self.change_password_page.show()
        self.close()

    def open_page1(self):
        self.open_page1 = ImageProcessorApp(self)
        self.open_page1.show()
        self.close()


class ChangePasswordPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Change Password")
        self.setGeometry(100, 100, 350, 400)
        self.setup_ui()

    def setup_ui(self):
        
        
        self.name_label = QLabel("Name:")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your name")
        self.name_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")

        self.id_label = QLabel("ID:")
        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("Enter your ID")
        self.id_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
        self.old_password_label = QLabel("Old Password:")
        self.old_password_input = QLineEdit()
        self.old_password_input.setEchoMode(QLineEdit.Password)
        self.old_password_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")

        self.new_password_label = QLabel("New Password:")
        self.new_password_input = QLineEdit()
        self.new_password_input.setEchoMode(QLineEdit.Password)
        self.new_password_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
        self.confirm_password_label = QLabel("Confirm Password:")
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")

        self.change_password_button = QPushButton("Change Password")
        self.change_password_button.setStyleSheet("background-color: #6c7cdb; color: white; border: none; border-radius: 5px; padding: 8px; font-weight: bold;")
        self.change_password_button.clicked.connect(self.handle_change_password)

        
        layout = QVBoxLayout()
        layout.addWidget(self.name_label)
        layout.addWidget(self.name_input)
        layout.addWidget(self.id_label)
        layout.addWidget(self.id_input)
        layout.addWidget(self.old_password_label)
        layout.addWidget(self.old_password_input)
        layout.addWidget(self.new_password_label)
        layout.addWidget(self.new_password_input)
        layout.addWidget(self.confirm_password_label)
        layout.addWidget(self.confirm_password_input)
        layout.addWidget(self.change_password_button)
        self.setLayout(layout)

    def open_change_Home_page(self):
    
        self.homepage1 = HomePage()
        self.homepage1.show()
        self.close()

    def handle_change_password(self):
        name = self.name_input.text().strip()
        user_id = self.id_input.text().strip()
        old_password = self.old_password_input.text()
        new_password = self.new_password_input.text()
        confirm_password = self.confirm_password_input.text()


        if not name or not user_id or not old_password or not new_password or not confirm_password:
            QMessageBox.warning(self, "Input Error", "All fields are required.")
            return

        if new_password != confirm_password:
            QMessageBox.critical(self, "Error", "New passwords do not match.")
            return

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE name = ? AND id = ? AND password = ?", (name, user_id, old_password))
        user = cursor.fetchone()

        if user:
            cursor.execute("UPDATE users SET password = ? WHERE name = ? AND id = ?", (new_password, name, user_id))
            conn.commit()
            QMessageBox.information(self, "Success", "Password updated successfully!")
            self.open_change_Home_page()

        else:
            QMessageBox.critical(self, "Error", "Old password is incorrect.")

        conn.close()
# Main application class
class ImageProcessorApp(QMainWindow):
    def __init__(self, home_page_instance):
        super().__init__()  # Call the parent class initializer
        self.home_page = home_page_instance  # Store reference to HomePage
        self.setWindowTitle("Pneumonia Detector")
        self.setGeometry(100, 100, 600, 600)
        self.setup_ui()  # Call a method to set up the UI (if required

    def setup_ui(self):
        
        pass

        def initialize_database(self):
            """Create the database and table if they do not exist."""  
        try:
            conn = sqlite3.connect("submissions.db")
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS submissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    card_number TEXT NOT NULL,
                    sex TEXT NOT NULL,
                    birth_date TEXT NOT NULL,
                    medical_history TEXT,
                    prediction TEXT NOT NULL, 
                    Doctor TEXT NOT NULL 
                )
            """)
           
            conn.commit()
            conn.close()
            print("Database initialized successfully.")
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Database Error", f"An error occurred while initializing the database: {e}")

        # Stacked Widget to handle multiple pages
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        # Create the first page
        self.page1 = QWidget()
        self.page1_layout = QVBoxLayout()
        self.page1.setLayout(self.page1_layout)
        self.create_page1()
        self.stacked_widget.addWidget(self.page1)

        # Create the second page
        self.page2 = QWidget()
        self.page2_layout = QVBoxLayout()
        self.page2.setLayout(self.page2_layout)
        self.create_page2()
        self.stacked_widget.addWidget(self.page2)

    def create_page1(self):
           

        Layout1 = QHBoxLayout()

        self.page_name = QLabel("Page 1: home page")
        self.page_name.setFixedHeight(35)
        self.page_name.setAlignment(Qt.AlignCenter)
        self.page_name.setStyleSheet("""background-color: #4682B4; color: white;border: none; 
                                        border-radius: 5px; padding: 10px;font-weight: bold;""")

        self.dots_button = QPushButton("⋮", self)
        self.dots_button.setFixedSize(50, 30)
        self.menu = QMenu(self)
       
        Layout1.addWidget(self.dots_button)
        Layout1.addWidget(self.page_name)
        self.page1_layout.addLayout(Layout1)

        # Add actions (options) to the menu
        self.action1 = QAction("Data Base", self)
        self.action2 = QAction("Ask AI", self)
        self.action3 = QAction("Sign Out", self)

        self.menu.addAction(self.action1)
        self.menu.addAction(self.action2)
        self.menu.addAction(self.action3)

        # Connect the button to toggle the menu
        self.dots_button.clicked.connect(self.toggle_menu)
        

        self.action1.triggered.connect(self.go_to_page2)
        self.action2.triggered.connect(self.open_aI)
        self.action3.triggered.connect(self.open_Signin)

        
    
        # Apply background color to the widgets in the layout
        self.page1_layout.setSpacing(10)  # Set spacing between items
        
        # Labels and input fields (Name and Card Number side by side)
        name_card_layout = QHBoxLayout()
        
        self.name_input = QLineEdit(self)
        self.name_input.setPlaceholderText("Enter Name")
        self.name_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
        name_label = QLabel("Name:")
        name_label.setStyleSheet("color: #555; font-weight: bold;")
        name_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        name_layout = QVBoxLayout()
        name_layout.setSpacing(2)  # Minimize spacing
        name_layout.setContentsMargins(0, 0, 0, 0)  # Remove margins
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_input)
        name_card_layout.addLayout(name_layout)
        
        self.card_input = QLineEdit(self)
        self.card_input.setPlaceholderText("Enter Card Number")
        self.card_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
        card_label = QLabel("Card Number:")
        card_label.setStyleSheet("color: #555; font-weight: bold;")
        card_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        card_layout = QVBoxLayout()
        card_layout.setSpacing(2)  # Minimize spacing
        card_layout.setContentsMargins(0, 0, 0, 0)  # Remove margins
        card_layout.addWidget(card_label)
        card_layout.addWidget(self.card_input)
        name_card_layout.addLayout(card_layout)
        
        self.page1_layout.addLayout(name_card_layout)

        # Age and Sex side by side
        age_sex_layout = QHBoxLayout()
        
        self.age_input = QDateEdit(self)
        self.age_input.setCalendarPopup(True)
        self.age_input.setDisplayFormat("yyyy-MM-dd")
        self.age_input.setDate(QDate.currentDate())
        self.age_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
        age_label = QLabel("Age (Birth Date):")
        age_label.setStyleSheet("color: #555; font-weight: bold;")
        age_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        age_layout = QVBoxLayout()
        age_layout.setSpacing(2)  # Minimize spacing
        age_layout.setContentsMargins(0, 0, 0, 0)  # Remove margins
        age_layout.addWidget(age_label)
        age_layout.addWidget(self.age_input)
        age_sex_layout.addLayout(age_layout)
        
        self.sex_input = QComboBox(self)
        self.sex_input.addItems(["Male", "Female"])
        self.sex_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
        sex_label = QLabel("Sex:")
        sex_label.setStyleSheet("color: #555; font-weight: bold;")
        sex_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        sex_layout = QVBoxLayout()
        sex_layout.setSpacing(2)  # Minimize spacing
        sex_layout.setContentsMargins(0, 0, 0, 0)  # Remove margins
        sex_layout.addWidget(sex_label)
        sex_layout.addWidget(self.sex_input)
        age_sex_layout.addLayout(sex_layout)
        
        self.page1_layout.addLayout(age_sex_layout)

        # Medical history (optional)
        self.medical_Layout = QFormLayout()
        
        self.medical_Layout.setSpacing(0) 
        self.medical_Layout.setContentsMargins(0, 0, 0, 0)
        self.medical_input = QLineEdit(self)
        self.medical_input.setPlaceholderText("Enter Medical History (Optional)")
        self.medical_input.setFixedHeight(60)  # Increase height of Medical History
        self.medical_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
        medical_label = QLabel("Medical History:")
        medical_label.setStyleSheet("color: #555; font-weight: bold;")
        self.medical_Layout.addWidget(medical_label)
        self.medical_Layout.addWidget(self.medical_input)

        self.page1_layout.addLayout(self.medical_Layout)

        # Directory entry for image file (with button on the side)
        directory_layout = QHBoxLayout()  # Use HBox layout for side-by-side alignment
        
        self.directory_input = QLineEdit(self)
        self.directory_input.setPlaceholderText("Enter image file path...")
        self.directory_input.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
        directory_label = QLabel(" Image File Path:")
        directory_label.setStyleSheet("color: #555; font-weight: bold;")
        directory_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        
        # Add the directory input and button side by side
        directory_layout.addWidget(directory_label)
        directory_layout.addWidget(self.directory_input)
        
        self.choose_file_btn = QPushButton("Choose File", self)
        self.choose_file_btn.setStyleSheet("background-color: #6c7cdb; color: white; border: none; border-radius: 5px; padding: 8px; font-weight: bold;")
        self.choose_file_btn.clicked.connect(self.choose_file)
        directory_layout.addWidget(self.choose_file_btn)
        
        self.page1_layout.addLayout(directory_layout)

        # Process button
        self.process_btn = QPushButton("Process Image", self)
        self.process_btn.setStyleSheet("background-color: #4682B4; color: white; border: none; border-radius: 5px; padding: 10px; font-weight: bold;")
        self.process_btn.clicked.connect(self.process_image)
        self.page1_layout.addWidget(self.process_btn)

        # Feedback for image processing result
        self.feedback_label = QLabel("", self)
        self.feedback_label.setStyleSheet("color: #ff5722; font-size: 14px; font-weight: bold;")
        self.page1_layout.addWidget(self.feedback_label)

          # Submit button
        next_button_layout = QHBoxLayout()
        next_button_layout.addStretch()
        self.submit_button = QPushButton("Submit", self)
        self.submit_button.clicked.connect(self.submit_data)
        self.submit_button.hide()
        self.submit_button.setStyleSheet("background-color: #6c7cdb; color: white; border: none; border-radius: 5px; padding: 8px; font-weight: bold;")
        next_button_layout.addWidget(self.submit_button)

        self.page1_layout.addLayout(next_button_layout)

    def toggle_menu(self):
            # If the menu is visible, close it. Otherwise, open it.
            if self.menu.isVisible():
                self.menu.hide()
            else:
                # Show the menu below the button
                self.menu.exec_(self.dots_button.mapToGlobal(self.dots_button.rect().bottomLeft()))        
        # Submit Data
    def submit_data(self):
        # Collect data from first page
        name = self.name_input.text().strip()
        card_number = self.card_input.text().strip()
        sex = self.sex_input.currentText( )
        birth_date = self.age_input.date().toString("yyyy-MM-dd")
        medical_history = self.medical_input.text().strip() or "Not Provided"
        image_path = self.directory_input.text()
        prediction = self.feedback_label.text()

        # Validate that required fields are filled
        if not name or not card_number or not prediction:
            QMessageBox.warning(self, "Error", "Please complete all required fields and process the image first.")
            return
        signed_in_name = self.home_page.signed_in_name
      
        # Save details to SQLite database
        try:
            conn = sqlite3.connect("submissions.db")
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO submissions (name, card_number, sex, birth_date, medical_history, prediction, Doctor)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (name, card_number, sex, birth_date, medical_history, prediction,signed_in_name))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Success", "Data saved to the database.")
            
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Database Error", f"An error occurred: {e}")
            return

        # Save image and details to a PDF file
        pdf_path = f"{name}_{card_number}_details.pdf"
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="Belachew General hospital", ln=True, align='C')
        pdf.cell(200, 10, txt="Pneumonia Detector - Submission", ln=True, align='C')
        pdf.ln(10)
                
        pdf.multi_cell(0, 10, f"Doctor's Name: {signed_in_name.capitalize()}",align='R')
        print(f"Signed-in Doctor: {signed_in_name} ")


        # Add patient details
        patient_details = (
            f"Name: {name}\n"
            f"Card Number: {card_number}\n"
            f"Sex: {sex}\n"
            f"Birth Date: {birth_date}\n"
            f"Medical History: {medical_history}\n"
            f"Prediction: {prediction}\n"
        )
        pdf.multi_cell(0, 10, patient_details)

        # Add the image to the PDF
        if os.path.exists(image_path):
            temp_image = "temp_image.jpg"
            img = cv2.imread(image_path)
            cv2.imwrite(temp_image, img)
            pdf.image(temp_image, x=10, y=100, w=150)
            os.remove(temp_image)
        else:
            pdf.cell(0, 10, "Image file not found!", ln=True)

        pdf.output(pdf_path)
        QMessageBox.information(self, "Success", f"Data also saved as PDF: {pdf_path}")

        #opening the AI page
    def open_aI(self):
        self.Open_AI = AI(self)
        self.Open_AI.show()
        self.close()

    def open_Signin(self):
        self.homepage1 = HomePage()
        self.homepage1.show()
        self.close()

    def create_page2(self):
        self.Layout_1 = QHBoxLayout()
        self.Layout_2 = QHBoxLayout()
        self.Layout_3 = QHBoxLayout()
        self.page2_layout.setSpacing(20)
        

        # Previous Page button
        self.previous_page_button = QPushButton("<--", self)
        self.previous_page_button.setFixedSize(50, 30)
        self.previous_page_button.clicked.connect(self.go_to_page1)
        self.previous_page_button
        self.previous_page_button.setStyleSheet("""background-color: #4682B4; color: white;border: none; 
                                        border-radius: 5px; padding: 10px;font-weight: bold;""")
        self.page_name = QLabel("Page 2: Summary and Options")
        self.page_name.setFixedHeight(35)
        self.page_name.setAlignment(Qt.AlignCenter)
        self.page_name.setStyleSheet("""background-color: #4682B4; color: white;border: none; 
                                        border-radius: 5px; padding: 10px;font-weight: bold;""")
        self.Layout_1.addWidget(self.previous_page_button)
        self.Layout_1.addWidget(self.page_name)
        self.page2_layout.addLayout(self.Layout_1)
        
        #search bar
        self.Search_bar = QLineEdit()
        self.Search_bar.setPlaceholderText("Insert Name or Card Number ...")
        self.Search_bar.setStyleSheet("background-color: #e8eff8; border: 1px solid #c1c9d6; border-radius: 5px; padding: 5px;")
        self.Search_btn = QPushButton("Search",self)
        self.Search_btn.clicked.connect(self.return_from_DB)
        self.Search_btn.setStyleSheet("background-color: #6c7cdb; color: white; border: none; border-radius: 5px; padding: 8px; font-weight: bold;")
        self.Search_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.Layout_2.addWidget(self.Search_bar)
        self.Layout_2.addWidget(self.Search_btn)
        self.page2_layout.addLayout(self.Layout_2)

        #table 
        self.table = QTableWidget(self)
        self.table.setRowCount(0)  # Initially no rows
        self.table.setColumnCount(7)  # Number of columns, adjust as per your data
        self.table.setHorizontalHeaderLabels(["Admission Number","Name", "Card Number", "Sex", "Birth Date", "Medical History", "Prediction"])  # Header label
        self.page2_layout.addWidget(self.table)


    def go_to_page1(self):
        self.stacked_widget.setCurrentWidget(self.page1)

    def go_to_page2(self):
        self.stacked_widget.setCurrentWidget(self.page2)

    def go_to_page3(self):
        self.stacked_widget.setCurrentWidget(self.page3)
    def display_data(self, rows):
        # Populate the table with data
        self.table.setRowCount(len(rows))  # Set the number of rows

        # Loop through each row and set the data in the table
        for row_idx, row in enumerate(rows):
            for col_idx, value in enumerate(row):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))  # Set each cell's data    

    def return_from_DB(self):
        find = self.Search_bar.text().strip()
        if not find: 
            QMessageBox.warning(self, "Error", "Please complete all required fields first.")
            return
        try:
            # Connect to the database
            conn = sqlite3.connect("submissions.db")
            cursor = conn.cursor()

            # Execute the SELECT query to fetch the row with the specific name
            cursor.execute("SELECT * FROM submissions WHERE name LIKE ?", (find + "%",))

            rows = cursor.fetchall()  # Fetch matching rows

            # Check if a row was found
            if rows:
                self.display_data(rows)
            else:
                print(f"No submission found for the name: {find}")
            conn.close()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            QMessageBox.warning(None, "Error", "An error occurred while interacting with the database.")    


    def choose_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Choose File", "", "Image Files (*.jpg *.png *.bmp *.jpeg)")
        if file_path:
            self.directory_input.setText(file_path)

    def validate_inputs(self):
        if not self.name_input.text().strip():
            return "Name is required."
        if not self.card_input.text().strip():
            return "Card Number is required."
        if not self.directory_input.text().strip():
            return "Image file path is required."
        return None

    def process_image(self):
        # Validate inputs
        self.submit_button.show()
        error_message = self.validate_inputs()
        if error_message:
            QMessageBox.warning(self, "Validation Error", error_message)
            return

        # Get all details
        name = self.name_input.text().strip()
        card_number = self.card_input.text().strip()
        sex = self.sex_input.currentText()
        birth_date = self.age_input.date().toString("yyyy-MM-dd")
        medical_history = self.medical_input.text().strip() or "Not Provided"
        image_path = self.directory_input.text()

        try:
            # Load the image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError("Error: Could not load image. Check the file path.")

            # Convert to grayscale and resize
            img_resized = cv2.resize(img, (150, 150))
            img_normalized = img_resized / 255.0  # Normalize the image (scale to [0, 1])
            img_flattened = img_normalized.flatten().reshape(1, -1)  # Flatten for the model

            # Debugging line to check image shape
            print(f"Image shape after preprocessing: {img_flattened.shape}")

            # Call the model for prediction
            prediction = model.predict(img_flattened)[0]  # Use the logistic regression model
            label = "Positive" if prediction >= 0.5 else "Negative"

            # Display the image and prediction
            plt.imshow(cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB))
            plt.axis('off')
            plt.title(f"Prediction: {label}")
            plt.show()

            # Set the feedback label with the result
            self.feedback_label.setText(
                f"Prediction: {label}\n"
                f"Name: {name}\n"
                f"Card Number: {card_number}\n"
                f"Sex: {sex}\n"
                f"Birth Date: {birth_date}\n"
                f"Medical History: {medical_history}"
            )

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error processing image: {str(e)}")



##############################################
def format_text(input_text):
    # Extract only the content within 'text:'
    match = re.search(r'text:\s*\"(.*?)\"', input_text, re.DOTALL)
    if not match:
        return "<p>Error: Text not found in the input</p>"

    # Get the text content
    input_text = match.group(1)

    # Replace escaped single quotes (\') with '
    input_text = input_text.replace("\\'", "'")

    # Replace double asterisks (**) with <strong> tags
    strong_formatted = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', input_text)

    # Replace single asterisks (*) with <p> tags
    p_formatted = re.sub(r'\*(.*?)\*', r'<p>\1</p>', strong_formatted)

    # Replace newline characters with <br> tags for better formatting
    formatted_text = p_formatted.replace('\n', '<br>')

    return formatted_text

class Gemini:
    def __init__(self, API_KEY, context=[]):
        genai.configure(api_key=API_KEY)
        self.model = genai.GenerativeModel(
            'gemini-1.5-pro',
            system_instruction="you are a lung doctor. you help people with general health issues and more deeply on issues related to lung diseases focusing on pneumonia"
        )
        self.context = context

    def ask_gemini_text(self, message):
        # Clear the context for each new question to avoid context buildup issues
        self.context = [{'role': 'user', 'parts': [{'text': message}]}]  # Start with fresh context

        response = self.model.generate_content(self.context)
        
        # Create the response in the correct format
        self.context.append({'role': 'model', 'parts': [{'text': response.candidates[0].content}]})

        # Extract the response text and format it
        response_text = str(response.candidates[0].content)
        formatted_response = format_text(response_text)  # Format the text using format_text
        return formatted_response  # Return the formatted response
    
class AI(QWidget):
    def __init__(self, gemini):
        super().__init__()
        API_KEY = "#gemini_api "  # Replace with your actual API key
        gemini = Gemini(API_KEY=API_KEY)
        self.gemini = gemini
        self.init_ui()
        self.setGeometry(100, 100, 350, 400)


    def init_ui(self):

        layout = QVBoxLayout()
        layout1 = QHBoxLayout()
        layout2 = QHBoxLayout()

        self.previous_page_button = QPushButton("<--", self)
        self.previous_page_button.setFixedSize(50, 30)
        self.previous_page_button.clicked.connect(self.open_page1)
        self.previous_page_button
        self.previous_page_button.setStyleSheet("""background-color: #4682B4; color: white;border: none; 
                                        border-radius: 5px; padding: 10px;font-weight: bold;""")
        self.page_name = QLabel("Doctor Chat")
        self.page_name.setFixedHeight(35)
        self.page_name.setAlignment(Qt.AlignCenter)
        self.page_name.setStyleSheet("""background-color: #4682B4; color: white;border: none; 
                                        border-radius: 5px; padding: 10px;font-weight: bold;""")
        
        layout1.addWidget(self.previous_page_button)
        layout1.addWidget(self.page_name)
        layout.addLayout(layout1)

        self.output_viewer = QTextBrowser()
        layout.addWidget(self.output_viewer)

        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("Enter your query")
        layout2.addWidget(self.input_box)

        self.submit_button = QPushButton("AsK AI")
        self.submit_button.setFixedSize(60,30)
        self.submit_button.setStyleSheet("""background-color: #4682B4; color: white;border: none; 
                                        border-radius: 5px; padding: 10px;font-weight: bold;""")
        
        self.submit_button.clicked.connect(self.handle_query)
        layout2.addWidget(self.submit_button)

        layout.addLayout(layout2)
        self.setLayout(layout)
        
    def open_page1(self):
        self.open_page1 = ImageProcessorApp(self)
        self.open_page1.show()
        self.close()

    def handle_query(self):
        user_input = self.input_box.text()
        if user_input.strip():
            response = self.gemini.ask_gemini_text(user_input)
            # Ensure the response is wrapped in valid HTML if needed
            html_response = f"<html><body>{response}</body></html>"
            self.output_viewer.setHtml(html_response)
        else:
            self.output_viewer.setHtml("<p>Please enter a valid query.</p>")

# Run the application
if __name__ == "__main__":
    initialize_database()

    app = QApplication(sys.argv)
    home_page = HomePage()
    home_page.show()
    sys.exit(app.exec_())
# Create an instance of HomePage
home_page_instance = HomePage()
# Pass the instance of HomePage to ImageProcessorApp
image_processing_app = ImageProcessorApp(home_page_instance)

