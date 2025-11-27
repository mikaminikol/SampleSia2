import sys
from datetime import datetime
from abc import ABC, abstractmethod
from PyQt5.QtWidgets import QApplication, QDialog, QMessageBox, QTableWidgetItem
from PyQt5.uic import loadUi
import mysql.connector



# Exception classes for handling errors
class InvalidRecordError(Exception):
    pass

class NoRecordsFoundError(Exception):
    pass

class StudentNotFoundError(Exception):
    pass

class AbstractHistory(ABC):
    @abstractmethod
    def add_record(self, record):
        pass

    @abstractmethod
    def get_records(self):
        pass

class History(AbstractHistory):
    def __init__(self):
        self._records = []

    def add_record(self, record):
        self._records.append(record)

    def get_records(self):
        return self._records

class StudentHistory(History):
    def __init__(self, student_id):
        super().__init__()
        self._student_id = student_id

    @property
    def student_id(self):
        return self._student_id

    def add_student_record(self, date, time_in, time_out, pc_unit):
        record = {'date': date, 'time_in': time_in, 'time_out': time_out, 'pc_unit': pc_unit}
        self.add_record(record)

    def get_records(self):
        if not self._records:
            raise NoRecordsFoundError("No records found for this student.")
        return self._records

class StudentDatabase:
    def __init__(self):
        self.connection = None
        self.cursor = None

    def connect_database(self):
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                user='root',  # Default XAMPP MySQL username
                password='',  # Default password is usually empty
                database='student_db'  # Your database name
            )
            self.cursor = self.connection.cursor()
            return True
        except mysql.connector.Error as err:
            QMessageBox.critical(None, 'Database Connection Error', f"Error: {err}")
            return False

    def fetch_student_records(self, student_id):
        self.cursor.execute("SELECT date, time_in, time_out, pc_unit FROM student_records WHERE student_id = %s", (student_id,))
        records = self.cursor.fetchall()
        return [{'date': str(record[0]), 'time_in': str(record[1]), 'time_out': str(record[2]), 'pc_unit': record[3]} for record in records]

class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        loadUi("C:\\Users\\HP\\Desktop\\mimi\\AdminQT\\log_in.ui", self)  # Update with your UI file path
        self.login_button.clicked.connect(self.login)
        self.student_db = StudentDatabase()

        if not self.student_db.connect_database():  # Connect to the database
            return

    def login(self):
        username = self.username_input.text()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Input Error", "Username and password cannot be empty.")
            return

        if username == "admin" and password == "admin":  # Simple authentication check
            self.open_student_history()
        else:
            QMessageBox.warning(self, "Login Error", "Invalid username or password.")

    def open_student_history(self):
        self.student_history_window = StudentHistoryApp(self.student_db)
        self.student_history_window.show()
        self.close()

class StudentHistoryApp(QDialog):
    def __init__(self, student_db):
        super().__init__()
        loadUi("C:\\Users\\HP\\Desktop\\mimi\\AdminQT\\student_history.ui", self)  # Update with your UI file path
        self.student_db = student_db
        self.update_current_datetime()
        self.search_button.clicked.connect(self.search_student)

    def update_current_datetime(self):
        now = datetime.now()
        current_datetime = now.strftime("%m/%d/%Y   %I:%M %p")
        self.datetime_label.setText(current_datetime)

    def search_student(self):
        student_id = self.student_id_input.text()
        try:
            records = self.student_db.fetch_student_records(student_id)
            self.display_records(records)
        except (NoRecordsFoundError, StudentNotFoundError) as e:
            QMessageBox.warning(self, "Error", str(e))

    def display_records(self, records):
        self.records_table.setRowCount(0)  # Clear existing rows
        for record in records:
            row_position = self.records_table.rowCount()
            self.records_table.insertRow(row_position)
            self.records_table.setItem(row_position, 0, QTableWidgetItem(record['date']))
            self.records_table.setItem(row_position, 1, QTableWidgetItem(record['time_in']))
            self.records_table.setItem(row_position, 2, QTableWidgetItem(record['time_out']))
            self.records_table.setItem(row_position, 3, QTableWidgetItem(record['pc_unit']))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec_())
