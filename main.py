import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5.uic import loadUi
from transposition_cipher import encrypt_columnar, decrypt_columnar

class TranspositionApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Load the ui file
        # Ensure we look in the same directory as the script
        ui_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'transposition.ui')
        loadUi(ui_path, self)
        
        # Connect buttons
        self.btnEncrypt.clicked.connect(self.handle_encrypt)
        self.btnDecrypt.clicked.connect(self.handle_decrypt)
        self.btnClear.clicked.connect(self.handle_clear)
        
        # Apply premium dark stylesheet
        self.setStyleSheet(self.get_stylesheet())

    def get_stylesheet(self):
        return """
        QMainWindow {
            background-color: #121214;
        }

        QWidget#centralwidget {
            background-color: #121214;
        }

        QLabel {
            color: #e2e8f0;
            font-family: 'Segoe UI', Arial, sans-serif;
        }

        QLabel#lblHeader {
            color: #38bdf8;
            font-weight: bold;
            font-size: 20px;
            padding: 10px 0px;
            letter-spacing: 1px;
        }

        QPlainTextEdit {
            background-color: #1a1a24;
            border: 1px solid #334155;
            border-radius: 8px;
            color: #f8fafc;
            padding: 8px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 13px;
        }

        QPlainTextEdit:focus {
            border: 1px solid #38bdf8;
        }

        QLineEdit {
            background-color: #1a1a24;
            border: 1px solid #334155;
            border-radius: 6px;
            color: #f8fafc;
            padding: 8px;
            font-family: 'Segoe UI', sans-serif;
            font-size: 13px;
        }

        QLineEdit:focus {
            border: 1px solid #38bdf8;
        }

        QPushButton {
            color: #ffffff;
            border-radius: 8px;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-weight: bold;
            font-size: 13px;
            padding: 8px;
        }

        QPushButton#btnEncrypt {
            background-color: #0284c7;
            border: none;
        }

        QPushButton#btnEncrypt:hover {
            background-color: #0369a1;
        }

        QPushButton#btnEncrypt:pressed {
            background-color: #075985;
        }

        QPushButton#btnDecrypt {
            background-color: #7c3aed;
            border: none;
        }

        QPushButton#btnDecrypt:hover {
            background-color: #6d28d9;
        }

        QPushButton#btnDecrypt:pressed {
            background-color: #5b21b6;
        }

        QPushButton#btnClear {
            background-color: #374151;
            border: none;
        }

        QPushButton#btnClear:hover {
            background-color: #4b5563;
        }

        QPushButton#btnClear:pressed {
            background-color: #1f2937;
        }

        QMessageBox {
            background-color: #121214;
            color: #e2e8f0;
        }

        QMessageBox QLabel {
            color: #e2e8f0;
        }

        QMessageBox QPushButton {
            background-color: #374151;
            color: #ffffff;
            border: 1px solid #4b5563;
            padding: 5px 15px;
            min-width: 80px;
        }

        QMessageBox QPushButton:hover {
            background-color: #4b5563;
        }
        """
        
    def handle_encrypt(self):
        text = self.txtInput.toPlainText().strip()
        key = self.txtKey.text().strip()
        pad = self.txtPad.text()
        
        if not text:
            QMessageBox.warning(self, "Validation Error", "Please enter text to encrypt.")
            return
        if not key:
            QMessageBox.warning(self, "Validation Error", "Please enter an encryption key.")
            return
            
        try:
            ciphertext = encrypt_columnar(text, key, pad)
            self.txtOutput.setPlainText(ciphertext)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred during encryption: {str(e)}")

    def handle_decrypt(self):
        text = self.txtInput.toPlainText().strip()
        key = self.txtKey.text().strip()
        pad = self.txtPad.text()
        
        if not text:
            QMessageBox.warning(self, "Validation Error", "Please enter text to decrypt.")
            return
        if not key:
            QMessageBox.warning(self, "Validation Error", "Please enter a decryption key.")
            return
            
        try:
            plaintext = decrypt_columnar(text, key, pad)
            self.txtOutput.setPlainText(plaintext)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred during decryption: {str(e)}")
            
    def handle_clear(self):
        self.txtInput.clear()
        self.txtKey.clear()
        self.txtPad.setText("X")
        self.txtOutput.clear()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = TranspositionApp()
    window.show()
    sys.exit(app.exec_())
