# RefOverlay

그림 프로그램 위에 반투명한 참고 이미지나 영상을 띄우고, 마우스는 아래로 통과시켜 방해 없이 그릴 수 있게 해주는 Windows용 도구입니다.

## 왜 필요한가요?

포즈, 얼굴 비율, 배경 투시, 애니메이션 프레임을 참고할 때 창을 왔다 갔다 하지 않아도 됩니다. 참고 자료를 그림 위에 겹쳐 둔 채 클립 스튜디오, 포토샵 등에서 바로 그릴 수 있습니다.

## 주요 기능

| 기능 | 설명 |
| --- | --- |
| 이미지 열기 | PNG, JPG, WEBP, BMP |
| 영상 열기 | MP4, MOV, AVI, MKV, WEBM, WMV (소리 없음) |
| 투명도 조절 | 5% ~ 100% |
| 크기 조절 | 비율을 유지하며 5% ~ 400% |
| PIN | 다른 창 위에 항상 표시 |
| 마우스 통과 | 클릭이 아래 프로그램으로 전달됨 |
| 분리된 컨트롤 창 | 통과 중에도 버튼 조작 가능 |
| 배경 투명 | 이미지만 떠 있는 것처럼 표시 |
| 재생 속도 | 0.01배 ~ 4배 |
| 프레임 이동 | 영상을 한 프레임씩 앞뒤로 이동 |
| 좌우 반전, 흑백 | 형태와 명암 확인 |

## 파일 구성

| 파일 | 설명 |
| --- | --- |
| `ref_overlay.py` | 프로그램 소스 코드 |
| `build_exe.bat` | exe를 만들어 주는 스크립트 |
| `README.md` | 설명서 |

## 설치 및 실행 (Windows)

1. [python.org](https://www.python.org/downloads/)에서 Python을 설치합니다. 설치할 때 **Add python.exe to PATH**를 체크하세요.
2. 이 페이지의 **Code → Download ZIP**을 눌러 내려받고 압축을 풉니다.
3. `build_exe.bat`을 더블클릭하고 빌드가 끝날 때까지 기다립니다.
4. 새로 생긴 `dist` 폴더의 `RefOverlay.exe`를 실행합니다.

exe 없이 바로 실행하려면 압축을 푼 폴더에서 명령창을 열고 입력합니다.

```
py -m pip install pillow opencv-python
py ref_overlay.py
```

## 사용 방법

1. 그림 프로그램을 켭니다.
2. RefOverlay를 실행하고 이미지나 영상을 엽니다.
3. 끌어서 위치를 옮기고, 마우스 휠이나 파란 손잡이로 크기를 맞춥니다.
4. 투명도를 조절합니다 (예: 40~60%).
5. **통과**를 켜고 그림을 그립니다.

## 단축키

| 단축키 | 동작 |
| --- | --- |
| Ctrl+Alt+T | 마우스 통과 켜기/끄기 |
| Ctrl+Alt+H | 참고 이미지 숨기기/보이기 |
| Ctrl+Alt+Space | 영상 재생/정지 |
| Ctrl+Alt+, / . | 이전/다음 프레임 |
| Ctrl+Alt+PageUp / PageDown | 투명도 올리기/내리기 |

## 기술 스택

Python, Tkinter, Pillow, OpenCV, PyInstaller
