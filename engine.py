import json
import os

class Rule:
    def __init__(self, rule_id, premises, conclusion, description):
        self.rule_id = rule_id
        self.premises = set(premises)
        self.conclusion = conclusion
        self.description = description

class InferenceEngine:
    def __init__(self, kb_file="kb_data.json"):
        self.rules = []
        self.dictionary = {}
        self.load_knowledge_base(kb_file)

    def load_knowledge_base(self, kb_file):
        """Đọc dữ liệu từ file JSON và khởi tạo các đối tượng Rule"""
        if not os.path.exists(kb_file):
            raise FileNotFoundError(f"Không tìm thấy file {kb_file}. Vui lòng kiểm tra lại!")
            
        with open(kb_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.dictionary = data["dictionary"]
            for r in data["rules"]:
                self.rules.append(Rule(r["id"], r["premises"], r["conclusion"], r["desc"]))

    def forward_chaining(self, initial_facts, goal):
        """Thuật toán Suy diễn tiến tự động"""
        known_facts = set(initial_facts)
        agenda = list(initial_facts)
        trace_log = []

        trace_log.append("--- BẮT ĐẦU XÉT DUYỆT HỒ SƠ ---")
        trace_log.append(f"Mục tiêu cần chứng minh: {goal} ({self.dictionary.get(goal, goal)})")
        
        # Hiển thị dữ liệu đầu vào bằng tiếng Việt
        input_desc = [self.dictionary.get(f, f) for f in initial_facts]
        trace_log.append(f"Dữ liệu ban đầu: {', '.join(input_desc)}\n")

        while agenda:
            p = agenda.pop(0)
            for rule in self.rules:
                # Nếu sự thật đang xét nằm trong tiền đề của luật
                if p in rule.premises:
                    # Kiểm tra xem TẤT CẢ tiền đề đã thỏa mãn chưa
                    if rule.premises.issubset(known_facts):
                        if rule.conclusion not in known_facts:
                            known_facts.add(rule.conclusion)
                            agenda.append(rule.conclusion)
                            
                            # Ghi lại vết suy luận để giải thích
                            reason = f"[{rule.rule_id}] Vì đã có ({', '.join(rule.premises)}) -> Suy ra {rule.conclusion} ({self.dictionary.get(rule.conclusion, rule.conclusion)})"
                            trace_log.append(reason)
                            
                            if rule.conclusion == goal:
                                trace_log.append(f"\n=> KẾT LUẬN: ĐẠT MỤC TIÊU '{goal}'.")
                                return True, trace_log
        
        trace_log.append(f"\n=> KẾT LUẬN: HỒ SƠ KHÔNG ĐẠT YÊU CẦU ĐỂ XÉT DIỆN '{goal}'.")
        return False, trace_log