import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from transposition_ui import Ui_MainWindow
from transposition_cipher import encrypt_columnar, decrypt_columnar

class TranspositionApp(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        
        # Connect buttons
        self.btnEncrypt.clicked.connect(self.handle_encrypt)
        self.btnDecrypt.clicked.connect(self.handle_decrypt)

    def handle_encrypt(self):
        text = self.txtInput.toPlainText()
        key = self.txtKey.text().strip()
        
        if not text:
            QMessageBox.warning(self, "Validation Error", "Please enter input text to encrypt.")
            return
            
        # If no key is specified, fallback to simulated reverse-string transposition for easy demo
        if not key:
            result = text[::-1]
            self.txtResult.setPlainText(result)
            return
            
        try:
            # Columnar Transposition (uses default padding 'X')
            ciphertext = encrypt_columnar(text, key, 'X')
            self.txtResult.setPlainText(ciphertext)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred during encryption: {str(e)}")

    def handle_decrypt(self):
        text = self.txtInput.toPlainText()
        key = self.txtKey.text().strip()
        
        if not text:
            QMessageBox.warning(self, "Validation Error", "Please enter input text to decrypt.")
            return
            
        # If no key is specified, fallback to simulated reverse-string transposition for easy demo
        if not key:
            result = text[::-1]
            self.txtResult.setPlainText(result)
            return
            
        try:
            # Columnar Transposition
            plaintext = decrypt_columnar(text, key, 'X')
            self.txtResult.setPlainText(plaintext)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred during decryption: {str(e)}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = TranspositionApp()
    window.show()
    sys.exit(app.exec_())
