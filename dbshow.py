import requests

SERVER_URL = "http://10.147.17.113:8080"  # 도커 서버 주소로 변경

def show_db_status():
    resp = requests.get(f"{SERVER_URL}/db/status")
    print("DB 상태:", resp.json())

def show_db_list():
    resp = requests.get(f"{SERVER_URL}/db/list")
    print("응답 원본:", resp.json())  # 구조 확인용
    data = resp.json()

if __name__ == "__main__":
    show_db_status()
    show_db_list()
