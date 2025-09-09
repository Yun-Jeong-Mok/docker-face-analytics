import cv2
import requests
import time
import argparse
import os

def get_face_verification_result(image, server_url):
    """이미지를 서버에 전송하여 얼굴 인증 결과 받기."""
    temp_path = f"temp_match_{int(time.time())}.jpg"
    cv2.imwrite(temp_path, image)
    try:
        with open(temp_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{server_url}/verify", files=files)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"서버 오류: {response.status_code}")
            return None
    except Exception as e:
        print(f"서버 요청 실패: {e}")
        return None
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

def main():
    parser = argparse.ArgumentParser(description='카메라로 얼굴을 촬영해 서버에 인증 요청')
    parser.add_argument('--server', default='http://10.147.17.113:8080', help='서버 URL')
    parser.add_argument('--camera', type=int, default=0, help='카메라 ID')
    parser.add_argument('--threshold', type=float, default=0.7, help='유사도 임계값')
    args = parser.parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("스페이스바: 촬영 및 인증, q: 종료")
    while True:
        ret, frame = cap.read()
        if not ret:
            print("프레임을 읽을 수 없습니다.")
            break
        cv2.imshow('Face Match', frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == 32:  # 스페이스바
            print("촬영 및 서버에 인증 요청 중...")
            result = get_face_verification_result(frame, args.server)
            if result:
                if result.get('인증') == '성공' and result.get('유사도', 0) >= args.threshold:
                    print(f"[인증 성공] ID: {result.get('ID')}, 유사도: {result.get('유사도'):.2f}")
                else:
                    print(f"[인증 실패] 유사도: {result.get('유사도', 0):.2f}")
            else:
                print("서버 응답 오류 또는 얼굴 감지 실패")
    cap.release()
    try:
        cv2.destroyAllWindows()
    except cv2.error:
        pass

if __name__ == "__main__":
    main()