import sys
import os
import hashlib
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5.QtGui import QFont
from ecc_ui import Ui_MainWindow
import ecdsa

# Supported curves mapping
SUPPORTED_CURVES = {
    "secp256k1": ecdsa.SECP256k1,
    "secp256r1": ecdsa.NIST256p,
    "nist256p": ecdsa.NIST256p,
    "secp192r1": ecdsa.NIST192p,
    "nist192p": ecdsa.NIST192p,
    "secp384r1": ecdsa.NIST384p,
    "nist384p": ecdsa.NIST384p,
    "secp521r1": ecdsa.NIST521p,
    "nist521p": ecdsa.NIST521p,
}

class ECCApp(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        
        # Connect buttons to signal slots
        self.btnGenerate.clicked.connect(self.generate_key)
        self.btnEncrypt.clicked.connect(self.encrypt_data)
        self.btnDecrypt.clicked.connect(self.decrypt_data)

    def get_curve(self):
        curve_name = self.txtCurve.text().strip().lower()
        if not curve_name:
            raise ValueError("Curve name cannot be empty.")
        if curve_name not in SUPPORTED_CURVES:
            supported_list = ", ".join(SUPPORTED_CURVES.keys())
            raise ValueError(f"Curve '{curve_name}' is not supported.\nSupported: {supported_list}")
        return SUPPORTED_CURVES[curve_name]

    def generate_key(self):
        try:
            curve = self.get_curve()
            sk = ecdsa.SigningKey.generate(curve=curve)
            vk = sk.verifying_key
            
            # Format to hex string
            priv_hex = sk.to_string().hex()
            pub_hex = vk.to_string("uncompressed").hex()
            
            self.txtPrivateKey.setText(priv_hex)
            self.txtPublicKey.setText(pub_hex)
        except Exception as e:
            QMessageBox.critical(self, "Key Generation Error", str(e))

    def encrypt_data(self):
        message_text = self.txtMessage.toPlainText()
        pub_key_hex = self.txtPublicKey.text().strip()
        
        if not message_text:
            QMessageBox.warning(self, "Validation Error", "Please enter message text to encrypt.")
            return
        if not pub_key_hex:
            QMessageBox.warning(self, "Validation Error", "Please enter/generate public key first.")
            return
            
        try:
            curve = self.get_curve()
            
            # Reconstruct verifying key from public key hex
            pub_bytes = bytes.fromhex(pub_key_hex)
            vk = ecdsa.VerifyingKey.from_string(pub_bytes, curve=curve)
            
            # Hybrid Encryption (ECIES concept):
            # 1. Generate ephemeral key pair
            ephemeral_sk = ecdsa.SigningKey.generate(curve=curve)
            ephemeral_vk = ephemeral_sk.verifying_key
            
            # 2. Compute shared point: ephemeral_priv * public_key_point
            shared_point = ephemeral_sk.privkey.secret_multiplier * vk.pubkey.point
            
            # 3. Derive symmetric key from x-coordinate
            key_len = 32 # 256 bits
            x_bytes = int(shared_point.x()).to_bytes(key_len, byteorder='big')
            sym_key = hashlib.sha256(x_bytes).digest()
            
            # 4. XOR encrypt the message
            msg_bytes = message_text.encode('utf-8')
            ciphertext_bytes = bytes([b ^ sym_key[i % len(sym_key)] for i, b in enumerate(msg_bytes)])
            
            # 5. Output format: ephemeral_public_key_hex : encrypted_payload_hex
            ephemeral_pub_hex = ephemeral_vk.to_string("uncompressed").hex()
            ciphertext = ephemeral_pub_hex + ":" + ciphertext_bytes.hex()
            
            self.txtCipher.setPlainText(ciphertext)
            self.txtPlain.clear()
        except Exception as e:
            QMessageBox.critical(self, "Encryption Error", f"Failed to encrypt: {str(e)}")

    def decrypt_data(self):
        ciphertext = self.txtCipher.toPlainText().strip()
        priv_key_hex = self.txtPrivateKey.text().strip()
        
        if not ciphertext:
            QMessageBox.warning(self, "Validation Error", "Please enter/generate cipher text to decrypt.")
            return
        if not priv_key_hex:
            QMessageBox.warning(self, "Validation Error", "Please enter/generate private key first.")
            return
            
        try:
            curve = self.get_curve()
            
            # Parse ephemeral public key and encrypted payload
            if ":" not in ciphertext:
                raise ValueError("Invalid ciphertext format. Expected 'ephemeral_pub_key:payload'")
            
            ephemeral_pub_hex, cipher_payload_hex = ciphertext.split(":")
            ephemeral_pub_bytes = bytes.fromhex(ephemeral_pub_hex)
            cipher_bytes = bytes.fromhex(cipher_payload_hex)
            
            # Reconstruct signing key and ephemeral verifying key
            sk = ecdsa.SigningKey.from_string(bytes.fromhex(priv_key_hex), curve=curve)
            ephemeral_vk = ecdsa.VerifyingKey.from_string(ephemeral_pub_bytes, curve=curve)
            
            # Compute shared secret: private_key * ephemeral_public_key_point
            shared_point = sk.privkey.secret_multiplier * ephemeral_vk.pubkey.point
            
            # Derive symmetric key from x-coordinate
            key_len = 32
            x_bytes = int(shared_point.x()).to_bytes(key_len, byteorder='big')
            sym_key = hashlib.sha256(x_bytes).digest()
            
            # XOR decrypt
            decrypted_bytes = bytes([b ^ sym_key[i % len(sym_key)] for i, b in enumerate(cipher_bytes)])
            plain_text = decrypted_bytes.decode('utf-8')
            
            self.txtPlain.setPlainText(plain_text)
        except Exception as e:
            QMessageBox.critical(self, "Decryption Error", f"Failed to decrypt: {str(e)}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = ECCApp()
    window.show()
    sys.exit(app.exec_())
