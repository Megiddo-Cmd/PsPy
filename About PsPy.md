# PsPy — Project Handoff Document

> Python-powered PlayStation Portable Development Framework  
> Project Codename: PsPy  
> Status: Early Planning / Architecture Design  
> Document Version: 1.0

---

## 1. 프로젝트 소개

**PsPy**는 Python을 사용하여 Sony PlayStation Portable(PSP)용 게임과 애플리케이션을 개발할 수 있도록 하는 개발 프레임워크 및 SDK 프로젝트다.

목표는 복잡한 PSP 네이티브 C 개발 과정을 간단한 Python API로 추상화하는 것이다.

사용자는 Python 코드를 작성하고, PsPy의 자체 컴파일러와 빌드 시스템을 통해 PSP에서 실행 가능한 프로그램을 생성한다.

최종 목표는 다음과 같다.

- Python 기반 PSP 게임 개발.
- 자체 C 언어 컴파일러 모듈 내장.
- PSP SDK 및 빌드 환경 통합.
- 이미지 자동 변환 및 최적화.
- 증분 컴파일(Incremental Compilation).
- 개발 중 코드 변경 감지 및 빠른 재빌드.
- 향후 Ruby 버전인 PsRb 개발.

## 2. 프로젝트의 핵심 철학

PsPy는 다음 원칙을 중요하게 생각한다.

1. **Simplicity:** 사용하기 쉬운 짧은 함수 이름.
2. **Performance:** PSP 하드웨어에 적합한 네이티브 성능.
3. **Automation:** 복잡한 빌드 및 에셋 변환 자동화.
4. **Incremental Compilation:** 변경된 코드만 다시 처리.
5. **Extensibility:** 나중에 Ruby 등 다른 언어도 지원할 수 있는 구조.

사용자가 복잡한 PSP SDK 내부 구조를 몰라도 게임을 만들 수 있도록 하는 것이 핵심이다.

## 3. API 설계 방향

Ruby의 Gosu 라이브러리에서 영감을 얻은 간결한 게임 개발 API를 목표로 한다.

예상 API:

```python
import pspy as p

p.init("My First Game")

player = p.img("assets/player.png")

while p.running():
    p.clear(p.BLACK)

    p.draw(player, 100, 100)

    p.flip()

p.quit()
```

예상 함수 목록:

| 함수 | 역할 |
|---|---|
| `init()` | PSP 그래픽 및 시스템 초기화 |
| `running()` | 게임 실행 상태 확인 |
| `clear()` | 화면 초기화 |
| `rect()` | 사각형 그리기 |
| `draw()` | 이미지 그리기 |
| `img()` | 이미지 로드 |
| `text()` | 텍스트 출력 |
| `key()` | PSP 버튼 입력 |
| `snd()` | 사운드 재생 |
| `flip()` | 화면 출력 갱신 |
| `quit()` | 프로그램 종료 |
| `build()` | 프로젝트 빌드 |
| `watch()` | 파일 변경 감시 |
| `live()` | 개발 모드 실행 |

위 API는 확정된 구현이 아닌 초기 설계안이다.

## 4. 전체 기술 아키텍처

PsPy는 크게 네 가지 주요 계층으로 구성한다.

### 4.1 Python API

사용자가 직접 사용하는 인터페이스.

역할:
- 그래픽 함수.
- 이미지 로딩.
- 사운드.
- 입력 처리.
- 게임 루프.
- 시스템 기능.

### 4.2 Compiler

PsPy 내부에 포함되는 C 기반 컴파일러.

예정 파일:
- `compiler.h`
- `compiler.c`
- `lexer.h`
- `lexer.c`
- `parser.h`
- `parser.c`
- `codegen.h`
- `codegen.c`

역할:
- Python 소스 분석.
- 토큰 생성.
- 구문 분석.
- 코드 생성.
- 오류 처리.

초기 개발에서는 Python 전체 문법을 지원하려고 하지 않는다. 제한된 Python 문법부터 지원하고 점진적으로 확장한다.

### 4.3 Runtime

PSP에서 실행될 네이티브 런타임.

예정 파일:
- `runtime.h`
- `runtime.c`
- `graphics.h`
- `graphics.c`
- `input.h`
- `input.c`
- `audio.h`
- `audio.c`
- `image.h`
- `image.c`

역할:
- PSP 그래픽 시스템 제어.
- 컨트롤러 입력.
- 이미지 렌더링.
- 사운드 재생.
- 메모리 관리.
- Python 프로그램 실행 지원.

### 4.4 PSP SDK

기존 PSP SDK를 통합하여 네이티브 프로그램을 빌드한다.

목표 출력:
- PSP 실행 파일.
- EBOOT.PBP.

중요: PSP SDK와 빌드 도구는 라이선스 및 배포 조건을 확인해야 한다. SDK를 무조건 자체 제작하거나 무단으로 재배포하지 않는다.

## 5. 컴파일 파이프라인

초기 권장 파이프라인:

```text
Python Source
     |
     v
Lexer
     |
     v
Parser
     |
     v
Intermediate Representation
     |
     v
C Code Generator
     |
     v
Generated C Code
     |
     v
PSP Compiler / Linker
     |
     v
EBOOT.PBP
```

C 코드를 생성하는 방식은 초기 구현 및 디버깅에 유리하다.

다만 일반적인 Python 문법과 동작을 완벽하게 C로 변환하는 것은 매우 어려우므로, 초기에는 지원할 문법을 명확히 제한한다.

## 6. PsPy Pulse — 증분 컴파일 시스템

프로젝트의 주요 차별화 기능.

웹 개발에서 React의 변경 기반 업데이트 방식에서 영감을 얻었다.

목표:

- 소스 파일 변경 감지.
- 이전 컴파일 결과 캐싱.
- 변경된 함수와 모듈 식별.
- 의존성 분석.
- 필요한 부분만 재컴파일.
- 최종 결과물에 변경 사항 반영.

예상 구조:

```text
PsPy Pulse
    |
    v
File Watcher
    |
    v
Change Detector
    |
    v
Dependency Graph
    |
    v
Incremental Compiler
    |
    v
Build Cache
    |
    v
Updated Build
```

예를 들어 `update()`만 수정했다면 변경되지 않은 `draw()`는 기존 컴파일 결과를 재사용한다.

주의할 점:

C 코드의 함수만 재컴파일하는 것과 최종 실행 파일을 다시 링크하는 것은 별개의 작업이다.

초기에는 개발 PC에서 증분 빌드를 구현하고, 이후 PSP 실기기에서의 라이브 업데이트를 연구한다.

## 7. 이미지 처리 시스템

PsPy는 이미지 자동 변환 기능을 제공한다.

사용자가 JPG, JPEG, PNG, BMP, WebP 등을 입력하면 자동으로 PSP용 텍스처 데이터로 변환하는 것이 목표다.

### Python 이미지 처리

권장 라이브러리:
- Pillow

설치:

```bash
pip install Pillow
```

예상 기능:

- 이미지 로딩.
- 크기 조절.
- 비율 유지.
- 투명도 처리.
- 이미지 포맷 변환.
- 이미지 최적화.
- 에셋 캐싱.

### PSP 텍스처 포맷

초기 지원을 검토할 포맷:

| 포맷 | 비트 수 |
|---|---:|
| RGBA8888 | 32 |
| RGB5650 | 16 |
| RGBA5551 | 16 |
| RGBA4444 | 16 |
| Indexed 8-bit | 8 |
| Indexed 4-bit | 4 |

PNG는 개발용 입력 포맷으로 사용하고, 실제 PSP에서는 디코딩된 PSP 호환 텍스처 데이터를 사용한다.

PSP 텍스처의 크기 제한, 정렬, 메모리 배치 및 GPU 요구 사항도 고려한다.

`.gim`이라는 자체 에셋 확장자를 사용할 수 있지만, Sony의 기존 GIM 이미지 포맷과 혼동되지 않도록 별도의 명세를 정의해야 한다.

## 8. 예상 프로젝트 디렉터리

```text
PsPy/
│
├── pspy/
│   ├── __init__.py
│   │
│   ├── graphics.py
│   ├── input.py
│   ├── audio.py
│   ├── system.py
│   │
│   ├── image/
│   │   ├── __init__.py
│   │   ├── loader.py
│   │   ├── resize.py
│   │   ├── convert.py
│   │   └── optimize.py
│   │
│   ├── compiler/
│   │   ├── compiler.h
│   │   ├── compiler.c
│   │   ├── lexer.h
│   │   ├── lexer.c
│   │   ├── parser.h
│   │   ├── parser.c
│   │   ├── codegen.h
│   │   └── codegen.c
│   │
│   └── runtime/
│       ├── runtime.h
│       ├── runtime.c
│       ├── graphics.h
│       ├── graphics.c
│       ├── input.h
│       ├── input.c
│       ├── image.h
│       └── image.c
│
├── sdk/
│   └── PSP SDK integration
│
├── tools/
│   ├── build.py
│   └── image_converter.py
│
├── examples/
│   ├── hello.py
│   └── image_demo.py
│
├── tests/
│
├── README.md
└── pyproject.toml
```

이 구조는 초기 설계안이며, 실제 구현에 맞춰 수정할 수 있다.

## 9. 개발 로드맵

### PsPy 0.1 — Image Tools
- Pillow 연동.
- 이미지 변환.
- 이미지 크기 조절.
- 이미지 캐시.
- PSP 텍스처 변환 기초.

### PsPy 0.2 — Graphics
- PSP 그래픽 초기화.
- 사각형 그리기.
- 이미지 렌더링.
- 텍스트 출력.
- 버튼 입력.

### PsPy 0.3 — Compiler
- Lexer 구현.
- Parser 구현.
- 변수 및 함수 지원.
- 제한적인 Python 문법 지원.
- C 코드 생성.

### PsPy 0.4 — Pulse
- 파일 감시.
- 변경 감지.
- 컴파일 캐시.
- 의존성 분석.
- 증분 빌드.

### PsPy 0.5 — SDK Integration
- PSP SDK 통합.
- 빌드 자동화.
- 링킹.
- EBOOT.PBP 생성.
- PPSSPP 및 PSP 실기기 테스트.

## 10. 향후 프로젝트: PsRb

PsPy 개발 이후 Ruby 기반 PSP 개발 프레임워크인 PsRb를 만들 계획이다.

PsRb는 Ruby의 Gosu와 유사한 개발 경험을 목표로 한다.

장기적으로 다음 요소를 공유할 수 있도록 설계한다.

- PSP 네이티브 런타임.
- 그래픽 엔진.
- 입력 시스템.
- 이미지 처리 파이프라인.
- 빌드 시스템.

단, Python과 Ruby의 언어 런타임 및 컴파일러는 별도로 구현해야 한다.

## 11. 개발자의 현재 지식 수준

프로젝트 개발자는 다음과 같은 프로그래밍 지식을 가지고 있다.

- C 언어 기초.
- Python 기초.
- Python 클래스 개념 일부 이해.
- C 전처리기와 헤더 가드의 기초를 학습 중.

따라서 AI는 어려운 개념을 한꺼번에 설명하지 말고 단계적으로 교육해야 한다.

설명 방식:
1. 개념을 쉬운 한국어로 설명한다.
2. 짧은 코드 예제를 제공한다.
3. 코드가 어떻게 작동하는지 설명한다.
4. 직접 해볼 수 있는 작은 과제를 제시한다.
5. 결과를 확인하고 다음 단계로 진행한다.

개발자가 직접 코드를 작성하고 이해하는 것을 우선한다.

## 12. 다른 AI에게 전달하는 작업 지침

이 프로젝트를 이어받는 AI는 다음 원칙을 지킨다.

1. 기본 설명 언어는 한국어로 한다.
2. 코드와 함수 이름은 영어를 사용한다.
3. 사용자의 C 및 Python 기초 수준에 맞춰 설명한다.
4. 프로젝트 구조와 기존 설계를 존중한다.
5. 구현되지 않은 기능을 구현 완료라고 주장하지 않는다.
6. 실제 PSP SDK와 하드웨어 제약을 고려한다.
7. 한 번에 너무 많은 코드를 작성하지 않는다.
8. 가능한 한 작은 단위로 개발한다.
9. 코드를 제공할 때 각 파일의 경로를 명시한다.
10. 오류가 발생하면 원인을 분석하고 해결 과정을 설명한다.
11. 사용자가 직접 개발할 수 있도록 사고 과정과 기술적 원리를 가르친다.
12. 기술적으로 더 나은 설계가 있다면 이유와 대안을 설명한다.

## 13. 현재 진행 상황

현재 프로젝트는 기획 및 아키텍처 설계 단계다.

논의된 주요 아이디어:

- PsPy라는 프로젝트 이름.
- Gosu에서 영감을 얻은 간단한 Python API.
- 모듈 내부에 포함되는 C 기반 컴파일러.
- React의 부분 업데이트 방식에서 영감을 얻은 증분 컴파일.
- PsPy Pulse라는 증분 컴파일 시스템 이름.
- Pillow 기반 이미지 처리.
- JPG, WebP 등 다양한 입력 이미지 포맷 지원.
- PSP 텍스처 포맷 변환.
- 향후 Ruby 버전 PsRb 개발.

아직 실제 컴파일러, 런타임, PSP SDK 통합, 이미지 변환 시스템이 완성된 것은 아니다.

---

# 최종 목표

**PsPy: Make PSP development simple with Python.**

Python을 사용하는 사람이 복잡한 PSP 네이티브 개발 지식 없이도 PSP 게임을 만들 수 있도록 하는 것이 프로젝트의 궁극적인 목표다.

작게 시작하고, 직접 구현하고, 테스트하면서 완성해 나간다.