# -*- coding: utf-8 -*-
"""
폴더 구조 생성기 (Windows / tkinter) - Dark Edition

- 들여쓰기 텍스트로 원하는 폴더 구조를 입력하면 지정한 대상 폴더 아래에
  해당 구조 그대로 하위 디렉토리를 생성합니다.
- 기존 폴더의 구조를 불러와서 텍스트 형태로 변환하는 기능을 제공합니다.
- 자주 쓰는 구조는 템플릿으로 저장해두고 다음에 불러와서 재사용할 수 있습니다.
- 다크 테마가 기본 적용됩니다.
- "도움말" 버튼을 누르면 같은 폴더의 help.md 파일을 앱 내 마크다운 전용 뷰어로 엽니다.
- 마지막으로 사용한 대상 폴더를 기억해 다음 실행 시 자동으로 채워줍니다.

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

## 3. 폴더 구조 불러오기

- `폴더 구조 불러오기` 버튼을 누르면 기존에 존재하는 폴더를 선택할 수 있습니다.
- 해당 폴더 하위의 디렉토리 구조를 스캔하여 들여쓰기 텍스트 형태로 자동 변환해 줍니다.

## 4. 템플릿

- `템플릿으로 저장`: 현재 입력 내용을 이름을 붙여 저장합니다
- 왼쪽 목록에서 더블클릭하면 즉시 불러옵니다
- `삭제` 버튼으로 필요 없는 템플릿을 제거할 수 있습니다

## 5. txt 파일 불러오기 / 내보내기

- `txt 불러오기`: 템플릿 목록과 무관하게 원하는 위치의 txt 파일을 불러와 구조로 사용합니다
- `txt로 내보내기`: 현재 입력 내용을 원하는 위치에 txt 파일로 저장합니다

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



def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    import os
    import sys
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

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
    """들여쓰기 텍스트를 [(depth, name), ...] 형태로 파싱."""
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
    """(depth, name) 리스트를 실제 절대 경로 리스트로 변환."""
    paths = []
    stack = []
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

    def _setup_tags(self):
        base_family = "Segoe UI"
        mono_family = "Consolas"
        self.text.tag_configure("h1", font=(base_family, 20, "bold"), foreground="#ffffff", spacing1=14, spacing3=8)
        self.text.tag_configure("h2", font=(base_family, 16, "bold"), foreground="#ffffff", spacing1=12, spacing3=6)
        self.text.tag_configure("h3", font=(base_family, 13, "bold"), foreground="#dcdcdc", spacing1=10, spacing3=4)
        self.text.tag_configure("body", font=(base_family, 11), foreground=C_FG, spacing3=4)
        self.text.tag_configure("bold", font=(base_family, 11, "bold"))
        self.text.tag_configure("italic", font=(base_family, 11, "italic"))
        self.text.tag_configure("inline_code", font=(mono_family, 10), background=C_CODE_BG, foreground="#ce9178")
        self.text.tag_configure("code_block", font=(mono_family, 10), background=C_CODE_BG, foreground="#9cdcfe", lmargin1=20, lmargin2=20, spacing1=4, spacing3=4)
        self.text.tag_configure("bullet", font=(base_family, 11), foreground=C_FG, lmargin1=24, lmargin2=40, spacing3=2)
        self.text.tag_configure("hr", font=(base_family, 4), foreground=C_BORDER)
        self.text.tag_configure("dim", foreground=C_FG_DIM, font=(base_family, 10, "italic"))

    def _insert_inline(self, line, base_tag):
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
        except Exception:
            self.text.insert("end", "help.md 파일을 찾을 수 없습니다.", "dim")
            self.text.configure(state="disabled")
            return

        for line in content.split("\n"):
            if not line.strip():
                self.text.insert("end", "\n")
                continue
            if line.startswith("# "):
                self._insert_inline(line[2:], "h1")
            elif line.startswith("## "):
                self._insert_inline(line[3:], "h2")
            elif line.startswith("### "):
                self._insert_inline(line[4:], "h3")
            else:
                self._insert_inline(line, "body")
            self.text.insert("end", "\n")
        self.text.configure(state="disabled")


# ============================================================
# 메인 앱
# ============================================================


class FolderStructureApp:
    def __init__(self, root):
        self.root = root
        root.title("폴더 구조 생성기 v0.3 - by sungkb04@khnp.co.kr ")
        root.geometry("980x680")
        root.configure(bg=C_BG)
        apply_dark_titlebar(root)

        self.settings = load_settings()

        self._build_widgets()
        self._refresh_template_list()

        last_target = self.settings.get("last_target_dir", "")
        if last_target and os.path.isdir(last_target):
            self.target_var.set(last_target)

        root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_close(self):
        self.settings["last_target_dir"] = self.target_var.get().strip()
        save_settings(self.settings)
        self.root.destroy()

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
            buttonbackground=C_BG_HOVER, highlightthickness=1, highlightbackground=C_BORDER,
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

        btn_right = tk.Frame(right, bg=C_BG)
        btn_right.pack(fill="x", pady=6)

        preview_btn = tk.Button(btn_right, text="미리보기", command=self.preview)
        style_button(preview_btn)
        preview_btn.pack(side="left")

        save_tpl_btn = tk.Button(btn_right, text="템플릿으로 저장", command=self.save_template)
        style_button(save_tpl_btn)
        save_tpl_btn.pack(side="left", padx=6)

        import_dir_btn = tk.Button(btn_right, text="📁 폴더 구조 불러오기", command=self.import_from_directory)
        style_button(import_dir_btn, bg="#333366", hover_bg="#444488")
        import_dir_btn.pack(side="left", padx=(0, 6))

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

    def open_help(self):
        ensure_help_md()
        MarkdownViewer(self.root, HELP_MD_PATH)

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
        path = filedialog.asksaveasfilename(title="로그 저장", defaultextension=".txt")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

    def browse_target(self):
        folder = filedialog.askdirectory()
        if folder:
            self.target_var.set(folder)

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
        box = scrolledtext.ScrolledText(win, bg=C_BG_ENTRY, fg=C_FG, relief="flat", font=("Consolas", 10))
        box.pack(fill="both", expand=True, padx=8, pady=8)
        box.insert("1.0", "\n".join(lines))
        box.configure(state="disabled")

    def create_folders(self):
        base_dir = self.target_var.get().strip()
        if not base_dir or not os.path.isdir(base_dir):
            messagebox.showerror("오류", "유효한 대상 폴더를 선택하세요.")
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
                else:
                    os.makedirs(p)
                    created += 1
            except Exception as e:
                failed += 1
                self.log(f"[실패] {p} - {e}")
        self.log(f"--- 완료: 생성 {created} / 기존 {skipped} / 실패 {failed} ---")
        messagebox.showinfo("완료", f"생성 {created}개, 기존 {skipped}개, 실패 {failed}개")

    # ---------- 기존 폴더 구조 스캔 불러오기 기능 ----------
    def import_from_directory(self):
        """Root 폴더를 지정하면 서브 디렉토리 구조를 재귀적으로 스캔하여 입력창에 들여쓰기 구조로 표시"""
        root_dir = filedialog.askdirectory(title="구조를 불러올 Root 폴더 선택")
        if not root_dir:
            return

        indent_size = self.indent_var.get()
        indent_str = " " * indent_size
        lines = []

        try:
            root_dir_normalized = os.path.normpath(root_dir)
            base_depth = root_dir_normalized.rstrip(os.sep).count(os.sep)

            for dirpath, dirnames, filenames in os.walk(root_dir_normalized):
                # 숨김 폴더나 시스템 폴더 제외 (선택 사항)
                dirnames[:] = [d for d in dirnames if not d.startswith('.')]
                
                current_normalized = os.path.normpath(dirpath)
                current_depth = current_normalized.rstrip(os.sep).count(os.sep)
                rel_depth = current_depth - base_depth

                if current_normalized == root_dir_normalized:
                    # Root 폴더 자체의 이름 추가
                    lines.append(os.path.basename(root_dir_normalized))
                else:
                    # 하위 폴더 이름 추가 (들여쓰기 적용)
                    folder_name = os.path.basename(current_normalized)
                    indent = indent_str * rel_depth
                    lines.append(f"{indent}{folder_name}")

            result_text = "\n".join(lines) + "\n"
            self.text_input.delete("1.0", "end")
            self.text_input.insert("1.0", result_text)
            self.log(f"폴더 구조 불러옴: {root_dir}")
            messagebox.showinfo("완료", "기존 폴더 구조를 성공적으로 불러왔습니다.")

        except Exception as e:
            messagebox.showerror("오류", f"폴더 구조를 읽는 중 오류가 발생했습니다.\n{e}")

    def save_template(self):
        name = simpledialog.askstring("템플릿 저장", "템플릿 이름을 입력하세요:")
        if not name:
            return
        name = sanitize_name(name)
        path = os.path.join(TEMPLATE_DIR, name + ".txt")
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
        try:
            os.remove(os.path.join(TEMPLATE_DIR, name + ".txt"))
            self._refresh_template_list()
        except Exception as e:
            messagebox.showerror("오류", str(e))

    def import_from_file(self):
        path = filedialog.askopenfilename(filetypes=[("텍스트 파일", "*.txt"), ("모든 파일", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(path, "r", encoding="cp949") as f:
                content = f.read()
        self.text_input.delete("1.0", "end")
        self.text_input.insert("1.0", content)

    def export_to_file(self):
        content = self.text_input.get("1.0", "end")
        if not content.strip():
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            messagebox.showinfo("완료", "저장되었습니다.")

    def _refresh_template_list(self):
        self.template_list.delete(0, "end")
        if os.path.isdir(TEMPLATE_DIR):
            for fname in sorted(os.listdir(TEMPLATE_DIR)):
                if fname.endswith(".txt"):
                    self.template_list.insert("end", fname[:-4])


def main():
    ensure_help_md()
    root = tk.Tk()
    root.iconbitmap(resource_path('folder_structure_creator.ico'))
    FolderStructureApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()