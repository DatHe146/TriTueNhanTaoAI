import tkinter as tk # thư viện khai báo giao diện đồ hoạ 
from tkinter import ttk, messagebox
import json
import os
from engine import InferenceEngine

# =======================================================
# LỚP ADMIN: QUẢN LÝ TRI THỨC ĐỘNG [cite: 371]
# =======================================================
class RuleManagerWindow(tk.Toplevel):
    def __init__(self, parent, callback_refresh):
        super().__init__(parent)
        self.title("⚙️ Trung tâm Quản lý Luật (Admin)")
        self.geometry("800x700")
        self.configure(bg="#f5f6fa", padx=15, pady=15)
        self.callback_refresh = callback_refresh
        self.kb_file = "kb_data.json"
        
        with open(self.kb_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

        self.setup_ui()

    def setup_ui(self):
        # --- DANH SÁCH LUẬT HIỆN CÓ ---
        list_frame = tk.LabelFrame(self, text=" 📜 Danh sách các Luật trong hệ thống ", font=("Arial", 11, "bold"), bg="white", padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        self.tree = ttk.Treeview(list_frame, columns=("ID", "Logic", "Description"), show='headings')
        self.tree.heading("ID", text="ID")
        self.tree.heading("Logic", text="Quy tắc Logic")
        self.tree.heading("Description", text="Mô tả nội dung")
        self.tree.column("ID", width=50)
        self.tree.column("Logic", width=150)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        btn_del = tk.Button(self, text="Xóa Luật đã chọn", command=self.delete_rule, bg="#e84118", fg="white", font=("Arial", 10, "bold"))
        btn_del.pack(anchor="e", pady=(0, 15))

        # --- BIỂU MẪU THÊM MỚI ---
        add_frame = tk.LabelFrame(self, text=" ➕ Thêm Luật hoặc Biến mới ", font=("Arial", 11, "bold"), bg="white", padx=10, pady=10)
        add_frame.pack(fill=tk.X)

        # Thêm biến
        tk.Label(add_frame, text="Ký hiệu biến (VD: Y):", bg="white").grid(row=0, column=0, sticky="w")
        self.ent_v_key = tk.Entry(add_frame, width=10); self.ent_v_key.grid(row=0, column=1, padx=5, pady=5)
        tk.Label(add_frame, text="Mô tả:", bg="white").grid(row=0, column=2, sticky="w")
        self.ent_v_desc = tk.Entry(add_frame, width=30); self.ent_v_desc.grid(row=0, column=3, padx=5, pady=5)
        tk.Button(add_frame, text="Lưu Biến", command=self.add_var, bg="#4cd137").grid(row=0, column=4, padx=5)

        # Thêm luật
        tk.Label(add_frame, text="Tiền đề (VD: M, U):", bg="white").grid(row=1, column=0, sticky="w")
        self.ent_r_pre = tk.Entry(add_frame, width=20); self.ent_r_pre.grid(row=1, column=1, columnspan=2, sticky="we", padx=5, pady=5)
        tk.Label(add_frame, text="Kết luận (VD: V):", bg="white").grid(row=2, column=0, sticky="w")
        self.ent_r_con = tk.Entry(add_frame, width=10); self.ent_r_con.grid(row=2, column=1, padx=5, pady=5)
        tk.Label(add_frame, text="Mô tả luật:", bg="white").grid(row=3, column=0, sticky="w")
        self.ent_r_desc = tk.Entry(add_frame, width=50); self.ent_r_desc.grid(row=3, column=1, columnspan=3, sticky="we", padx=5, pady=5)
        tk.Button(add_frame, text="Lưu Luật Mới", command=self.add_rule, bg="#0097e6", fg="white", font=("Arial", 10, "bold")).grid(row=4, column=1, columnspan=4, pady=10)

        self.update_tree()

    def update_tree(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for r in self.data["rules"]:
            logic = f"{', '.join(r['premises'])} -> {r['conclusion']}"
            self.tree.insert("", tk.END, values=(r["id"], logic, r["desc"]))

    def add_var(self):
        k, d = self.ent_v_key.get().strip().upper(), self.ent_v_desc.get().strip()
        if k and d:
            self.data["dictionary"][k] = d
            self.save_and_refresh()
            messagebox.showinfo("OK", f"Đã thêm biến {k}")
            self.ent_v_key.delete(0, tk.END); self.ent_v_desc.delete(0, tk.END)

    def add_rule(self):
        pre, con, desc = self.ent_r_pre.get().strip().upper(), self.ent_r_con.get().strip().upper(), self.ent_r_desc.get().strip()
        if pre and con and desc:
            new_id = f"R{len(self.data['rules']) + 1}"
            self.data["rules"].append({"id": new_id, "premises": [p.strip() for p in pre.split(',')], "conclusion": con, "desc": desc})
            self.save_and_refresh()
            self.update_tree()
            self.ent_r_pre.delete(0, tk.END); self.ent_r_con.delete(0, tk.END); self.ent_r_desc.delete(0, tk.END)

    def delete_rule(self):
        selected = self.tree.selection()
        if not selected: return
        rule_id = self.tree.item(selected[0])['values'][0]
        self.data["rules"] = [r for r in self.data["rules"] if r["id"] != rule_id]
        self.save_and_refresh()
        self.update_tree()

    def save_and_refresh(self):
        with open(self.kb_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=4)
        self.callback_refresh()

# =======================================================
# LỚP CHÍNH: DASHBOARD AI [cite: 302, 307]
# =======================================================
class AppGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SPVA - Intelligent Expert System Dashboard")
        self.root.geometry("1100x700")
        self.root.configure(padx=20, pady=20, bg="#dcdde1")
        self.initialize_engine()
        self.setup_ui()

    def initialize_engine(self):
        self.engine = InferenceEngine()

    def setup_ui(self):
        header = tk.Label(self.root, text="HỆ THỐNG CỐ VẤN XÉT DUYỆT HỒ SƠ (AI ADVISOR)", font=("Arial", 18, "bold"), bg="#dcdde1", fg="#2f3640")
        header.pack(pady=(0, 20))

        main_frame = tk.Frame(self.root, bg="#dcdde1")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Cột nhập liệu
        self.left_frame = tk.LabelFrame(main_frame, text=" 📝 Dữ liệu Hồ sơ ", font=("Arial", 12, "bold"), bg="white", padx=15, pady=15)
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        self.chk_container = tk.Frame(self.left_frame, bg="white")
        self.chk_container.pack(fill=tk.BOTH, expand=True)
        self.draw_checkboxes()

        btn_run = tk.Button(self.left_frame, text="Phân tích AI 🧠", command=self.run_ai, bg="#00a8ff", fg="white", font=("Arial", 12, "bold"), height=2)
        btn_run.pack(fill=tk.X, pady=(10, 5))
        tk.Button(self.left_frame, text="Làm mới (Clear)", command=self.clear, bg="#fbc531", font=("Arial", 10, "bold")).pack(fill=tk.X)

        # Cột kết quả
        right_frame = tk.Frame(main_frame, bg="#dcdde1")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.lbl_conf = tk.Label(right_frame, text="Độ hoàn thiện: 0%", font=("Arial", 14, "bold"), bg="#dcdde1")
        self.lbl_conf.pack(pady=5)
        self.prog = ttk.Progressbar(right_frame, orient="horizontal", mode="determinate")
        self.prog.pack(fill=tk.X, pady=5)

        self.txt_rec = tk.Text(right_frame, height=5, font=("Arial", 11, "italic"), bg="#f5f6fa", fg="#e67e22")
        self.txt_rec.pack(fill=tk.X, pady=10)
        self.txt_rec.insert(tk.END, "💡 Khuyến nghị sẽ xuất hiện tại đây...")

        self.txt_log = tk.Text(right_frame, font=("Consolas", 10), bg="white")
        self.txt_log.pack(fill=tk.BOTH, expand=True)

        tk.Button(right_frame, text="⚙️ Quản lý Luật (Admin Editor)", command=self.open_admin, bg="#353b48", fg="white").pack(side=tk.RIGHT, pady=10)

    def draw_checkboxes(self):
        for w in self.chk_container.winfo_children(): w.destroy()
        self.chk_vars = {}
        for k, d in self.engine.dictionary.items():
            if k not in {'U', 'V'}:
                v = tk.BooleanVar(); self.chk_vars[k] = v
                tk.Checkbutton(self.chk_container, text=f"{d} ({k})", variable=v, bg="white", font=("Arial", 10)).pack(anchor="w", pady=3)

    def open_admin(self): RuleManagerWindow(self.root, self.refresh)

    def refresh(self): self.initialize_engine(); self.draw_checkboxes(); self.clear()

    def clear(self):
        for v in self.chk_vars.values(): v.set(False)
        self.txt_log.delete(1.0, tk.END); self.txt_rec.delete(1.0, tk.END); self.prog["value"] = 0; self.lbl_conf.config(text="Độ hoàn thiện: 0%")

    def run_ai(self):
        facts = [k for k, v in self.chk_vars.items() if v.get()]
        if not facts: return messagebox.showwarning("!", "Hãy chọn dữ liệu!")
         
        self.txt_log.delete(1.0, tk.END); self.txt_rec.delete(1.0, tk.END)
        success, trace, final = self.engine.forward_chaining(facts, "V")
        
        target_premises = set()
        # Tìm xem luật nào trỏ tới mục tiêu "V" để lấy danh sách biến yêu cầu
        for rule in self.engine.rules:
            if rule.conclusion == "V":
                target_premises = rule.premises
                break 

        # Tính % = (Số biến đã đạt được / Tổng số biến yêu cầu) * 100
        if target_premises:
            achieved = target_premises.intersection(final)
            score = (len(achieved) / len(target_premises)) * 100
        else:
            score = 0
            
        # Ép % về 99 nếu hồ sơ chưa đạt (đề phòng lỗi làm tròn số của máy tính)
        if not success and score == 100:
            score = 99
        self.prog["value"] = score; self.lbl_conf.config(text=f"Độ hoàn thiện: {int(score)}%")
        
        for line in trace: self.txt_log.insert(tk.END, line + "\n")
        
        if success:
            self.txt_rec.insert(tk.END, "✅ HỒ SƠ ĐỦ ĐIỀU KIỆN ĐẶC CÁCH!")
        else:
            reasons = self.engine.analyze_missing_facts(final, "V")
            self.txt_rec.insert(tk.END, "⚠️ CẦN BỔ SUNG:\n" + "\n".join(reasons))

if __name__ == "__main__":
    root = tk.Tk(); app = AppGUI(root); root.mainloop()
