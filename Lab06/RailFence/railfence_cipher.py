import sys
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
# Import lớp Ui_MainWindow từ file chứa giao diện của bạn (giả định file UI đặt tên là ui/railfence.py hoặc cùng thư mục)
# Nếu bạn để file UI ở thư mục ui và đặt tên là railfence.py, hãy giữ nguyên dòng dưới:
from ui.railfence import Ui_MainWindow 

class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        # Kết nối sự kiện Click của các nút bấm tới hàm xử lý
        self.ui.btn_encrypt.clicked.connect(self.call_api_encrypt)
        self.ui.btn_decrypt.clicked.connect(self.call_api_decrypt)

    def call_api_encrypt(self):
        # Địa chỉ API mã hóa Rail Fence (bạn thay đổi /api/... cho khớp với Backend của bạn)
        url = "http://127.0.0.1:5000/api/railfence/encrypt"
        
        # Lấy Key từ ô txt_key, ép kiểu về số nguyên (int) vì Rail Fence sử dụng số đường ray làm key
        try:
            key = int(self.ui.txt_key.toPlainText().strip())
        except ValueError:
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Warning)
            msg.setText("Khóa (Key) phải là một số nguyên hợp lệ!")
            msg.exec_()
            return

        payload = {
            "message": self.ui.txt_plain.toPlainText(),
            "key": key
        }
        
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                data = response.json()
                
                # Hiển thị kết quả mã hóa vào ô Cipher Text
                self.ui.txt_cipher.setPlainText(data.get("encrypted_message", ""))
                
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Information)
                msg.setText("Encrypted Successfully")
                msg.exec_()
            else:
                print("Error while calling API: Status code", response.status_code)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)

    def call_api_decrypt(self):
        # Địa chỉ API giải mã Rail Fence
        url = "http://127.0.0.1:5000/api/railfence/decrypt"
        
        # Lấy Key từ ô txt_key và kiểm tra hợp lệ
        try:
            key = int(self.ui.txt_key.toPlainText().strip())
        except ValueError:
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Warning)
            msg.setText("Khóa (Key) phải là một số nguyên hợp lệ!")
            msg.exec_()
            return

        payload = {
            "ciphertext": self.ui.txt_cipher.toPlainText(),
            "key": key
        }
        
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                data = response.json()
                decrypted_msg = data.get("decrypted_message")

                # Kiểm tra lỗi giải mã từ phía Backend trả về nếu có
                if decrypted_msg is False or decrypted_msg is None:
                    msg = QMessageBox()
                    msg.setIcon(QMessageBox.Critical)
                    msg.setText("Giải mã thất bại! Vui lòng kiểm tra lại Ciphertext hoặc Khóa.")
                    msg.exec_()
                    return

                # Đưa kết quả giải mã ngược lại ô Plain Text
                self.ui.txt_plain.setPlainText(str(decrypted_msg))
                
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Information)
                msg.setText("Decrypted Successfully")
                msg.exec_()
            else:
                print("Error while calling API: Status code", response.status_code)
        except requests.exceptions.RequestException as e:
            print("Error: %s" % e)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())