import tkinter as tk


def show_launcher() -> str:
    """弹出启动选择窗口，返回 "exam" 或 "mindmap" """
    result = {"mode": None}

    def choose(mode):
        result["mode"] = mode
        root.destroy()

    root = tk.Tk()
    root.title("法考助手")
    root.resizable(False, False)

    # 窗口居中
    w, h = 500, 280
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    root.geometry(f"{w}x{h}+{x}+{y}")

    # 标题
    title = tk.Label(
        root,
        text="法考助手",
        font=("Microsoft YaHei", 18, "bold"),
        fg="#1a1a1a",
    )
    title.pack(pady=(30, 6))

    subtitle = tk.Label(
        root,
        text="请选择你要使用的功能",
        font=("Microsoft YaHei", 11),
        fg="#888",
    )
    subtitle.pack(pady=(0, 24))

    # 按钮容器
    btn_frame = tk.Frame(root, bg="#f5f5f5")
    btn_frame.pack(fill="both", padx=40, pady=(0, 20))

    btn_frame.columnconfigure(0, weight=1, uniform="btn")
    btn_frame.columnconfigure(1, weight=1, uniform="btn")

    # 刷题按钮
    exam_btn = tk.Frame(btn_frame, cursor="hand2")
    exam_btn.grid(row=0, column=0, padx=(0, 10), sticky="nsew")

    exam_inner = tk.Frame(exam_btn, bg="#e8f4fd", highlightthickness=2, highlightbackground="#4a90d9")
    exam_inner.pack(fill="both", expand=True)

    tk.Label(
        exam_inner,
        text="刷题",
        font=("Microsoft YaHei", 16, "bold"),
        fg="#4a90d9",
        bg="#e8f4fd",
    ).pack(pady=(28, 4))

    tk.Label(
        exam_inner,
        text="分科真题练习",
        font=("Microsoft YaHei", 10),
        fg="#7ab0e0",
        bg="#e8f4fd",
    ).pack(pady=(0, 28))

    for w in (exam_btn, exam_inner):
        w.bind("<Button-1>", lambda e: choose("exam"))
    for child in exam_inner.winfo_children():
        child.bind("<Button-1>", lambda e: choose("exam"))

    # 思维导图按钮
    mindmap_btn = tk.Frame(btn_frame, cursor="hand2")
    mindmap_btn.grid(row=0, column=1, padx=(10, 0), sticky="nsew")

    mindmap_inner = tk.Frame(mindmap_btn, bg="#e8f8ed", highlightthickness=2, highlightbackground="#52c41a")
    mindmap_inner.pack(fill="both", expand=True)

    tk.Label(
        mindmap_inner,
        text="思维导图",
        font=("Microsoft YaHei", 16, "bold"),
        fg="#52c41a",
        bg="#e8f8ed",
    ).pack(pady=(28, 4))

    tk.Label(
        mindmap_inner,
        text="AI 知识图谱生成",
        font=("Microsoft YaHei", 10),
        fg="#7ecf8a",
        bg="#e8f8ed",
    ).pack(pady=(0, 28))

    for w in (mindmap_btn, mindmap_inner):
        w.bind("<Button-1>", lambda e: choose("mindmap"))
    for child in mindmap_inner.winfo_children():
        child.bind("<Button-1>", lambda e: choose("mindmap"))

    root.mainloop()
    return result["mode"]
