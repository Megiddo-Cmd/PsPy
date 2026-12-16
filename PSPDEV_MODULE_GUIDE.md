# `pspdev/` 분석: 추가 C/H 파일 없이 순수 Python만으로 PsPy 제작하기

> 기준: 현재 워크스페이스 `pspdev/` 디렉터리 실측 분석  
> 목표: **추가 `.c` / `.h` 파일을 생성하거나 작성하지 않고**, Python 코드만으로 `pspdev/`의 도구를 불러와 PSP 실행 파일(`EBOOT.PBP`)을 만드는 구조 정리

---

## 1. 결론부터: C/H 없이 순수 Python만으로 가능한가?

**가능합니다.** 단, **"어떻게 C/H 없이 PSP 기계어를 만들 것인가"**를 정확히 이해해야 합니다.

1. **`pspdev/` 안의 `.a` 라이브러리들은 이미 컴파일된 MIPS 바이너리입니다.**
   - `pspdev/psp/sdk/lib/libpsp*.a`, `pspdev/psp/lib/lib*.a`는 링크만 하면 바로 호출할 수 있는 기계어 묶음입니다.
   - **`.h` 파일은 C 컴파일러(`cc1`)에게만 필요한 선언문**일 뿐, **링커(`psp-ld`) 단계에서는 `.h`도 `.c`도 전혀 필요하지 않습니다.**
2. **유일하게 필요한 것: 진입점(`main`)과 모듈 정보(`module_info`), 그리고 사용자 로직의 `.o` 파일**
   - `pspdev/psp/lib/crt0.o`의 심볼을 확인한 결과, 부트스트랩 코드(`_start`)가 최종적으로 **`main` 심볼**을 호출하고, PSP 커널이 **`.rodata.sceModuleInfo` 섹션(`module_info`)**을 읽습니다.
   - 따라서 추가 `.c`/`.h` 파일을 만들지 않으려면, **Python이 C 코드 대신 다음 둘 중 하나를 직접 생성**하면 됩니다.
     - **방식 A (현실적 추천): Python → MIPS 어셈블리(`.s`) 생성 → `pspdev/bin/psp-as`로 `.o` 변환**
     - **방식 B (완전 바이너리): Python `struct`로 MIPS ELF32 오브젝트(`.o`) 바이트를 직접 생성**

> [!IMPORTANT]
> **Windows 환경 주의사항**  
> 현재 `pspdev/bin/`의 실행 파일(`psp-as`, `psp-gcc`, `psp-ld`, `mksfoex`, `pack-pbp` 등)은 **Linux ELF 바이너리(`\x7fELF`)**입니다.  
> Windows에서 순수 Python으로 이 도구들을 `subprocess`로 호출하려면 **`wsl`을 통해 실행**하거나 **Windows용 `pspdev` 툴체인으로 교체**해야 합니다.

---

## 2. C/H 없이 `pspdev/`에서 불러와야 할 구성요소 총정리

### 2.1 호스트(PC) 측 Python 모듈이 `subprocess`로 불러올 도구 (`pspdev/bin/`)

C 컴파일러 단계를 빼고, **어셈블 → 링크 → PSP 패키징** 도구만 Python 모듈로 감쌉니다.

| 순서 | `pspdev/bin/` 도구 | 역할 (C/H 미사용 기준) | Python 래퍼 모듈 역할 |
|---:|---|---|---|
| 1 | `psp-as` *(방식 A)* | Python이 만든 MIPS 어셈블리(`.s` 또는 stdin `-`) → `.o` 오브젝트 변환 | `assemble(asm_text) -> .o` |
| 2 | `bin2o` | PNG에서 변환한 텍스처/사운드 바이너리를 **C 배열 없이 바로 `.o` 심볼로 변환** | `pack_asset_obj(raw_bytes, symbol) -> .o` |
| 3 | `psp-gcc` *(링커 드라이버로만 사용)* 또는 `psp-ld` | `.c` 입력 없이 **`.o` + `.a` 파일들만 받아 `.elf`로 링크** (`crt0.o`, `crtbegin.o`, `libcglue.a`, `libgcc` 자동 연결) | `link_elf(objs, libs) -> .elf` |
| 4 | `psp-fixup-imports` | `.elf` 안의 PSP 시스템 콜/스텁 임포트 테이블 보정 (**필수**) | `fixup_imports(elf)` |
| 5 | `psp-strip` *(또는 `psp-prxgen`)* | 디버그 심볼 제거 (`BUILD_PRX=1` 시 `psp-prxgen`) | `strip_elf(elf)` |
| 6 | `mksfoex` | `PARAM.SFO` 생성 (제목, `MEMSIZE`, 버전) | `make_sfo(title)` |
| 7 | `pack-pbp` | `PARAM.SFO` + 실행 바이너리 + 아이콘(`NULL` 가능) → **`EBOOT.PBP`** 생성 | `pack_pbp(...)` |
| 보조 | `psp-config`, `psp-pkg-config` | SDK 경로 및 라이브러리 링크 플래그 조회 | 경로/플래그 자동 탐지 |

> [!TIP]
> **`psp-gcc`를 쓰는 이유**: `psp-gcc`에 `.c` 파일 대신 **`.o` 파일들만 넘기면 C 컴파일은 전혀 수행하지 않고 링커 드라이버로만 동작**합니다. 덕분에 `crt0.o`, `crti.o`, `crtbegin.o`, `crtend.o`, `crtn.o`, `libc.a`, `libcglue.a`, `elf_mipsallegrexel_psp.x` 경로를 일일이 `psp-ld`에 넘기는 수고를 덜 수 있습니다.

---

### 2.2 타깃(PSP) 링크 시 불러와야 할 바이너리 라이브러리 (`pspdev/psp/sdk/lib/` & `pspdev/psp/lib/`)

C 코드에서 `#include`를 하지 않는 대신, Python 코드젠이 해당 함수 심볼을 `jal <함수명>` 형태로 호출하고 링크 단계에서 아래 `.a` 라이브러리들을 불러오면 됩니다.

#### ① 필수 부트스트랩 & 시스템 (`init`, `running`, `quit`)
- **자동 링크되는 기본 파일** (`psp-gcc` 링커 드라이버 사용 시):
  - `pspdev/psp/lib/crt0.o`, `libc.a`, `libcglue.a`, `libpspuser.a`, `libpspkernel.a`
- **기본 SDK 라이브러리** (`build.mak` 기본값):
  - `-lpspdebug -lpspdisplay -lpspge -lpspctrl -lpspnet -lpspnet_apctl`
- **Python 코드젠이 직접 방출해야 하는 필수 심볼** ([pspmoduleinfo.h](file:///C:/Users/%EC%9E%84%EC%A4%80%ED%98%B8/Desktop/PsPy/pspdev/psp/sdk/include/pspmoduleinfo.h) 구조 기준):
  - `.rodata.sceModuleInfo` 섹션의 `module_info` 구조체 (모듈 속성, 버전, 이름 27바이트, `_gp`, `__lib_ent_top/bottom`, `__lib_stub_top/bottom`)
  - `sce_newlib_attribute` (예: `THREAD_ATTR_USER | THREAD_ATTR_VFPU`)
  - `main` 함수 진입점 및 종료 콜백 등록(`sceKernelCreateThread`, `sceKernelStartThread`, `sceKernelCreateCallback`, `sceKernelRegisterExitCallback`)
- **참고 (특수 우회 옵션)**: `pspdev/psp/lib/libSDL2main.a` 안에는 이미 `module_info`, `sce_newlib_attribute`, `main`, `sdl_psp_exit_callback`이 컴파일되어 들어있어, SDL2 기반일 경우 `SDL_main` 심볼만 제공해도 됩니다.

#### ② 그래픽 & 화면 출력 (`clear`, `rect`, `draw`, `flip`)
- **추천 조합 (경량 네이티브)**:
  - 라이브러리: `-lpspgum -lpspgu -lpspvram -lpspdisplay -lpspge`
  - 주요 호출 심볼:
    - `sceDisplayWaitVblankStart`, `sceDisplaySetFrameBuf` (`libpspdisplay.a`)
    - `sceGuInit`, `sceGuStart`, `sceGuFinish`, `sceGuSync`, `sceGuClear`, `sceGuClearColor`, `sceGuDrawArray`, `sceGuSwapBuffers`, `sceGuTexMode`, `sceGuTexImage` (`libpspgu.a`)
    - `vramalloc`, `vfree` (`libpspvram.a`)
- **고수준 단일 라이브러리 대안** (`pspdev/psp/lib/`):
  - `libSDL2.a`, `libraylib.a`, `libya2d.a`, `libosl.a` 등도 `.a`로 이미 존재하므로, 링크만 추가하면 심볼 호출 가능 *(단, 각 라이브러리 라이선스 확인 필요)*.

#### ③ 입력 (`key`)
- 라이브러리: `-lpspctrl` (`libpspctrl.a`)
- 주요 호출 심볼:
  - `sceCtrlSetSamplingCycle`, `sceCtrlSetSamplingMode`, `sceCtrlReadBufferPositive`
  - 상수(`PSP_CTRL_CROSS = 0x004000` 등)는 Python 모듈에 상수로 정의

#### ④ 오디오 (`snd`)
- 라이브러리: `-lpspaudiolib -lpspaudio` (`libpspaudiolib.a`, `libpspaudio.a`)
- MP3/OGG 확장 시: `-lpspmp3` (`libpspmp3.a`) 또는 `-lvorbisfile -lvorbis -logg`

#### ⑤ 텍스트 (`text`)
- 기초 디버그 텍스트: `-lpspdebug` (`pspDebugScreenInit`, `pspDebugScreenPrintf`)
- 게임 폰트: `-lintrafont -lpspfont` (`libintrafont.a`) 또는 `-lfreetype` (`libfreetype.a`)

#### ⑥ 이미지 에셋 (`img`) — C 배열 대신 `.o` 직접 생성
- PC Python(`Pillow`)으로 PNG/JPG 등을 PSP 포맷(`RGBA8888`, `RGB5650` 등) 바이트열로 변환
- `pspdev/bin/bin2o`를 호출해 **`.c`/`.h` 없이 곧바로 `.o` 파일과 심볼 생성** → `psp-gcc` 링크에 바로 합류

---

### 2.3 기존 `pspdev/psp/sdk/include/*.h`를 "읽기 전용 파서"로 활용하기

추가 `.h` 파일을 만들지는 않지만, `pspdev/` 안에 이미 있는 `.h` 파일들은 **Python 모듈 제작 시 최고의 데이터 소스**입니다.

- 예: `pspdev/psp/sdk/include/pspctrl.h`, `pspgu.h`, `pspdisplay.h`, `pspaudio.h`
- 이 파일들을 Python 스크립트로 **1회 파싱(읽기 전용)**하여 다음 정보를 순수 Python 파일(`pspy/abi/*.py`)로 추출해 둘 수 있습니다:
  1. 모든 상수/enum 값 (`PSP_CTRL_CROSS`, `GU_SPRITES`, `PSP_DISPLAY_PIXEL_FORMAT_8888` 등)
  2. 구조체 크기와 필드 오프셋 (`SceCtrlData` 등)
  3. 함수 이름 및 인자 개수/타입 (`$a0 ~ $a3`, `$f12` 등 MIPS ABI 호출 규약 매핑용)

---

## 3. 순수 Python PsPy 권장 패키지 구조 (C/H 파일 0개)

`About PsPy.md`의 원래 구조에서 `.c`/`.h` 폴더(`compiler/*.c`, `runtime/*.c`)를 제거하고 순수 Python으로 재구성한 형태입니다.

```text
PsPy/
├── pspy/
│   ├── __init__.py          # 사용자용 API (init, running, clear, rect, draw, key, snd, flip, quit)
│   ├── abi/                 # 기존 pspdev 헤더에서 추출한 순수 Python 상수/구조체/심볼 정의
│   │   ├── ctrl.py          # pspctrl.h 기반 상수 & SceCtrlData 오프셋
│   │   ├── display.py       # pspdisplay.h 기반 상수
│   │   ├── gu.py            # pspgu.h 기반 상수 & 정점 포맷
│   │   ├── audio.py         # pspaudio.h / pspaudiolib.h 기반 상수
│   │   └── kernel.py        # pspmoduleinfo / 스레드 / 콜백 상수
│   ├── compiler/            # 순수 Python AST 기반 컴파일러 (C 코드 생성 없음)
│   │   ├── frontend.py      # Python ast 모듈로 사용자 코드 파싱
│   │   ├── ir.py            # 중간 표현
│   │   └── mips_asm.py      # MIPS Allegrex 어셈블리(.s) 또는 ELF(.o) 생성기 + module_info 방출
│   ├── image/               # Pillow 기반 이미지 → PSP 텍스처 바이트 변환
│   │   └── converter.py
│   └── sdk/                 # pspdev/bin/ CLI 래퍼 (순수 Python subprocess)
│       ├── toolchain.py     # psp-as, bin2o, psp-gcc(링커), psp-fixup-imports, mksfoex, pack-pbp
│       └── pulse.py         # 변경 감지 및 .o 캐싱(증분 빌드)
├── tools/
│   └── extract_abi.py       # (개발용) pspdev/psp/sdk/include/*.h → pspy/abi/*.py 추출 스크립트
└── examples/
    └── hello.py
```

---

## 4. 반드시 알고 가야 할 현실적 제약과 단계별 전략

C/H 파일을 생성하지 않고 순수 Python이 직접 MIPS 어셈블리(`.s`)나 오브젝트(`.o`)를 생성하는 방식은 깔끔하지만, 다음 제약을 염두에 두고 단계적으로 구현해야 합니다.

1. **MIPS Allegrex ABI 준수 필요**
   - 함수 인자는 `$a0 ~ $a3`(정수/포인터)와 `$f12 ~` (float)로 전달되고, 반환값은 `$v0`입니다.
   - 분기/점프 명령어(`j`, `jal`, `beq` 등) 뒤에는 **Branch Delay Slot(`nop` 등)**이 실행됩니다.
   - 함수 호출 전 스택 8바이트/16바이트 정렬과 `$ra`, `$s0~$s7` 저장, `$gp` 유지가 필요합니다.
2. **추천 구현 순서 (작은 검증부터)**
   - **1단계 (`sdk/toolchain.py` + 최소 `mips_asm.py`)**:
     - Python에서 `module_info`(.rodata.sceModuleInfo), `sce_newlib_attribute`, `main`만 담은 가장 짧은 MIPS 어셈블리를 문자열로 만들어 `psp-as` → `psp-gcc`(링커) → `psp-fixup-imports` → `mksfoex` → `pack-pbp`까지 통과해 `pspDebugScreenPrintf("Hello from Python!")`을 출력하는 `EBOOT.PBP` 생성 확인.
   - **2단계 (`abi/` 추출 + `bin2o` 에셋 연동)**:
     - `pspctrl.h`, `pspdisplay.h`, `pspgu.h` 상수/심볼 추출 및 이미지 → `bin2o` → `.o` 링크 확인.
   - **3단계 (Python `ast` → MIPS 코드젠 확장)**:
     - 변수, `while`, `if`, 함수 호출(`p.clear()`, `p.rect()`, `p.key()`, `p.flip()`) 지원.

---

## 5. 한눈에 비교: C 생성 방식 vs 순수 Python(`.s`/`.o` 생성) 방식

| 비교 항목 | C 코드 생성 방식 (`About PsPy.md` 원안) | 순수 Python 방식 (C/H 파일 생성 안 함) |
|---|---|---|
| 생성되는 중간 파일 | `.c`, `.h` → `.o` → `.elf` → `EBOOT.PBP` | `.s` *(또는 메모리 내 `.o`)* → `.elf` → `EBOOT.PBP` |
| 컴파일러 구현 언어 | C (`compiler.c`) 또는 Python | **100% Python** |
| 런타임 구현 | C (`runtime/*.c`) | **Python이 MIPS 어셈블리로 방출 + `pspdev/*.a` 직접 링크** |
| `pspdev/`에서 쓰는 도구 | `psp-gcc`(컴파일+링크), `psp-fixup-imports`, `mksfoex`, `pack-pbp` | `psp-as`, `bin2o`, `psp-gcc`(링크만), `psp-fixup-imports`, `mksfoex`, `pack-pbp` |
| 구현 난이도 | 낮음~중간 (GCC가 레지스터/ABI/최적화 처리) | 높음 (Python이 MIPS 레지스터/ABI/지연 슬롯 직접 처리) |
| 프로젝트 철학 적합성 | C 런타임 유지보수 필요 | **추가 C/H 파일 0개, 순수 Python 단일 언어 제작** |
