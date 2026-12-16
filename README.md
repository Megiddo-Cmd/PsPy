# PsPy

PsPy는 Python으로 PSP용 게임과 애플리케이션을 만들기 위한 작은 개발 프레임워크입니다.
현재 `pspy` 브랜치는 첫 번째 수직 슬라이스입니다. PC에서 별도 창 없이 API를 검증할 수 있는 명령 버퍼와, 이후 PSP SDK 백엔드를 연결할 수 있는 모듈 구조를 제공합니다.

## 시작하기

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
python examples/hello.py
```

```python
import pspy as p

p.init("My First Game")
p.clear(p.BLACK)
p.rect(100, 100, 32, 32, p.RED)
p.text("Hello", 10, 10)
commands = p.flip()
p.quit()
```

`flip()`은 현재 프레임의 명령을 튜플로 반환합니다. 이 방식은 PSP SDK가 없는 개발 PC에서도 테스트 가능하며, 실제 PSP 출력은 이후 네이티브 백엔드에서 처리합니다. `img()`는 PNG, JPG, JPEG, BMP, WebP 파일을 검증하고 Pillow가 설치되어 있으면 이미지 크기도 읽습니다.

## 테스트

```bash
python -m unittest discover -s tests -v
```

현재 구현 범위는 API 골격, 이미지 참조, 입력 상태, 명령 버퍼, 파일 해시 기반 빌드 캐시입니다. PSP 실행 파일(`EBOOT.PBP`) 생성과 실기기 그래픽·입력·오디오 연결은 다음 단계입니다.
