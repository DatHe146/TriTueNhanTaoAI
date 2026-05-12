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
        """Nạp tri thức từ file JSON [cite: 105, 161]"""
        if not os.path.exists(kb_file):
            # hàm check xem fiel có tồn tại không để tránh sập chương trình
            return
        
        self.rules = []
        with open(kb_file, 'r', encoding='utf-8') as f:
            # with giúp tự động đống file sau khi đọc xong để giải phóng bộ nhớ 
            data = json.load(f) # ép kiểu toàn bộ file VB json thành một cấi trúc dictionary trong python
            self.dictionary = data.get("dictionary", {}) # lấy khối dic từ file json nếu không thì trả về rỗng
            for r in data.get("rules", []): # 
                self.rules.append(Rule(r["id"], r["premises"], r["conclusion"], r["desc"]))

    def forward_chaining(self, initial_facts, goal):
        """Thuật toán Suy diễn tiến [cite: 91]"""
        known_facts = set(initial_facts)
        agenda = list(initial_facts) 
        trace_log = []

        trace_log.append("--- HỆ THỐNG PHÂN TÍCH SUY DIỄN ---")
        while agenda:
            p = agenda.pop(0)
            for rule in self.rules:
                if p in rule.premises:
                    if rule.premises.issubset(known_facts):
                        if rule.conclusion not in known_facts:
                            known_facts.add(rule.conclusion)
                            agenda.append(rule.conclusion)
                            trace_log.append(f"[Kích hoạt {rule.rule_id}] Có ({', '.join(rule.premises)}) -> Suy ra {rule.conclusion}")
                            if rule.conclusion == goal:
                                return True, trace_log, known_facts
        return False, trace_log, known_facts

    def analyze_missing_facts(self, current_facts, goal):
        """Tìm các điều kiện còn thiếu để đạt mục tiêu [cite: 289, 363]"""
        missing_reasons = []
        for rule in self.rules:
            if rule.conclusion == goal:
                missing_premises = rule.premises - current_facts
                for m in missing_premises:
                    if m == 'U': # Nếu thiếu 'Hợp lệ', tìm sâu hơn vào R1
                        for r_sub in self.rules:
                            if r_sub.conclusion == 'U':
                                sub_m = r_sub.premises - current_facts
                                for sm in sub_m:
                                    if sm == 'T' and 'P' in current_facts: continue
                                    missing_reasons.append(f"- Thiếu: {self.dictionary.get(sm, sm)}")
                    else:
                        missing_reasons.append(f"- Thiếu: {self.dictionary.get(m, m)}")
        return list(set(missing_reasons))
    

    