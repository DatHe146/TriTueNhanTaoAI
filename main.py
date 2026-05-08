import tkinter as tk
from tkinter import messagebox
from engine import InferenceEngine

class AppGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SPVA - Trợ lý Xét duyệt Hồ sơ Khoa học")
        self.root.geometry("900x550")
        self.root.configure(padx=20, pady=20)
        
        # Khởi tạo bộ máy logic
        try:
            self.engine = InferenceEngine()
        except Exception as e:
            messagebox.showerror("Lỗi dữ liệu", str(e))
            self.root.destroy()
            return

        self.checkbox_vars = {}
        self.create_widgets()

    def create_widgets(self):
        # Tiêu đề
        title_lbl = tk.Label(self.root, text="HỆ THỐNG XÉT DUYỆT HỒ SƠ KHOA HỌC DỰA TRÊN LOGIC MỆNH ĐỀ", font=("Helvetica", 15, "bold"), fg="#2C3E50")
        title_lbl.pack(pady=(0, 15))

        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Cột trái: Nơi nhập liệu (Facts)
        left_frame = tk.LabelFrame(main_frame, text="1. Chọn thông tin thực tế từ hồ sơ", font=("Helvetica", 11, "bold"), padx=15, pady=15)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Cột phải: Nơi hiển thị kết quả
        right_frame = tk.LabelFrame(main_frame, text="2. Lộ trình Suy diễn & Kết quả", font=("Helvetica", 11, "bold"), padx=15, pady=15)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Danh sách các mệnh đề cho phép người dùng chọn
        input_facts = ["P", "S", "R", "X", "T"] 
        for fact in input_facts:
            var = tk.BooleanVar()
            desc = self.engine.dictionary.get(fact, fact)
            chk = tk.Checkbutton(left_frame, text=f"{fact} - {desc}", variable=var, font=("Helvetica", 11))
            chk.pack(anchor="w", pady=5)
            self.checkbox_vars[fact] = var

        # === KHU VỰC NÚT ĐIỀU KHIỂN (ĐÃ CẬP NHẬT) ===
        btn_frame = tk.Frame(left_frame)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=20)
        
        # Nút Chạy suy diễn
        self.btn_run = tk.Button(btn_frame, text="Thực hiện Suy diễn tiến", command=self.run_inference, bg="#27AE60", fg="white", font=("Helvetica", 12, "bold"), height=2)
        self.btn_run.pack(fill=tk.X, pady=(0, 10)) # Thêm khoảng cách ở dưới (pady)

        # Nút Làm mới (Clear)
        self.btn_clear = tk.Button(btn_frame, text="Làm mới (Clear)", command=self.clear_all, bg="#E74C3C", fg="white", font=("Helvetica", 11, "bold"), height=1)
        self.btn_clear.pack(fill=tk.X)

        # Khung văn bản hiển thị vết log
        self.txt_log = tk.Text(right_frame, wrap=tk.WORD, font=("Consolas", 11), bg="#F8F9F9")
        self.txt_log.pack(fill=tk.BOTH, expand=True)

    # === HÀM MỚI: XỬ LÝ LÀM MỚI GIAO DIỆN ===
    def clear_all(self):
        # 1. Bỏ tích tất cả các ô checkbox
        for var in self.checkbox_vars.values():
            var.set(False)
        
        # 2. Xóa sạch khung hiển thị kết quả
        self.txt_log.delete(1.0, tk.END)

    def run_inference(self):
        # Lấy danh sách các Facts đã được tích chọn
        selected_facts = [fact for fact, var in self.checkbox_vars.items() if var.get()]

        if not selected_facts:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn ít nhất 1 thông tin từ hồ sơ!")
            return

        # Làm sạch màn hình log trước khi chạy
        self.txt_log.delete(1.0, tk.END)
        
        # Chạy thuật toán với mục tiêu "V" (Đặc cách)
        success, trace = self.engine.forward_chaining(selected_facts, "V")

        # In kết quả ra màn hình
        for line in trace:
            self.txt_log.insert(tk.END, line + "\n")
            
        if success:
            self.txt_log.insert(tk.END, "\n[HỢP LỆ] HỒ SƠ ĐƯỢC PHÊ DUYỆT ĐẶC CÁCH!", "success")
            self.txt_log.tag_config("success", foreground="green", font=("Consolas", 11, "bold"))
        else:
            self.txt_log.insert(tk.END, "\n[TỪ CHỐI] HỒ SƠ CHƯA ĐỦ ĐIỀU KIỆN.", "error")
            self.txt_log.tag_config("error", foreground="red", font=("Consolas", 11, "bold"))

if __name__ == "__main__":
    root = tk.Tk()
    app = AppGUI(root)
    root.mainloop()