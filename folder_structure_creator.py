# -*- coding: utf-8 -*-
"""
폴더 구조 생성기 (Windows / tkinter) - Dark Edition

- 들여쓰기 텍스트로 원하는 폴더 구조를 입력하면 지정한 대상 폴더 아래에
  해당 구조 그대로 하위 디렉토리를 생성합니다.
- 자주 쓰는 구조는 템플릿으로 저장해두고 다음에 불러와서 재사용할 수 있습니다.
- 다크 테마가 기본 적용됩니다.
- "도움말" 버튼을 누르면 같은 폴더의 help.md 파일을 앱 내 마크다운 전용 뷰어로 엽니다.
- 마지막으로 사용한 대상 폴더를 기억해 다음 실행 시 자동으로 채워줍니다.

입력 예시)
프로젝트A
    01_기획
    02_촬영
        원본
        보정본
    03_납품
프로젝트B
    자료

실행 방법)
python folder_structure_creator.py
(파이썬만 설치되어 있으면 실행됩니다. 별도 패키지 설치 불필요 - tkinter 표준 라이브러리 사용)
"""

import os
import re
import json
import sys
import ctypes
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, simpledialog

# ============================================================
# 경로 / 상수
# ============================================================

APP_DIR = os.path.join(os.path.expanduser("~"), "FolderStructureCreator")
TEMPLATE_DIR = os.path.join(APP_DIR, "templates")
SETTINGS_PATH = os.path.join(APP_DIR, "settings.json")
os.makedirs(TEMPLATE_DIR, exist_ok=True)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HELP_MD_PATH = os.path.join(SCRIPT_DIR, "help.md")

INVALID_CHARS = '<>:"/\\|?*'

DEFAULT_HELP_MD = """# 폴더 구조 생성기 도움말

## 1. 기본 사용법

1. **대상 폴더**를 선택합니다. (이 폴더 아래에 구조가 생성됩니다)
2. 오른쪽 입력창에 만들고 싶은 폴더 구조를 **들여쓰기**로 작성합니다.
3. `미리보기` 버튼으로 구조를 확인합니다.
4. `폴더 생성` 버튼을 누르면 실제로 폴더가 만들어집니다.

## 2. 입력 규칙

- 들여쓰기 한 단계 = 하위 폴더
- 들여쓰기 칸수는 상단에서 조절 가능 (기본 4칸)
- 탭(Tab)을 입력하면 자동으로 스페이스 4칸으로 변환됩니다
- 빈 줄은 무시됩니다
- 아래 문자는 폴더명에 사용할 수 없어 자동으로 `_`(밑줄)로 바뀝니다
  - `< > : " / \\ | ? *`

### 예시

```
프로젝트A
    01_기획
    02_촬영
        원본
        보정본
    03_납품
프로젝트B
    자료
```

## 3. 템플릿

- `템플릿으로 저장`: 현재 입력 내용을 이름을 붙여 저장합니다
- 왼쪽 목록에서 더블클릭하면 즉시 불러옵니다
- `삭제` 버튼으로 필요 없는 템플릿을 제거할 수 있습니다
- 템플릿은 다음 경로에 텍스트 파일로 저장됩니다
  - `~/FolderStructureCreator/templates/`

## 4. txt 파일 불러오기 / 내보내기

- `txt 불러오기`: 템플릿 목록과 무관하게 원하는 위치의 txt 파일을 불러와 구조로 사용합니다
- `txt로 내보내기`: 현재 입력 내용을 원하는 위치에 txt 파일로 저장합니다
- 인코딩은 UTF-8을 우선 시도하고, 실패하면 CP949(한글 Windows 기본 인코딩)로 재시도합니다

## 5. 폴더 생성 동작

- 이미 존재하는 폴더는 건너뜁니다 (덮어쓰지 않음)
- 생성에 실패한 항목은 로그와 결과 메시지에 표시됩니다
- 완료 후 하단 로그창에서 생성/기존/실패 내역을 확인할 수 있습니다

## 6. 기타

- 마지막으로 사용한 대상 폴더는 자동으로 저장되어 다음 실행 시 채워집니다
- 이 도움말은 실행 파일과 같은 폴더의 `help.md` 파일을 직접 수정해서
  자유롭게 바꿀 수 있습니다

---

문의: sungkb04@khnp.co.kr
"""

# ============================================================
# 다크 테마 색상
# ============================================================

C_BG = "#1e1e1e"
C_BG_ENTRY = "#2d2d2d"
C_BG_HOVER = "#3c3c3c"
C_FG = "#e0e0e0"
C_FG_DIM = "#9a9a9a"
C_BORDER = "#3c3c3c"
C_SELECT_BG = "#094771"
C_SELECT_FG = "#ffffff"
C_ACCENT = "#2e7d32"
C_ACCENT_HOVER = "#388e3c"
C_DANGER = "#8b2e2e"
C_LOG_BG = "#181818"
C_CODE_BG = "#2a2a2a"


def apply_dark_titlebar(win):
    """Windows 10/11에서 창 타이틀바도 다크로 (실패해도 무시)"""
    if sys.platform != "win32":
        return
    try:
        win.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id())
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        value = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(value), ctypes.sizeof(value)
        )
    except Exception:
        pass


def style_button(btn, bg=C_BG_HOVER, fg=C_FG, hover_bg=None):
    """tk.Button에 다크 테마 + 마우스 오버 효과 적용"""
    hover_bg = hover_bg or bg
    btn.configure(
        bg=bg, fg=fg, activebackground=hover_bg, activeforeground=fg,
        relief="flat", bd=0, highlightthickness=0, padx=10, pady=4,
        cursor="hand2",
    )
    btn.bind("<Enter>", lambda e: btn.configure(bg=hover_bg))
    btn.bind("<Leave>", lambda e: btn.configure(bg=bg))


# ============================================================
# 유틸
# ============================================================


def sanitize_name(name: str) -> str:
    """Windows 폴더명에 쓸 수 없는 문자를 밑줄로 치환"""
    for ch in INVALID_CHARS:
        name = name.replace(ch, "_")
    return name.strip()


def parse_indent_text(text: str, indent_size: int):
    """
    들여쓰기 텍스트를 [(depth, name), ...] 형태로 파싱.
    - 탭 문자는 스페이스 4칸으로 치환 후 처리
    - 빈 줄은 무시
    """
    lines = text.replace("\t", " " * 4).split("\n")
    result = []
    for raw_line in lines:
        if not raw_line.strip():
            continue
        stripped = raw_line.rstrip()
        leading = len(stripped) - len(stripped.lstrip(" "))
        depth = leading // max(indent_size, 1)
        name = sanitize_name(stripped.strip())
        if name:
            result.append((depth, name))
    return result


def build_paths(parsed, base_dir):
    """
    (depth, name) 리스트를 실제 절대 경로 리스트로 변환.
    depth가 이전 줄보다 2단계 이상 갑자기 깊어지면 한 단계씩만 깊어지도록 보정.
    """
    paths = []
    stack = []  # stack[i] = depth i 폴더의 전체 경로
    for depth, name in parsed:
        if depth > len(stack):
            depth = len(stack)
        stack = stack[:depth]
        parent = stack[-1] if stack else base_dir
        new_path = os.path.join(parent, name)
        stack.append(new_path)
        paths.append(new_path)
    return paths


def load_settings():
    if os.path.exists(SETTINGS_PATH):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_settings(data: dict):
    try:
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def ensure_help_md():
    """help.md가 없으면 기본 내용으로 생성"""
    if not os.path.exists(HELP_MD_PATH):
        try:
            with open(HELP_MD_PATH, "w", encoding="utf-8") as f:
                f.write(DEFAULT_HELP_MD)
        except Exception:
            pass


# ============================================================
# 마크다운 전용 뷰어
# ============================================================


class MarkdownViewer(tk.Toplevel):
    """아주 가벼운 마크다운 렌더러 (h1~h3, bold, italic, inline code,
    코드블록, 불릿/번호 리스트, 구분선을 지원)"""

    def __init__(self, master, md_path):
        super().__init__(master)
        self.title(f"도움말 - {os.path.basename(md_path)}")
        self.geometry("760x680")
        self.configure(bg=C_BG)
        apply_dark_titlebar(self)

        toolbar = tk.Frame(self, bg=C_BG, pady=6, padx=10)
        toolbar.pack(fill="x")
        tk.Label(toolbar, text="📄 " + os.path.basename(md_path), bg=C_BG, fg=C_FG_DIM,
                 font=("Segoe UI", 9)).pack(side="left")

        reload_btn = tk.Button(toolbar, text="새로고침", command=lambda: self._render(md_path))
        style_button(reload_btn)
        reload_btn.pack(side="right")

        open_folder_btn = tk.Button(
            toolbar, text="파일 위치 열기",
            command=lambda: self._open_in_explorer(md_path),
        )
        style_button(open_folder_btn)
        open_folder_btn.pack(side="right", padx=(0, 6))

        self.text = tk.Text(
            self, wrap="word", bg=C_BG, fg=C_FG, insertbackground=C_FG,
            relief="flat", bd=0, padx=20, pady=16,
            selectbackground=C_SELECT_BG, selectforeground=C_SELECT_FG,
        )
        scrollbar = tk.Scrollbar(self, command=self.text.yview)
        self.text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)

        self._setup_tags()
        self._render(md_path)
        self.text.configure(state="disabled")

    def _open_in_explorer(self, path):
        try:
            if sys.platform == "win32":
                os.startfile(os.path.dirname(path))  # noqa
            else:
                messagebox.showinfo("안내", os.path.dirname(path))
        except Exception as e:
            messagebox.showerror("오류", str(e))

    def _setup_tags(self):
        base_family = "Segoe UI"
        mono_family = "Consolas"

        self.text.tag_configure(
            "h1", font=(base_family, 20, "bold"), foreground="#ffffff",
            spacing1=14, spacing3=8,
        )
        self.text.tag_configure(
            "h2", font=(base_family, 16, "bold"), foreground="#ffffff",
            spacing1=12, spacing3=6,
        )
        self.text.tag_configure(
            "h3", font=(base_family, 13, "bold"), foreground="#dcdcdc",
            spacing1=10, spacing3=4,
        )
        self.text.tag_configure("body", font=(base_family, 11), foreground=C_FG, spacing3=4)
        self.text.tag_configure("bold", font=(base_family, 11, "bold"))
        self.text.tag_configure("italic", font=(base_family, 11, "italic"))
        self.text.tag_configure(
            "inline_code", font=(mono_family, 10), background=C_CODE_BG,
            foreground="#ce9178",
        )
        self.text.tag_configure(
            "code_block", font=(mono_family, 10), background=C_CODE_BG,
            foreground="#9cdcfe", lmargin1=20, lmargin2=20, spacing1=4, spacing3=4,
        )
        self.text.tag_configure(
            "bullet", font=(base_family, 11), foreground=C_FG, lmargin1=24,
            lmargin2=40, spacing3=2,
        )
        self.text.tag_configure("hr", font=(base_family, 4), foreground=C_BORDER)
        self.text.tag_configure("dim", foreground=C_FG_DIM, font=(base_family, 10, "italic"))

    def _insert_inline(self, line, base_tag):
        """**bold**, *italic*, `code` 를 처리하며 텍스트 삽입"""
        pattern = re.compile(r"(\*\*.+?\*\*|\*.+?\*|`.+?`)")
        pos = 0
        for m in pattern.finditer(line):
            if m.start() > pos:
                self.text.insert("end", line[pos:m.start()], base_tag)
            token = m.group(0)
            if token.startswith("**"):
                self.text.insert("end", token[2:-2], (base_tag, "bold"))
            elif token.startswith("`"):
                self.text.insert("end", token[1:-1], (base_tag, "inline_code"))
            else:
                self.text.insert("end", token[1:-1], (base_tag, "italic"))
            pos = m.end()
        self.text.insert("end", line[pos:], base_tag)

    def _render(self, md_path):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")

        try:
            with open(md_path, "r", encoding="utf-8") as f:
                content = f.read()
        except FileNotFoundError:
            self.text.insert("end", "help.md 파일을 찾을 수 없습니다.", "dim")
            self.text.configure(state="disabled")
            return
        except UnicodeDecodeError:
            with open(md_path, "r", encoding="cp949") as f:
                content = f.read()

        lines = content.split("\n")
        in_code_block = False

        for raw_line in lines:
            line = raw_line.rstrip("\n")

            if line.strip().startswith("```"):
                in_code_block = not in_code_block
                continue

            if in_code_block:
                self.text.insert("end", line + "\n", "code_block")
                continue

            if not line.strip():
                self.text.insert("end", "\n")
                continue

            if line.strip() in ("---", "***", "___"):
                self.text.insert("end", "―" * 40 + "\n", "hr")
                continue

            if line.startswith("### "):
                self._insert_inline(line[4:], "h3")
                self.text.insert("end", "\n")
                continue
            if line.startswith("## "):
                self._insert_inline(line[3:], "h2")
                self.text.insert("end", "\n")
                continue
            if line.startswith("# "):
                self._insert_inline(line[2:], "h1")
                self.text.insert("end", "\n")
                continue

            stripped = line.strip()
            if stripped.startswith("- ") or stripped.startswith("* "):
                self.text.insert("end", "•  ", "bullet")
                self._insert_inline(stripped[2:], "bullet")
                self.text.insert("end", "\n")
                continue

            num_match = re.match(r"^(\d+)\.\s+(.*)$", stripped)
            if num_match:
                self.text.insert("end", f"{num_match.group(1)}.  ", "bullet")
                self._insert_inline(num_match.group(2), "bullet")
                self.text.insert("end", "\n")
                continue

            self._insert_inline(line, "body")
            self.text.insert("end", "\n")

        self.text.configure(state="disabled")


# ============================================================
# 메인 앱
# ============================================================


class FolderStructureApp:
    def __init__(self, root):
        self.root = root
        root.title("폴더 구조 생성기 v0.2 - by sungkb04@khnp.co.kr ")
        root.geometry("940x680")
        root.configure(bg=C_BG)
        apply_dark_titlebar(root)

        self.settings = load_settings()

        self._build_widgets()
        self._refresh_template_list()

        last_target = self.settings.get("last_target_dir", "")
        if last_target and os.path.isdir(last_target):
            self.target_var.set(last_target)

        root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ---------- 종료 ----------
    def _on_close(self):
        self.settings["last_target_dir"] = self.target_var.get().strip()
        save_settings(self.settings)
        self.root.destroy()

    # ---------- UI 구성 ----------
    def _build_widgets(self):
        top = tk.Frame(self.root, bg=C_BG, padx=10, pady=8)
        top.pack(fill="x")

        tk.Label(top, text="대상 폴더:", bg=C_BG, fg=C_FG).pack(side="left")
        self.target_var = tk.StringVar()
        target_entry = tk.Entry(
            top, textvariable=self.target_var, bg=C_BG_ENTRY, fg=C_FG,
            insertbackground=C_FG, relief="flat", highlightthickness=1,
            highlightbackground=C_BORDER, highlightcolor=C_SELECT_BG,
        )
        target_entry.pack(side="left", fill="x", expand=True, padx=6, ipady=3)

        browse_btn = tk.Button(top, text="찾아보기", command=self.browse_target)
        style_button(browse_btn)
        browse_btn.pack(side="left")

        tk.Label(top, text="   들여쓰기 칸수:", bg=C_BG, fg=C_FG).pack(side="left", padx=(12, 0))
        self.indent_var = tk.IntVar(value=4)
        indent_spin = tk.Spinbox(
            top, from_=1, to=8, width=3, textvariable=self.indent_var,
            bg=C_BG_ENTRY, fg=C_FG, insertbackground=C_FG, relief="flat",
            buttonbackground=C_BG_HOVER, highlightthickness=1,
            highlightbackground=C_BORDER,
        )
        indent_spin.pack(side="left")

        help_btn = tk.Button(top, text="❓ 도움말", command=self.open_help)
        style_button(help_btn, bg=C_BG_HOVER)
        help_btn.pack(side="right")

        main = tk.Frame(self.root, bg=C_BG, padx=10)
        main.pack(fill="both", expand=True)

        # 왼쪽: 템플릿 목록
        left = tk.Frame(main, width=220, bg=C_BG)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(left, text="저장된 템플릿 (더블클릭: 불러오기)", bg=C_BG, fg=C_FG_DIM,
                 font=("Segoe UI", 9)).pack(anchor="w")
        self.template_list = tk.Listbox(
            left, bg=C_BG_ENTRY, fg=C_FG, relief="flat", highlightthickness=1,
            highlightbackground=C_BORDER, selectbackground=C_SELECT_BG,
            selectforeground=C_SELECT_FG, activestyle="none",
        )
        self.template_list.pack(fill="both", expand=True)
        self.template_list.bind("<Double-Button-1>", lambda e: self.load_template())

        btn_left = tk.Frame(left, bg=C_BG)
        btn_left.pack(fill="x", pady=4)
        load_btn = tk.Button(btn_left, text="불러오기", command=self.load_template)
        style_button(load_btn)
        load_btn.pack(side="left", expand=True, fill="x", padx=(0, 3))
        del_btn = tk.Button(btn_left, text="삭제", command=self.delete_template)
        style_button(del_btn, bg=C_DANGER, hover_bg="#a83a3a")
        del_btn.pack(side="left", expand=True, fill="x", padx=(3, 0))

        # 오른쪽: 텍스트 입력
        right = tk.Frame(main, bg=C_BG)
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        tk.Label(right, text="폴더 구조 (들여쓰기로 깊이 표현)", bg=C_BG, fg=C_FG_DIM,
                 font=("Segoe UI", 9)).pack(anchor="w")
        self.text_input = scrolledtext.ScrolledText(
            right, height=18, undo=True, bg=C_BG_ENTRY, fg=C_FG,
            insertbackground=C_FG, relief="flat", highlightthickness=1,
            highlightbackground=C_BORDER, selectbackground=C_SELECT_BG,
            selectforeground=C_SELECT_FG, font=("Consolas", 11),
        )
        self.text_input.pack(fill="both", expand=True)
        self.text_input.insert(
            "1.0",
            "프로젝트A\n"
            "    01_기획\n"
            "    02_촬영\n"
            "        원본\n"
            "        보정본\n"
            "    03_납품\n"
            "프로젝트B\n"
            "    자료\n",
        )

        btn_right = tk.Frame(right, bg=C_BG)
        btn_right.pack(fill="x", pady=6)

        preview_btn = tk.Button(btn_right, text="미리보기", command=self.preview)
        style_button(preview_btn)
        preview_btn.pack(side="left")

        save_tpl_btn = tk.Button(btn_right, text="템플릿으로 저장", command=self.save_template)
        style_button(save_tpl_btn)
        save_tpl_btn.pack(side="left", padx=6)

        import_btn = tk.Button(btn_right, text="txt 불러오기", command=self.import_from_file)
        style_button(import_btn)
        import_btn.pack(side="left", padx=(0, 6))

        export_btn = tk.Button(btn_right, text="txt로 내보내기", command=self.export_to_file)
        style_button(export_btn)
        export_btn.pack(side="left")

        create_btn = tk.Button(btn_right, text="폴더 생성", command=self.create_folders)
        style_button(create_btn, bg=C_ACCENT, hover_bg=C_ACCENT_HOVER)
        create_btn.pack(side="right")

        # 로그
        tk.Label(self.root, text="로그", bg=C_BG, fg=C_FG_DIM, font=("Segoe UI", 9)).pack(
            anchor="w", padx=10
        )
        log_frame = tk.Frame(self.root, bg=C_BG)
        log_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.log_box = scrolledtext.ScrolledText(
            log_frame, height=8, state="disabled", bg=C_LOG_BG, fg=C_FG_DIM,
            relief="flat", highlightthickness=1, highlightbackground=C_BORDER,
            font=("Consolas", 9),
        )
        self.log_box.pack(side="left", fill="both", expand=True)

        log_btns = tk.Frame(log_frame, bg=C_BG)
        log_btns.pack(side="left", fill="y", padx=(6, 0))
        clear_log_btn = tk.Button(log_btns, text="로그\n지우기", command=self.clear_log)
        style_button(clear_log_btn)
        clear_log_btn.pack(fill="x", pady=(0, 4))
        save_log_btn = tk.Button(log_btns, text="로그\n저장", command=self.save_log)
        style_button(save_log_btn)
        save_log_btn.pack(fill="x")

    # ---------- 도움말 ----------
    def open_help(self):
        ensure_help_md()
        MarkdownViewer(self.root, HELP_MD_PATH)

    # ---------- 로그 ----------
    def log(self, msg: str):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def clear_log(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def save_log(self):
        content = self.log_box.get("1.0", "end").strip()
        if not content:
            messagebox.showinfo("안내", "저장할 로그가 없습니다.")
            return
        path = filedialog.asksaveasfilename(
            title="로그 저장", defaultextension=".txt",
            filetypes=[("텍스트 파일", "*.txt"), ("모든 파일", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            messagebox.showinfo("완료", "로그가 저장되었습니다.")
        except Exception as e:
            messagebox.showerror("오류", str(e))

    # ---------- 대상 폴더 ----------
    def browse_target(self):
        folder = filedialog.askdirectory()
        if folder:
            self.target_var.set(folder)

    # ---------- 파싱 ----------
    def _get_parsed(self):
        text = self.text_input.get("1.0", "end")
        indent_size = self.indent_var.get()
        return parse_indent_text(text, indent_size)

    def preview(self):
        parsed = self._get_parsed()
        if not parsed:
            messagebox.showwarning("확인", "입력된 구조가 없습니다.")
            return
        lines = ["    " * depth + "└─ " + name for depth, name in parsed]

        win = tk.Toplevel(self.root)
        win.title("미리보기")
        win.geometry("420x520")
        win.configure(bg=C_BG)
        apply_dark_titlebar(win)
        box = scrolledtext.ScrolledText(
            win, bg=C_BG_ENTRY, fg=C_FG, relief="flat", highlightthickness=1,
            highlightbackground=C_BORDER, font=("Consolas", 10),
        )
        box.pack(fill="both", expand=True, padx=8, pady=8)
        box.insert("1.0", "\n".join(lines))
        box.configure(state="disabled")

    # ---------- 폴더 생성 ----------
    def create_folders(self):
        base_dir = self.target_var.get().strip()
        if not base_dir:
            messagebox.showwarning("확인", "대상 폴더를 먼저 선택하세요.")
            return
        if not os.path.isdir(base_dir):
            messagebox.showerror("오류", "대상 폴더가 존재하지 않습니다.")
            return

        parsed = self._get_parsed()
        if not parsed:
            messagebox.showwarning("확인", "입력된 구조가 없습니다.")
            return

        paths = build_paths(parsed, base_dir)

        created = skipped = failed = 0
        for p in paths:
            try:
                if os.path.isdir(p):
                    skipped += 1
                    self.log(f"[이미 존재] {p}")
                else:
                    os.makedirs(p)
                    created += 1
                    self.log(f"[생성됨] {p}")
            except Exception as e:
                failed += 1
                self.log(f"[실패] {p} - {e}")

        self.log(f"--- 완료: 생성 {created} / 기존 {skipped} / 실패 {failed} ---")
        messagebox.showinfo("완료", f"생성 {created}개, 기존 {skipped}개, 실패 {failed}개")

        self.settings["last_target_dir"] = base_dir
        save_settings(self.settings)

    # ---------- 템플릿 ----------
    def save_template(self):
        name = simpledialog.askstring("템플릿 저장", "템플릿 이름을 입력하세요:")
        if not name:
            return
        name = sanitize_name(name)
        if not name:
            messagebox.showerror("오류", "유효한 이름이 아닙니다.")
            return
        path = os.path.join(TEMPLATE_DIR, name + ".txt")
        if os.path.exists(path):
            if not messagebox.askyesno("확인", "같은 이름의 템플릿이 있습니다. 덮어쓸까요?"):
                return
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.text_input.get("1.0", "end"))
        self._refresh_template_list()
        self.log(f"템플릿 저장됨: {name}")

    def load_template(self):
        sel = self.template_list.curselection()
        if not sel:
            return
        name = self.template_list.get(sel[0])
        path = os.path.join(TEMPLATE_DIR, name + ".txt")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        self.text_input.delete("1.0", "end")
        self.text_input.insert("1.0", content)
        self.log(f"템플릿 불러옴: {name}")

    def delete_template(self):
        sel = self.template_list.curselection()
        if not sel:
            return
        name = self.template_list.get(sel[0])
        if not messagebox.askyesno("확인", f"'{name}' 템플릿을 삭제할까요?"):
            return
        path = os.path.join(TEMPLATE_DIR, name + ".txt")
        try:
            os.remove(path)
            self._refresh_template_list()
            self.log(f"템플릿 삭제됨: {name}")
        except Exception as e:
            messagebox.showerror("오류", str(e))

    # ---------- 임의 위치 txt 파일 불러오기/내보내기 ----------
    def import_from_file(self):
        """저장된 템플릿 목록과 무관하게, 원하는 위치의 txt 파일을 불러와 구조로 사용"""
        path = filedialog.askopenfilename(
            title="구조 텍스트 파일 선택",
            filetypes=[("텍스트 파일", "*.txt"), ("모든 파일", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            # 다른 인코딩(예: cp949)으로 저장된 파일 대응
            with open(path, "r", encoding="cp949") as f:
                content = f.read()
        except Exception as e:
            messagebox.showerror("오류", f"파일을 읽을 수 없습니다.\n{e}")
            return
        self.text_input.delete("1.0", "end")
        self.text_input.insert("1.0", content)
        self.log(f"파일에서 불러옴: {path}")

    def export_to_file(self):
        """현재 입력된 구조를 원하는 위치에 txt 파일로 저장"""
        content = self.text_input.get("1.0", "end")
        if not content.strip():
            messagebox.showwarning("확인", "저장할 구조가 없습니다.")
            return
        path = filedialog.asksaveasfilename(
            title="구조를 txt로 저장",
            defaultextension=".txt",
            filetypes=[("텍스트 파일", "*.txt"), ("모든 파일", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self.log(f"파일로 내보냄: {path}")
            messagebox.showinfo("완료", "txt 파일로 저장되었습니다.")
        except Exception as e:
            messagebox.showerror("오류", f"파일을 저장할 수 없습니다.\n{e}")

    def _refresh_template_list(self):
        self.template_list.delete(0, "end")
        if os.path.isdir(TEMPLATE_DIR):
            for fname in sorted(os.listdir(TEMPLATE_DIR)):
                if fname.endswith(".txt"):
                    self.template_list.insert("end", fname[:-4])


def main():
    ensure_help_md()
    root = tk.Tk()
    FolderStructureApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
