# 도커 컴포즈

> **도커 버전: 28.3.2**

## 실행 순서

1. 윈도우에 Docker 설치 후 **Docker Desktop 실행**
2. 터미널 열고 프로젝트 폴더로 이동  
   ```
   cmd 기준
   cd ...\server
   ```
3. `server` 폴더 안에서 컨테이너 실행  
   ```
   docker compose start
   ```
   - 실행 안 되면  
     ```
     docker compose down (중간에 문제 생기면)
     docker compose up --build
     ```
4. 로컬 OS(Windows10/11)에서 **방화벽 > 고급 설정 > 인바운드 규칙**에서 `8080` 포트 열기
5. 테스트  
   - 기본 접속: [http://localhost:8080](http://localhost:8080)  
   - 헬스 체크: [http://localhost:8080/health](http://localhost:8080/health)  
   - DB 리스트 확인: [http://localhost:8080/db/list](http://localhost:8080/db/list)  
   - DB 상태 확인: [http://localhost:8080/db/status](http://localhost:8080/db/status)

## 컨테이너 상태 확인
```
docker ps -a
```
- 현재 실행 중이거나 종료된 컨테이너 상태 확인 가능
- 도커 데스크탑에서 UI로도 확인 가능
- 프록시서버(nginx), API(3개), AI, DB(로컬 DB폴더 마운트해서 사용) 서버로 구성
