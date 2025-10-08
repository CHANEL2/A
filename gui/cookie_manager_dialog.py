import requests
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout, QMessageBox, QTabWidget, QTextBrowser
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtCore import QUrl

from module.data_manager import loadCookies, saveCookies, getBaseUrl


class CookieManagerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("쿠키관리")
        self.resize(500, 400)

        main_layout = QVBoxLayout(self)

        # 1) 안내 탭 생성
        tabs = QTabWidget()
        tabs.setDocumentMode(False)
        # — 치지직 안내 탭
        chzzk_tab = QTextBrowser()
        chzzk_tab.setHtml("""
            <h3>치지직 쿠키 추출 방법</h3>
            <ol>
              <li>네이버 페이지(<code>http://www.naver.com</code>) 에 로그인</li>
              <li>F12 → Application 탭 → 좌측 Cookies → http://www.naver.com 선택</li>
              <li><code>NID_SES</code>, <code>NID_AUT</code> 값을 복사</li>
              <li>아래 폼에 붙여넣기 후 저장</li>
            </ol>
        """)
        # — 유튜브 안내 탭
        yt_tab = QTextBrowser()
        yt_tab.setOpenExternalLinks(True)
        yt_tab.setHtml("""
            <h3>유튜브 쿠키 추출 방법</h3>
            <ol>
              <li>크롬에 <a href="https://chrome.google.com/webstore/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc" target="_blank">Get cookies.txt LOCALLY</a> 설치</li>
              <li>유튜브에 로그인 후 확장 프로그램 실행</li>
              <li>"Copy" 버튼 클릭 → 쿠키 값 복사</li>
              <li><code>recordWEB/json/ycookie.txt</code> 파일을 열어 붙여넣고 저장</li>
            </ol>
        """)
        tabs.addTab(chzzk_tab, "치지직 안내")
        tabs.addTab(yt_tab, "유튜브 안내")
        main_layout.addWidget(tabs)

        # 2) 기존 폼 레이아웃
        form_layout = QFormLayout()
        self.fields = {}
        cookie_data = loadCookies()
        for key, value in cookie_data.items():
            label = QLabel(f"{key}:")
            edit  = QLineEdit(str(value))
            form_layout.addRow(label, edit)
            self.fields[key] = edit
        if not self.fields:
            form_layout.addRow(QLabel("(cookie.json에 등록된 쿠키 없음)"))
        main_layout.addLayout(form_layout)

        # 3) 버튼 영역
        btn_row = QHBoxLayout()
        save_btn   = QPushButton("저장")
        cancel_btn = QPushButton("취소")
        save_btn.setMinimumHeight(40)
        cancel_btn.setMinimumHeight(40)

        # 버튼 역할 지정
        save_btn.setProperty("variant", "primary")   
        cancel_btn.setProperty("variant", "secondary") 

        btn_row.addWidget(save_btn)
        btn_row.addWidget(cancel_btn)
        main_layout.addLayout(btn_row)

        # 4) 시그널 연결
        save_btn.clicked.connect(self.saveCookies)
        cancel_btn.clicked.connect(self.close)

    def saveCookies(self):
        new_data = {key: edit.text().strip() for key, edit in self.fields.items()}
        try:
            base_url = getBaseUrl()
            url = f"{base_url}/cookies"
            response = requests.post(url, json=new_data)
            if response.status_code == 200:
                QMessageBox.information(self, "쿠키값 저장", "쿠키값이 저장되었습니다.")
            else:
                raise Exception(response.json().get("detail", "오류 발생"))
        except Exception as e:
            QMessageBox.warning(self, "오류", f"쿠키 저장 중 오류 발생: {e}")
        self.close()