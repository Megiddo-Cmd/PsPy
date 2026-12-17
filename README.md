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

## 추가 모듈

### PSP 텍스처 변환

Pillow로 이미지를 읽은 뒤 PSP에서 자주 사용하는 픽셀 포맷으로 변환할 수 있습니다.

```python
from pspy.image.converter import convert_file

convert_file("assets/player.png", "build/player.rgba", "RGBA8888")
convert_file("assets/player.png", "build/player565.bin", "RGB5650")
```

지원 포맷은 `RGBA8888`, `RGB5650`, `RGBA5551`, `RGBA4444`, `INDEXED8`, `INDEXED4`입니다.

### 제한된 Python 프런트엔드

현재 컴파일러 단계는 전체 Python을 지원하지 않고 `p.init()`, `p.clear()`, `p.rect()`, `p.draw()`, `p.text()`, `p.key()`, `p.flip()`, `p.quit()` 호출을 분석합니다.

```python
from pspy.compiler import module_stub, parse

calls = parse('import pspy as p\np.init("Demo")\np.flip()')
assembly = module_stub("Demo")
```

`module_stub()`는 PSP 모듈 정보와 `main` 진입점을 포함한 최소 MIPS 어셈블리를 생성합니다. 아직 Python 코드를 완전한 PSP 실행 파일로 변환하거나 게임 로직을 MIPS로 생성하는 단계는 아닙니다.

### PSP SDK 래퍼

저장소의 `pspdev/bin` 도구를 `Toolchain`으로 호출할 수 있습니다.

```python
from pspy.sdk import Toolchain

sdk = Toolchain("pspdev")
sdk.assemble("build/main.s", "build/main.o")
sdk.fixup_imports("build/EBOOT.ELF")
```

도구에 실행 권한이 없으면 래퍼가 현재 사용자 권한으로 실행 비트를 보정합니다.

현재 구현 범위는 API 골격, 이미지 참조·변환, 입력 상태, 명령 버퍼, 파일 해시 기반 빌드 캐시, ABI 버튼 상수, 제한된 AST 프런트엔드, 최소 MIPS 모듈 스텁, PSP SDK CLI 래퍼입니다. PSP 실기기 그래픽·입력·오디오 연결과 완전한 `EBOOT.PBP` 자동 생성 파이프라인은 다음 단계입니다.

## 기본 GUI 앱

`pspy.gui`는 별도 창 없이 기존 명령 버퍼로 렌더링되는 기본 GUI 툴킷입니다. 나중에 PSP 네이티브 렌더러를 연결해도 앱 코드와 위젯 코드는 유지할 수 있습니다.

```python
import pspy as p

app = p.App("Settings")
panel = app.add(p.Panel(direction="vertical"))
panel.add(p.Label("User settings"))
name = panel.add(p.TextInput(placeholder="Name"))
updates = panel.add(p.CheckBox("Enable updates", checked=True))
volume = panel.add(p.Slider(0, 100, 70))
panel.add(p.Button("Save", on_click=lambda button: print(name.value)))

app.run(frames=1)  # 실제 앱에서는 frames를 생략
```

제공 위젯은 `Window`, `Panel`, `Label`, `Button`, `CheckBox`, `Slider`, `TextInput`입니다. `Tab`으로 포커스를 이동하고, `pointer_down`/`pointer_up` 이벤트로 버튼과 입력 필드를 조작할 수 있습니다.

```python
window = p.Window("About PsPy", width=400, height=180)
window.add(p.Label("Python-powered PSP development"))
app.add(window)
```

테스트나 다른 입력 백엔드에서는 이벤트를 직접 넣을 수 있습니다.

```python
app.post(p.Event("pointer_down", x=20, y=80))
app.post(p.Event("pointer_up", x=20, y=80))
app.post(p.Event("text_input", text="Junho"))
app.post(p.button_event("tab"))
```

현재 GUI는 480x272 PSP 화면을 기본 크기로 사용하며, 명령 버퍼 기반이라 PC에서 위젯 상태와 렌더링 명령을 테스트할 수 있습니다. 실제 PSP 버튼 스캔과 화면 출력은 네이티브 백엔드 연결 단계가 남아 있습니다.
