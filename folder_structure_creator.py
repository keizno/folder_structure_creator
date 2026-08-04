# -*- coding: utf-8 -*-
"""
폴더 구조 생성기 (Windows / tkinter)

- 들여쓰기 텍스트로 원하는 폴더 구조를 입력하면 지정한 대상 폴더 아래에
  해당 구조 그대로 하위 디렉토리를 생성합니다.
- 자주 쓰는 구조는 템플릿으로 저장해두고 다음에 불러와서 재사용할 수 있습니다.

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
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, simpledialog

# 템플릿은 사용자 홈 폴더 하위에 저장 (exe로 만들어도 경로 꼬이지 않도록)
APP_DIR = os.path.join(os.path.expanduser("~"), "FolderStructureCreator")
TEMPLATE_DIR = os.path.join(APP_DIR, "templates")
os.makedirs(TEMPLATE_DIR, exist_ok=True)

INVALID_CHARS = '<>:"/\\|?*'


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


class FolderStructureApp:
    def __init__(self, root):
        self.root = root
        root.title("폴더 구조 생성기 v0.1 - by sungkb04@khnp.co.kr ")
        root.geometry("920x640")
        self._build_widgets()
        self._refresh_template_list()

    # ---------- UI 구성 ----------
    def _build_widgets(self):
        top = tk.Frame(self.root, padx=10, pady=8)
        top.pack(fill="x")

        tk.Label(top, text="대상 폴더:").pack(side="left")
        self.target_var = tk.StringVar()
        tk.Entry(top, textvariable=self.target_var).pack(side="left", fill="x", expand=True, padx=6)
        tk.Button(top, text="찾아보기", command=self.browse_target).pack(side="left")

        tk.Label(top, text="   들여쓰기 칸수:").pack(side="left", padx=(12, 0))
        self.indent_var = tk.IntVar(value=4)
        tk.Spinbox(top, from_=1, to=8, width=3, textvariable=self.indent_var).pack(side="left")

        main = tk.Frame(self.root, padx=10)
        main.pack(fill="both", expand=True)

        # 왼쪽: 템플릿 목록
        left = tk.Frame(main, width=220)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(left, text="저장된 템플릿 (더블클릭: 불러오기)").pack(anchor="w")
        self.template_list = tk.Listbox(left)
        self.template_list.pack(fill="both", expand=True)
        self.template_list.bind("<Double-Button-1>", lambda e: self.load_template())

        btn_left = tk.Frame(left)
        btn_left.pack(fill="x", pady=4)
        tk.Button(btn_left, text="불러오기", command=self.load_template).pack(side="left", expand=True, fill="x")
        tk.Button(btn_left, text="삭제", command=self.delete_template).pack(side="left", expand=True, fill="x")

        # 오른쪽: 텍스트 입력
        right = tk.Frame(main)
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        tk.Label(right, text="폴더 구조 (들여쓰기로 깊이 표현)").pack(anchor="w")
        self.text_input = scrolledtext.ScrolledText(right, height=18, undo=True)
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

        btn_right = tk.Frame(right)
        btn_right.pack(fill="x", pady=6)
        tk.Button(btn_right, text="미리보기", command=self.preview).pack(side="left")
        tk.Button(btn_right, text="템플릿으로 저장", command=self.save_template).pack(side="left", padx=6)
        tk.Button(btn_right, text="txt 불러오기", command=self.import_from_file).pack(side="left", padx=6)
        tk.Button(btn_right, text="txt로 내보내기", command=self.export_to_file).pack(side="left")
        tk.Button(
            btn_right, text="폴더 생성", bg="#2e7d32", fg="white", command=self.create_folders
        ).pack(side="right")

        # 로그
        tk.Label(self.root, text="로그").pack(anchor="w", padx=10)
        self.log_box = scrolledtext.ScrolledText(self.root, height=8, state="disabled")
        self.log_box.pack(fill="x", padx=10, pady=(0, 10))

    # ---------- 로그 ----------
    def log(self, msg: str):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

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
        box = scrolledtext.ScrolledText(win)
        box.pack(fill="both", expand=True)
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
    root = tk.Tk()
    FolderStructureApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
