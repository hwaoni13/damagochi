import json
import math
import os
import random
import tkinter as tk
from tkinter import ttk

SAVE_PATH = os.path.join(os.path.expanduser("~"), ".cozy_pets_save.json")


def default_state():
    return {
        "cat": {"name": "모모", "hunger": 75, "happy": 80, "energy": 85, "clean": 90, "xp": 0, "lv": 1, "sleeping": False},
        "plant": {"water": 70, "sun": 75, "growth": 10, "stage": 0, "blooms": 0},
        "room": {"time": "night", "weather": "rain", "lamp": True, "coffee": True, "plant": True, "book": True, "cat": True},
        "slime": {"color": "#7c3aed", "happy": 80, "size": 1.0, "bounce": 0, "flavor": "포도"},
    }


def load_state():
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        base = default_state()
        for k in base:
            if isinstance(data.get(k), dict):
                base[k].update(data[k])
        return base
    except Exception:
        return default_state()


def save_state(state):
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def clamp(v, lo=0, hi=100):
    return max(lo, min(hi, v))


class CozyPetsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cozy Pets — 4-in-1 미니 키우기")
        self.geometry("540x560")
        self.resizable(False, False)
        self.configure(bg="#111827")

        self.state_data = load_state()
        self.tick_count = 0
        self.drops = [[random.randint(60, 440), random.randint(40, 210)] for _ in range(28)]

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background="#111827", borderwidth=0)
        style.configure("TNotebook.Tab", background="#1f2937", foreground="#e5e7eb", padding=[12, 7], font=("Malgun Gothic", 9, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#6366f1")], foreground=[("selected", "#ffffff")])

        header = tk.Label(self, text="Cozy Pets · 나만의 작은 힐링 모음집", bg="#111827", fg="#f9fafb", font=("Malgun Gothic", 13, "bold"))
        header.pack(pady=(12, 6))

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.build_cat_tab()
        self.build_plant_tab()
        self.build_room_tab()
        self.build_slime_tab()

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(200, self.loop)
        self.after(5000, self.passive_tick)

    def make_tab(self, title):
        f = tk.Frame(self.nb, bg="#182030")
        self.nb.add(f, text=title)
        return f

    def make_btn(self, parent, text, cmd, bg="#374151"):
        return tk.Button(
            parent, text=text, command=cmd, bg=bg, fg="#ffffff",
            activebackground="#4f46e5", activeforeground="#ffffff",
            relief="flat", padx=11, pady=6, font=("Malgun Gothic", 9, "bold"), cursor="hand2"
        )

    # ---------- 1. 고양이 다마고치 ----------
    def build_cat_tab(self):
        tab = self.make_tab("고양이 펫")
        self.cat_canvas = tk.Canvas(tab, width=480, height=250, bg="#1e293b", highlightthickness=0)
        self.cat_canvas.pack(pady=14)

        self.cat_info = tk.Label(tab, text="", bg="#182030", fg="#e5e7eb", font=("Malgun Gothic", 10, "bold"))
        self.cat_info.pack(pady=4)

        self.cat_msg = tk.Label(tab, text="모모가 너를 쳐다보고 있어!", bg="#182030", fg="#a5b4fc", font=("Malgun Gothic", 9))
        self.cat_msg.pack(pady=(0, 10))

        row = tk.Frame(tab, bg="#182030")
        row.pack()
        self.make_btn(row, "밥 주기", self.cat_feed, "#10b981").pack(side="left", padx=4)
        self.make_btn(row, "놀아주기", self.cat_play, "#6366f1").pack(side="left", padx=4)
        self.make_btn(row, "재우기/깨우기", self.cat_sleep, "#f59e0b").pack(side="left", padx=4)
        self.make_btn(row, "씻기기", self.cat_clean, "#06b6d4").pack(side="left", padx=4)

        self.update_cat_ui()

    def add_cat_xp(self, amt):
        c = self.state_data["cat"]
        c["xp"] += amt
        if c["xp"] >= c["lv"] * 40:
            c["xp"] = 0
            c["lv"] += 1
            self.cat_msg.config(text=f"축하해! 레벨 {c['lv']}로 성장했어!")

    def cat_feed(self):
        c = self.state_data["cat"]
        c["sleeping"] = False
        c["hunger"] = clamp(c["hunger"] + 22)
        c["happy"] = clamp(c["happy"] + 5)
        self.add_cat_xp(10)
        self.cat_msg.config(text="냠냠! 맛있는 간식 고마워!")
        self.update_cat_ui()

    def cat_play(self):
        c = self.state_data["cat"]
        c["sleeping"] = False
        if c["energy"] < 15:
            self.cat_msg.config(text="졸려서 못 놀겠어... 잠깐 재워줘!")
            return
        c["happy"] = clamp(c["happy"] + 20)
        c["energy"] = clamp(c["energy"] - 14)
        c["hunger"] = clamp(c["hunger"] - 8)
        self.add_cat_xp(15)
        self.cat_msg.config(text="신난다! 쥐돌이 잡았다!")
        self.update_cat_ui()

    def cat_sleep(self):
        c = self.state_data["cat"]
        c["sleeping"] = not c["sleeping"]
        if c["sleeping"]:
            c["energy"] = clamp(c["energy"] + 25)
            self.cat_msg.config(text="쿨쿨... 좋은 꿈 꾸는 중!")
        else:
            self.cat_msg.config(text="기분 좋게 일어났어!")
        self.update_cat_ui()

    def cat_clean(self):
        c = self.state_data["cat"]
        c["clean"] = 100
        c["happy"] = clamp(c["happy"] + 8)
        self.add_cat_xp(8)
        self.cat_msg.config(text="보송보송 깨끗해졌어!")
        self.update_cat_ui()

    def update_cat_ui(self):
        c = self.state_data["cat"]
        stage = "아기 고양이" if c["lv"] < 3 else ("어린 고양이" if c["lv"] < 6 else "왕관 고양이")
        self.cat_info.config(text=f"Lv.{c['lv']} {c['name']} ({stage})   배고픔:{c['hunger']}  행복:{c['happy']}  체력:{c['energy']}  청결:{c['clean']}")

    def draw_cat(self):
        cv = self.cat_canvas
        cv.delete("all")
        c = self.state_data["cat"]
        bob = int(math.sin(self.tick_count * 0.25) * 4) if not c["sleeping"] else 0

        # Floor
        cv.create_rectangle(0, 198, 480, 250, fill="#334155", outline="")
        # Shadow
        cv.create_oval(180, 195, 300, 215, fill="#0f172a", outline="")

        cx, cy = 240, 145 + bob
        # Ears
        cv.create_polygon(cx - 52, cy - 28, cx - 44, cy - 72, cx - 10, cy - 42, fill="#fbbf24", outline="#92400e", width=3)
        cv.create_polygon(cx + 52, cy - 28, cx + 44, cy - 72, cx + 10, cy - 42, fill="#fbbf24", outline="#92400e", width=3)
        # Body/Head
        cv.create_oval(cx - 60, cy - 50, cx + 60, cy + 56, fill="#fcd34d", outline="#92400e", width=3)
        # Crown at high level
        if c["lv"] >= 6:
            cv.create_polygon(cx - 26, cy - 48, cx - 22, cy - 76, cx - 8, cy - 58, cx, cy - 82, cx + 8, cy - 58, cx + 22, cy - 76, cx + 26, cy - 48, fill="#facc15", outline="#a16207", width=2)
        # Eyes
        if c["sleeping"]:
            cv.create_arc(cx - 32, cy - 12, cx - 12, cy + 4, start=0, extent=-180, style="arc", width=3, outline="#1f2937")
            cv.create_arc(cx + 12, cy - 12, cx + 32, cy + 4, start=0, extent=-180, style="arc", width=3, outline="#1f2937")
            cv.create_text(cx + 68, cy - 52 + (self.tick_count % 10), text="Zzz", fill="#cbd5e1", font=("Malgun Gothic", 12, "bold"))
        else:
            cv.create_oval(cx - 28, cy - 10, cx - 14, cy + 6, fill="#111827", outline="")
            cv.create_oval(cx + 14, cy - 10, cx + 28, cy + 6, fill="#111827", outline="")
        # Blush & Nose
        cv.create_oval(cx - 42, cy + 6, cx - 26, cy + 16, fill="#fda4af", outline="")
        cv.create_oval(cx + 26, cy + 6, cx + 42, cy + 16, fill="#fda4af", outline="")
        cv.create_polygon(cx - 6, cy + 8, cx + 6, cy + 8, cx, cy + 15, fill="#f43f5e", outline="")

    # ---------- 2. 작은 화분 키우기 ----------
    def build_plant_tab(self):
        tab = self.make_tab("화분 키우기")
        self.plant_canvas = tk.Canvas(tab, width=480, height=250, bg="#172554", highlightthickness=0)
        self.plant_canvas.pack(pady=14)

        self.plant_info = tk.Label(tab, text="", bg="#182030", fg="#e5e7eb", font=("Malgun Gothic", 10, "bold"))
        self.plant_info.pack(pady=4)

        self.plant_msg = tk.Label(tab, text="물과 햇빛을 챙겨서 꽃을 피워봐!", bg="#182030", fg="#6ee7b7", font=("Malgun Gothic", 9))
        self.plant_msg.pack(pady=(0, 10))

        row = tk.Frame(tab, bg="#182030")
        row.pack()
        self.make_btn(row, "물 주기", self.plant_water, "#0ea5e9").pack(side="left", padx=4)
        self.make_btn(row, "햇빛 쬐기", self.plant_sun, "#f59e0b").pack(side="left", padx=4)
        self.make_btn(row, "영양제", self.plant_fert, "#10b981").pack(side="left", padx=4)
        self.make_btn(row, "새 씨앗", self.plant_reset, "#64748b").pack(side="left", padx=4)

        self.update_plant_ui()

    def plant_grow(self, amt):
        p = self.state_data["plant"]
        p["growth"] = min(100, p["growth"] + amt)
        old = p["stage"]
        p["stage"] = 0 if p["growth"] < 25 else (1 if p["growth"] < 55 else (2 if p["growth"] < 85 else 3))
        if p["stage"] == 3 and old < 3:
            p["blooms"] += 1
            self.plant_msg.config(text="예쁜 꽃이 만개했어! 새 씨앗도 심을 수 있어!")

    def plant_water(self):
        p = self.state_data["plant"]
        p["water"] = clamp(p["water"] + 25)
        self.plant_grow(10)
        self.plant_msg.config(text="촉촉하게 물 줬어!")
        self.update_plant_ui()

    def plant_sun(self):
        p = self.state_data["plant"]
        p["sun"] = clamp(p["sun"] + 25)
        self.plant_grow(12)
        self.plant_msg.config(text="따뜻한 햇살 가득!")
        self.update_plant_ui()

    def plant_fert(self):
        p = self.state_data["plant"]
        self.plant_grow(22)
        self.plant_msg.config(text="쑥쑥 자라는 영양제 완료!")
        self.update_plant_ui()

    def plant_reset(self):
        p = self.state_data["plant"]
        p["growth"] = 5
        p["stage"] = 0
        self.plant_msg.config(text="새로운 씨앗을 심었어!")
        self.update_plant_ui()

    def update_plant_ui(self):
        p = self.state_data["plant"]
        names = ["씨앗", "새싹", "봉오리", "만개한 꽃"]
        self.plant_info.config(text=f"상태: {names[p['stage']]} ({p['growth']}%)   수분:{p['water']}  햇빛:{p['sun']}  피운 꽃:{p['blooms']}송이")

    def draw_plant(self):
        cv = self.plant_canvas
        cv.delete("all")
        p = self.state_data["plant"]
        # Sun
        cv.create_oval(390, 20, 445, 75, fill="#fde047", outline="")
        # Shelf
        cv.create_rectangle(0, 202, 480, 250, fill="#3f2e21", outline="")
        # Pot
        cv.create_polygon(185, 145, 295, 145, 278, 208, 202, 208, fill="#c2410c", outline="#7c2d12", width=3)
        cv.create_rectangle(178, 134, 302, 150, fill="#ea580c", outline="#7c2d12", width=3)
        # Soil
        cv.create_oval(188, 134, 292, 150, fill="#451a03", outline="")

        sway = int(math.sin(self.tick_count * 0.18) * 4)
        st = p["stage"]
        if st == 0:
            cv.create_oval(232, 128, 248, 142, fill="#a16207", outline="")
        elif st == 1:
            cv.create_line(240, 140, 240 + sway, 95, fill="#22c55e", width=6)
            cv.create_oval(215 + sway, 82, 242 + sway, 102, fill="#4ade80", outline="")
            cv.create_oval(238 + sway, 82, 265 + sway, 102, fill="#4ade80", outline="")
        elif st == 2:
            cv.create_line(240, 140, 240 + sway, 72, fill="#16a34a", width=7)
            cv.create_oval(205 + sway, 98, 242 + sway, 118, fill="#4ade80", outline="")
            cv.create_oval(238 + sway, 98, 275 + sway, 118, fill="#4ade80", outline="")
            cv.create_oval(224 + sway, 52, 256 + sway, 84, fill="#f472b6", outline="#be185d", width=2)
        else:
            cv.create_line(240, 140, 240 + sway, 66, fill="#16a34a", width=7)
            cv.create_oval(202 + sway, 98, 242 + sway, 118, fill="#4ade80", outline="")
            cv.create_oval(238 + sway, 98, 278 + sway, 118, fill="#4ade80", outline="")
            for i in range(6):
                ang = i * math.pi / 3
                px = 240 + sway + math.cos(ang) * 20
                py = 60 + math.sin(ang) * 20
                cv.create_oval(px - 12, py - 12, px + 12, py + 12, fill="#f472b6", outline="")
            cv.create_oval(227 + sway, 47, 253 + sway, 73, fill="#fde047", outline="")

    # ---------- 3. 나만의 작은 방 ----------
    def build_room_tab(self):
        tab = self.make_tab("작은 방")
        self.room_canvas = tk.Canvas(tab, width=480, height=270, bg="#0f172a", highlightthickness=0)
        self.room_canvas.pack(pady=14)

        row1 = tk.Frame(tab, bg="#182030")
        row1.pack(pady=4)
        self.make_btn(row1, "낮", lambda: self.set_room("time", "day"), "#38bdf8").pack(side="left", padx=3)
        self.make_btn(row1, "노을", lambda: self.set_room("time", "sunset"), "#fb923c").pack(side="left", padx=3)
        self.make_btn(row1, "밤", lambda: self.set_room("time", "night"), "#4f46e5").pack(side="left", padx=3)
        self.make_btn(row1, "맑음", lambda: self.set_room("weather", "clear"), "#475569").pack(side="left", padx=6)
        self.make_btn(row1, "비", lambda: self.set_room("weather", "rain"), "#0284c7").pack(side="left", padx=3)
        self.make_btn(row1, "눈", lambda: self.set_room("weather", "snow"), "#64748b").pack(side="left", padx=3)

        row2 = tk.Frame(tab, bg="#182030")
        row2.pack(pady=8)
        for key, label in [("lamp", "스탠드"), ("coffee", "커피"), ("plant", "화분"), ("book", "책"), ("cat", "고양이")]:
            self.make_btn(row2, label, lambda k=key: self.toggle_room(k), "#334155").pack(side="left", padx=4)

    def set_room(self, k, v):
        self.state_data["room"][k] = v

    def toggle_room(self, k):
        self.state_data["room"][k] = not self.state_data["room"][k]

    def draw_room(self):
        cv = self.room_canvas
        cv.delete("all")
        r = self.state_data["room"]
        sky_colors = {"day": "#60a5fa", "sunset": "#fb7185", "night": "#0b1120"}
        cv.create_rectangle(0, 0, 480, 270, fill="#1f2937", outline="")
        # Window
        cv.create_rectangle(100, 24, 380, 170, fill=sky_colors.get(r["time"], "#0b1120"), outline="#475569", width=6)
        if r["weather"] == "rain":
            for d in self.drops:
                d[1] += 7
                if d[1] > 168:
                    d[1] = 28
                    d[0] = random.randint(108, 372)
                if 108 <= d[0] <= 372:
                    cv.create_line(d[0], d[1], d[0] - 2, d[1] + 10, fill="#93c5fd", width=2)
        elif r["weather"] == "snow":
            for d in self.drops:
                d[1] += 2
                if d[1] > 168:
                    d[1] = 28
                    d[0] = random.randint(108, 372)
                if 108 <= d[0] <= 372:
                    cv.create_oval(d[0], d[1], d[0] + 4, d[1] + 4, fill="#f8fafc", outline="")
        # Desk
        cv.create_rectangle(0, 185, 480, 270, fill="#78350f", outline="#451a03", width=3)
        if r["lamp"]:
            cv.create_oval(25, 110, 130, 200, fill="#422006", outline="")
            cv.create_rectangle(74, 152, 82, 195, fill="#d97706", outline="")
            cv.create_polygon(52, 152, 104, 152, 92, 122, 64, 122, fill="#fde047", outline="")
        if r["coffee"]:
            cv.create_rectangle(170, 170, 198, 200, fill="#f8fafc", outline="#cbd5e1", width=2)
            cv.create_arc(193, 176, 206, 192, start=-90, extent=180, style="arc", width=2, outline="#f8fafc")
        if r["book"]:
            cv.create_rectangle(230, 186, 302, 202, fill="#4f46e5", outline="")
            cv.create_rectangle(236, 172, 296, 186, fill="#e11d48", outline="")
        if r["plant"]:
            cv.create_polygon(330, 172, 368, 172, 362, 202, 336, 202, fill="#ea580c", outline="")
            cv.create_oval(326, 145, 350, 170, fill="#22c55e", outline="")
            cv.create_oval(346, 145, 372, 170, fill="#4ade80", outline="")
        if r["cat"]:
            cv.create_oval(390, 172, 444, 204, fill="#fbbf24", outline="#92400e", width=2)
            cv.create_polygon(396, 174, 400, 158, 412, 172, fill="#fbbf24", outline="#92400e", width=2)
            cv.create_polygon(438, 174, 434, 158, 422, 172, fill="#fbbf24", outline="#92400e", width=2)

    # ---------- 4. 우주 슬라임 연구소 ----------
    def build_slime_tab(self):
        tab = self.make_tab("우주 슬라임")
        self.slime_canvas = tk.Canvas(tab, width=480, height=250, bg="#09091a", highlightthickness=0)
        self.slime_canvas.pack(pady=14)

        self.slime_info = tk.Label(tab, text="", bg="#182030", fg="#e5e7eb", font=("Malgun Gothic", 10, "bold"))
        self.slime_info.pack(pady=4)

        row = tk.Frame(tab, bg="#182030")
        row.pack(pady=8)
        self.make_btn(row, "말랑 먹이", self.slime_feed, "#10b981").pack(side="left", padx=4)
        self.make_btn(row, "춤추기!", self.slime_dance, "#ec4899").pack(side="left", padx=4)
        self.make_btn(row, "색깔 섞기", self.slime_color, "#8b5cf6").pack(side="left", padx=4)
        self.make_btn(row, "크기 리셋", self.slime_reset, "#475569").pack(side="left", padx=4)

        self.update_slime_ui()

    def slime_feed(self):
        s = self.state_data["slime"]
        s["size"] = min(1.45, round(s["size"] + 0.08, 2))
        s["happy"] = clamp(s["happy"] + 15)
        self.update_slime_ui()

    def slime_dance(self):
        s = self.state_data["slime"]
        s["bounce"] = 18
        s["happy"] = clamp(s["happy"] + 10)
        self.update_slime_ui()

    def slime_color(self):
        palette = [("#7c3aed", "포도"), ("#ec4899", "딸기"), ("#06b6d4", "소다"), ("#10b981", "멜론"), ("#f59e0b", "망고")]
        c, f = random.choice(palette)
        self.state_data["slime"]["color"] = c
        self.state_data["slime"]["flavor"] = f
        self.update_slime_ui()

    def slime_reset(self):
        self.state_data["slime"]["size"] = 1.0
        self.update_slime_ui()

    def update_slime_ui(self):
        s = self.state_data["slime"]
        self.slime_info.config(text=f"맛: {s['flavor']} 슬라임   행복도:{s['happy']}   크기:{int(s['size']*100)}%")

    def draw_slime(self):
        cv = self.slime_canvas
        cv.delete("all")
        s = self.state_data["slime"]
        if s["bounce"] > 0:
            s["bounce"] -= 1
        yoff = int(abs(math.sin(self.tick_count * 0.28)) * (10 + s["bounce"] * 2))
        sq = math.sin(self.tick_count * 0.28) * 6
        rx = 65 * s["size"] + sq
        ry = 50 * s["size"] - sq * 0.6
        cx, cy = 240, 175 - yoff
        cv.create_oval(cx - rx, cy - ry, cx + rx, cy + ry, fill=s["color"], outline="#ffffff", width=2)
        cv.create_oval(cx - 24, cy - 10, cx - 10, cy + 6, fill="#0f172a", outline="")
        cv.create_oval(cx + 10, cy - 10, cx + 24, cy + 6, fill="#0f172a", outline="")
        cv.create_arc(cx - 12, cy + 6, cx + 12, cy + 20, start=0, extent=-180, style="arc", width=3, outline="#0f172a")

    # ---------- Loops ----------
    def loop(self):
        self.tick_count += 1
        self.draw_cat()
        self.draw_plant()
        self.draw_room()
        self.draw_slime()
        self.after(60, self.loop)

    def passive_tick(self):
        c = self.state_data["cat"]
        if not c["sleeping"]:
            c["hunger"] = clamp(c["hunger"] - 2)
            c["happy"] = clamp(c["happy"] - 1)
            c["energy"] = clamp(c["energy"] - 1)
        else:
            c["energy"] = clamp(c["energy"] + 4)
        p = self.state_data["plant"]
        p["water"] = clamp(p["water"] - 1)
        self.update_cat_ui()
        self.update_plant_ui()
        save_state(self.state_data)
        self.after(6000, self.passive_tick)

    def on_close(self):
        save_state(self.state_data)
        self.destroy()


if __name__ == "__main__":
    app = CozyPetsApp()
    app.mainloop()
