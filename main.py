import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime, date, timedelta

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


# --- GLOBAL DATA STRUCTURE FOR HISTORY & REPORTS ---
# Structure: { child_name: { "weeks": { "YYYY-WW": { "completed": int, "total": int } } } }
history_data = {}

DAYS_OF_WEEK = ["M", "T", "W", "T", "F", "S", "S"]


def get_current_week_key():
    """Returns ISO year and week string, e.g., '2026-W29'. Weeks start on Monday."""
    today = date.today()
    iso_year, iso_week, _ = today.isocalendar()
    return f"{iso_year}-W{iso_week:02d}"


def create_oval_button(canvas, x1, y1, x2, y2, bg, text, fg="white", font=("Segoe UI", 9, "bold"), command=None, double_click_command=None):
    """Creates a custom pill/oval shaped button directly on a Tkinter Canvas."""
    oval_id = canvas.create_oval(x1, y1, x2, y2, fill=bg, outline="")
    text_id = canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=text, fill=fg, font=font)

    if command:
        canvas.tag_bind(oval_id, "<Button-1>", lambda e: command())
        canvas.tag_bind(text_id, "<Button-1>", lambda e: command())

    if double_click_command:
        canvas.tag_bind(oval_id, "<Double-Button-1>", lambda e: double_click_command())
        canvas.tag_bind(text_id, "<Double-Button-1>", lambda e: double_click_command())
        
    return oval_id, text_id


# --- MAIN APPLICATION CLASS ---
class HeroTrackApp:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ HeroTrack - Kids Daily Routine & Monthly Progress")
        self.root.geometry("1100x650")
        self.root.configure(bg="#f4f6f7")

        self.registered_children = []  # List of child_state dicts
        self.last_check_week = get_current_week_key()

        self.setup_styles()
        
        # Stacked Container for View Switching (Daily Panel vs Monthly Report)
        self.main_container = tk.Frame(self.root, bg="#f4f6f7")
        self.main_container.pack(fill="both", expand=True)

        self.daily_view = tk.Frame(self.main_container, bg="#f4f6f7")
        self.report_view = tk.Frame(self.main_container, bg="#f4f6f7")

        # Show Daily View by default
        self.daily_view.pack(fill="both", expand=True)

        self.build_top_bar()
        self.build_daily_interface()
        self.build_report_interface()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        # Daily Progress Bar style
        style.configure("Daily.Vertical.TProgressbar", thickness=12, troughcolor="#edf2f7", background="#2ecc71")
        # Light Bright Green Monthly Progress Bar style
        style.configure("Monthly.Horizontal.TProgressbar", thickness=16, troughcolor="#edf2f7", background="#2ecc71")

    def build_top_bar(self):
        top_setup = tk.Frame(self.daily_view, bg="#2c3e50", pady=18, bd=0)
        top_setup.pack(fill="x", side="top")

        app_logo_label = tk.Label(top_setup, text="🚀 HeroTrack :", font=("Segoe UI", 13, "bold"), bg="#2c3e50", fg="#ecf0f1")
        app_logo_label.pack(side="left", padx=(20, 5))

        tk.Label(top_setup, text="Child Name:", font=("Segoe UI", 11), bg="#2c3e50", fg="#bdc3c7").pack(side="left", padx=5)

        self.child_entry = tk.Entry(top_setup, font=("Segoe UI", 11), width=18, bg="#34495e", fg="white", insertbackground="white", bd=0, relief="flat")
        self.child_entry.pack(side="left", padx=5, ipady=3)
        self.child_entry.bind("<Return>", self.add_child)

        add_child_btn = tk.Button(
            top_setup,
            text="✨ Register Profile",
            bg="#1abc9c",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            activebackground="#16a085",
            activeforeground="white",
            command=self.add_child,
            padx=10,
            cursor="hand2"
        )
        add_child_btn.pack(side="left", padx=10)

        # Monthly Report Button placed right next to Register Profile button
        report_btn = tk.Button(
            top_setup,
            text="📊 Monthly Report",
            bg="#8e44ad",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            activebackground="#732d91",
            activeforeground="white",
            command=self.show_report_view,
            padx=12,
            cursor="hand2"
        )
        report_btn.pack(side="left", padx=5)

    def build_daily_interface(self):
        scroll_container = tk.Frame(self.daily_view, bg="#f4f6f7")
        scroll_container.pack(fill="both", expand=True, pady=10)

        canvas = tk.Canvas(scroll_container, bg="#f4f6f7", bd=0, highlightthickness=0)
        scrollbar = tk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview, bg="#f4f6f7")
        self.scrollable_frame = tk.Frame(canvas, bg="#f4f6f7")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # --- AUTOMATIC MONDAY RESET ENGINE ---
    def check_and_auto_reset_week(self):
        current_week = get_current_week_key()
        if current_week != self.last_check_week:
            # New Monday detected -> auto archive and reset
            for child in self.registered_children:
                self.archive_child_weekly_stats(child, self.last_check_week)
                self.reset_child_tasks_for_new_week(child)
            self.last_check_week = current_week
            messagebox.showinfo("🗓️ New Week Started!", "Welcome to a new week! Daily tasks have been reset, and last week's progress is saved to Monthly Reports.")

    def archive_child_weekly_stats(self, child_state, week_key):
        c_name = child_state["name"]
        if c_name not in history_data:
            history_data[c_name] = {"weeks": {}}

        tasks = child_state["tasks"]
        completed = sum(1 for t in tasks if t["completed"])
        total = len(tasks)

        history_data[c_name]["weeks"][week_key] = {
            "completed": completed,
            "total": total
        }

    def reset_child_tasks_for_new_week(self, child_state):
        for t in child_state["tasks"]:
            t["completed"] = False
            t["canvas"].itemconfig(t["oval_id"], fill="#f1f5f9")
            t["canvas"].itemconfig(t["text_id"], text=f"📌 {t['name']}", fill="#334155")
        child_state["update_progress"]()

    # --- DRAW CIRCULAR PROGRESS WITH CENTER BUTTON ---
    def draw_circular_progress(self, canvas, percentage, reset_cmd):
        canvas.delete("all")
        width = 110
        height = 110
        thickness = 10
        x0 = thickness
        y0 = thickness
        x1 = width - thickness
        y1 = height - thickness

        # Background Circle Arc
        canvas.create_arc(x0, y0, x1, y1, start=0, extent=359.9, outline="#e2e8f0", width=thickness, style="arc")

        # Active Progress Circle Arc
        if percentage > 0:
            extent = -359.9 * (percentage / 100.0)
            canvas.create_arc(x0, y0, x1, y1, start=90, extent=extent, outline="#2980b9", width=thickness, style="arc")

        # Center Circular Reset Button
        btn_r = 24
        cx, cy = width / 2, height / 2
        oval_id = canvas.create_oval(cx - btn_r, cy - btn_r, cx + btn_r, cy + btn_r, fill="#6b46c1", outline="")
        text_id = canvas.create_text(cx, cy, text="🗓️\nReset", fill="white", font=("Segoe UI", 7, "bold"), justify="center")

        canvas.tag_bind(oval_id, "<Button-1>", lambda e: reset_cmd())
        canvas.tag_bind(text_id, "<Button-1>", lambda e: reset_cmd())

    # --- CHILD REGISTRATION & ROW CREATION ---
    def add_child(self, event=None):
        self.check_and_auto_reset_week()
        child_name = self.child_entry.get().strip()
        if not child_name:
            messagebox.showwarning("⚠️ Warning", "Please enter a child's name!")
            return

        child_row_frame = tk.Frame(self.scrollable_frame, bg="white", bd=1, relief="ridge", pady=10, padx=10)
        child_row_frame.pack(fill="x", pady=8, padx=10)

        child_state = {
            "name": child_name,
            "tasks": [],
            "avatar_label": None,
            "frame": child_row_frame,
            "update_progress": None
        }
        self.registered_children.append(child_state)

        # 1. Profile / Avatar Section
        profile_frame = tk.Frame(child_row_frame, bg="white")
        profile_frame.pack(side="left", padx=(0, 15), anchor="n")

        avatar_lbl = tk.Label(profile_frame, text="⭐", font=("Segoe UI", 18), bg="#e2e8f0", width=3, height=1)
        avatar_lbl.pack(side="top", pady=2)
        child_state["avatar_label"] = avatar_lbl

        def choose_avatar():
            file_path = filedialog.askopenfilename(
                title="Select Profile Picture",
                filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif *.bmp")]
            )
            if file_path and HAS_PIL:
                try:
                    img = Image.open(file_path).resize((40, 40), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    avatar_lbl.config(image=photo, text="", width=40, height=40)
                    avatar_lbl.image = photo
                except Exception as e:
                    messagebox.showerror("Error", f"Could not load image: {e}")
            elif file_path and not HAS_PIL:
                messagebox.showinfo("Notice", "Install 'Pillow' (`pip install Pillow`) for custom photos.")

        pic_btn = tk.Button(profile_frame, text="📷 Photo", font=("Segoe UI", 8), bg="#edf2f7", fg="#4a5568", relief="flat", command=choose_avatar, cursor="hand2")
        pic_btn.pack(side="top", pady=(2, 5))

        name_label = tk.Label(profile_frame, text=child_name, font=("Segoe UI", 11, "bold"), bg="white", fg="#2c3e50", width=12, anchor="center", cursor="hand2")
        name_label.pack(side="top", pady=2)

        def edit_child_name(event=None):
            new_name = simpledialog.askstring("Edit Child Name", "Update child's name:", initialvalue=child_state["name"])
            if new_name and new_name.strip():
                old_name = child_state["name"]
                child_state["name"] = new_name.strip()
                name_label.config(text=child_state["name"])
                if old_name in history_data:
                    history_data[child_state["name"]] = history_data.pop(old_name)

        name_label.bind("<Double-Button-1>", edit_child_name)

        def remove_child():
            if child_state in self.registered_children:
                self.registered_children.remove(child_state)
            child_row_frame.destroy()

        remove_child_btn = tk.Button(profile_frame, text="❌ Remove", font=("Segoe UI", 8, "bold"), bg="#fed7d7", fg="#9b2c2c", relief="flat", command=remove_child, cursor="hand2")
        remove_child_btn.pack(side="top", pady=(8, 0))

        # 2. Vertical Missions Container
        missions_section = tk.Frame(child_row_frame, bg="white")
        missions_section.pack(side="left", fill="both", expand=True, padx=10)

        task_input_frame = tk.Frame(missions_section, bg="white")
        task_input_frame.pack(anchor="w", pady=(0, 8))

        task_entry = tk.Entry(task_input_frame, font=("Segoe UI", 10), width=16, bg="#f8f9fa", fg="#2c3e50", relief="groove")
        task_entry.pack(side="left", padx=(0, 5))

        tasks_vertical_container = tk.Frame(missions_section, bg="white")
        tasks_vertical_container.pack(anchor="w", fill="x")

        # 3. Right Progress Metrics
        metrics_frame = tk.Frame(child_row_frame, bg="white")
        metrics_frame.pack(side="right", padx=(15, 5), anchor="n")

        # --- 7 DAILY VERTICAL PROGRESS BARS & RESET BUTTON ---
        daily_container = tk.Frame(metrics_frame, bg="white")
        daily_container.pack(side="left", padx=(0, 20), anchor="n")

        tk.Label(daily_container, text="Daily Progress:", font=("Segoe UI", 8, "bold"), bg="white", fg="#27ae60").pack(anchor="center")

        bars_frame = tk.Frame(daily_container, bg="white")
        bars_frame.pack(side="top", pady=5)

        daily_bars = []
        today_weekday = date.today().weekday()  # 0 = Monday, 6 = Sunday

        for i, day_initial in enumerate(DAYS_OF_WEEK):
            col_frame = tk.Frame(bars_frame, bg="white")
            col_frame.pack(side="left", padx=3)

            bar = ttk.Progressbar(col_frame, orient="vertical", length=70, mode="determinate", style="Daily.Vertical.TProgressbar")
            bar.pack(side="top")
            daily_bars.append(bar)

            lbl_fg = "#2ecc71" if i == today_weekday else "#7f8c8d"
            lbl_font = ("Segoe UI", 8, "bold") if i == today_weekday else ("Segoe UI", 8)
            tk.Label(col_frame, text=day_initial, font=lbl_font, bg="white", fg=lbl_fg).pack(side="top", pady=(2, 0))

        def reset_daily_only():
            for t in child_state["tasks"]:
                t["completed"] = False
                t["canvas"].itemconfig(t["oval_id"], fill="#f1f5f9")
                t["canvas"].itemconfig(t["text_id"], text=f"📌 {t['name']}", fill="#334155")
            update_progress()

        reset_day_btn = tk.Button(
            daily_container,
            text="🔄 Reset Day",
            font=("Segoe UI", 8, "bold"),
            bg="#feebc8",
            fg="#c05621",
            relief="flat",
            command=reset_daily_only,
            cursor="hand2"
        )
        reset_day_btn.pack(side="top", pady=(6, 0))

        # --- CIRCULAR WEEKLY PROGRESS BAR & CENTERED RESET BUTTON ---
        weekly_container = tk.Frame(metrics_frame, bg="white")
        weekly_container.pack(side="left", anchor="n")

        tk.Label(weekly_container, text="Weekly Target:", font=("Segoe UI", 8, "bold"), bg="white", fg="#2980b9").pack(anchor="center")

        weekly_canvas = tk.Canvas(weekly_container, width=110, height=110, bg="white", highlightthickness=0)
        weekly_canvas.pack(side="top", pady=2)

        weekly_percent_lbl = tk.Label(weekly_container, text="0% (Weekly)", font=("Segoe UI", 8, "bold"), bg="white", fg="#7f8c8d")
        weekly_percent_lbl.pack(side="top", pady=(2, 0))

        def update_progress():
            tasks = child_state["tasks"]
            if not tasks:
                for b in daily_bars:
                    b['value'] = 0
                self.draw_circular_progress(weekly_canvas, 0, lambda: self.reset_child_tasks_for_new_week(child_state))
                weekly_percent_lbl.config(text="0% (Weekly)", fg="#7f8c8d")
                return

            completed = sum(1 for t in tasks if t["completed"])
            total = len(tasks)
            percentage = int((completed / total) * 100)

            # Update today's vertical progress bar
            daily_bars[today_weekday]['value'] = percentage

            # Update circular weekly progress bar
            weekly_percentage = int((completed / max(total, 5)) * 100)
            capped_weekly_pct = min(weekly_percentage, 100)

            self.draw_circular_progress(weekly_canvas, capped_weekly_pct, lambda: self.reset_child_tasks_for_new_week(child_state))
            weekly_percent_lbl.config(text=f"{capped_weekly_pct}% (Weekly)", fg="#2980b9")

            # Save live current snapshot to history
            self.archive_child_weekly_stats(child_state, get_current_week_key())

        child_state["update_progress"] = update_progress

        # Draw initial empty circular progress bar
        self.draw_circular_progress(weekly_canvas, 0, lambda: self.reset_child_tasks_for_new_week(child_state))

        # Mission Management Logic
        def toggle_task(task_data):
            self.check_and_auto_reset_week()
            task_data["completed"] = not task_data["completed"]
            cv = task_data["canvas"]
            if task_data["completed"]:
                cv.itemconfig(task_data["oval_id"], fill="#2ecc71")
                cv.itemconfig(task_data["text_id"], text=f"✅ {task_data['name']}", fill="white")
            else:
                cv.itemconfig(task_data["oval_id"], fill="#f1f5f9")
                cv.itemconfig(task_data["text_id"], text=f"📌 {task_data['name']}", fill="#334155")
            update_progress()

        def edit_task_name(task_data):
            new_name = simpledialog.askstring("Edit Mission", "Update mission name:", initialvalue=task_data["name"])
            if new_name and new_name.strip():
                task_data["name"] = new_name.strip()
                cv = task_data["canvas"]
                icon = "✅" if task_data["completed"] else "📌"
                cv.itemconfig(task_data["text_id"], text=f"{icon} {task_data['name']}")

        def remove_task(task_data, row_widget):
            row_widget.destroy()
            if task_data in child_state["tasks"]:
                child_state["tasks"].remove(task_data)
            update_progress()

        def add_custom_task(event=None):
            self.check_and_auto_reset_week()
            t_text = task_entry.get().strip()
            if not t_text:
                return

            task_row = tk.Frame(tasks_vertical_container, bg="white")
            task_row.pack(anchor="w", pady=3)

            task_data = {"name": t_text, "completed": False, "canvas": None, "oval_id": None, "text_id": None}

            task_cv = tk.Canvas(task_row, width=150, height=30, bg="white", highlightthickness=0, cursor="hand2")
            task_cv.pack(side="left", padx=(0, 5))

            oval_id, text_id = create_oval_button(
                task_cv, 2, 2, 148, 28,
                bg="#f1f5f9",
                text=f"📌 {t_text}",
                fg="#334155",
                command=lambda td=task_data: toggle_task(td),
                double_click_command=lambda td=task_data: edit_task_name(td)
            )

            task_data["canvas"] = task_cv
            task_data["oval_id"] = oval_id
            task_data["text_id"] = text_id

            del_btn = tk.Button(
                task_row, text="✕", font=("Segoe UI", 8, "bold"), bg="#edf2f7", fg="#e53e3e",
                relief="flat", command=lambda td=task_data, tr=task_row: remove_task(td, tr), cursor="hand2"
            )
            del_btn.pack(side="left")

            child_state["tasks"].append(task_data)
            task_entry.delete(0, tk.END)
            update_progress()

        task_entry.bind("<Return>", add_custom_task)

        add_btn_cv = tk.Canvas(task_input_frame, width=28, height=28, bg="white", highlightthickness=0, cursor="hand2")
        add_btn_cv.pack(side="left")

        create_oval_button(
            add_btn_cv, 2, 2, 26, 26, bg="#e0f2f1", text="➕", fg="#004d40",
            font=("Segoe UI", 9, "bold"), command=add_custom_task
        )

        self.child_entry.delete(0, tk.END)

    # --- 2ND INTERFACE: MONTHLY REPORT VIEW WITH SCROLLBAR ---
    def build_report_interface(self):
        # Header for Monthly Report
        top_bar = tk.Frame(self.report_view, bg="#8e44ad", pady=15)
        top_bar.pack(fill="x")

        # Back Button to return to Daily Panel
        back_btn = tk.Button(
            top_bar,
            text="⬅️ Back to Daily Tasks",
            bg="#ffffff",
            fg="#8e44ad",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            command=self.show_daily_view,
            padx=12,
            cursor="hand2"
        )
        back_btn.pack(side="left", padx=20)

        title_lbl = tk.Label(top_bar, text="📈 Monthly & Weekly Progress Analytics", font=("Segoe UI", 14, "bold"), bg="#8e44ad", fg="white")
        title_lbl.pack(side="left", padx=10)

        # Scrollable Container for Monthly Report
        report_scroll_container = tk.Frame(self.report_view, bg="#f4f6f7")
        report_scroll_container.pack(fill="both", expand=True, pady=10)

        report_canvas = tk.Canvas(report_scroll_container, bg="#f4f6f7", bd=0, highlightthickness=0)
        report_scrollbar = tk.Scrollbar(report_scroll_container, orient="vertical", command=report_canvas.yview, bg="#f4f6f7")
        
        self.report_content = tk.Frame(report_canvas, bg="#f4f6f7", padx=20, pady=20)

        self.report_content.bind(
            "<Configure>",
            lambda e: report_canvas.configure(scrollregion=report_canvas.bbox("all"))
        )

        report_canvas.create_window((0, 0), window=self.report_content, anchor="nw")
        report_canvas.configure(yscrollcommand=report_scrollbar.set)

        report_canvas.pack(side="left", fill="both", expand=True)
        report_scrollbar.pack(side="right", fill="y")

    def show_report_view(self):
        self.daily_view.pack_forget()
        self.report_view.pack(fill="both", expand=True)
        self.refresh_report_data()

    def show_daily_view(self):
        self.report_view.pack_forget()
        self.daily_view.pack(fill="both", expand=True)

    def refresh_report_data(self):
        # Clear existing widgets in report panel
        for widget in self.report_content.winfo_children():
            widget.destroy()

        if not self.registered_children and not history_data:
            empty_lbl = tk.Label(self.report_content, text="No data available yet. Register profiles and complete tasks to build monthly reports!", font=("Segoe UI", 11), bg="#f4f6f7", fg="#7f8c8d")
            empty_lbl.pack(pady=40)
            return

        # Render report card for each child
        for child in self.registered_children:
            c_name = child["name"]
            card = tk.Frame(self.report_content, bg="white", bd=1, relief="ridge", pady=15, padx=15)
            card.pack(fill="x", pady=10, expand=True)

            # Child Header
            header_frame = tk.Frame(card, bg="white")
            header_frame.pack(fill="x", pady=(0, 10))

            tk.Label(header_frame, text=f"⭐ {c_name}", font=("Segoe UI", 13, "bold"), bg="white", fg="#2c3e50").pack(side="left")

            # Calculate Monthly Aggregates
            c_weeks = history_data.get(c_name, {}).get("weeks", {})
            total_completed_month = sum(data["completed"] for data in c_weeks.values())
            total_possible_month = sum(data["total"] for data in c_weeks.values())
            monthly_pct = int((total_completed_month / total_possible_month * 100)) if total_possible_month > 0 else 0

            # Monthly Progress Bar (Light Bright Green)
            monthly_frame = tk.Frame(card, bg="#f8f9fa", pady=10, padx=10, relief="groove", bd=1)
            monthly_frame.pack(fill="x", pady=5)

            tk.Label(monthly_frame, text="Overall Monthly Performance:", font=("Segoe UI", 10, "bold"), bg="#f8f9fa", fg="#8e44ad").pack(anchor="w")

            m_bar = ttk.Progressbar(monthly_frame, orient="horizontal", mode="determinate", style="Monthly.Horizontal.TProgressbar")
            m_bar.pack(fill="x", pady=5)
            m_bar['value'] = monthly_pct

            tk.Label(monthly_frame, text=f"{monthly_pct}% Completion ({total_completed_month} tasks finished)", font=("Segoe UI", 9, "bold"), bg="#f8f9fa", fg="#2c3e50").pack(anchor="w")

            # Breakdown Table of Recent Weeks
            if c_weeks:
                tk.Label(card, text="Weekly Breakdown History:", font=("Segoe UI", 9, "bold"), bg="white", fg="#34495e").pack(anchor="w", pady=(10, 5))
                table_frame = tk.Frame(card, bg="white")
                table_frame.pack(anchor="w", fill="x")

                for week_code, w_data in sorted(c_weeks.items(), reverse=True)[:4]:  # Show last 4 weeks
                    comp = w_data["completed"]
                    tot = w_data["total"]
                    pct = int((comp / tot * 100)) if tot > 0 else 0

                    w_row = tk.Frame(table_frame, bg="#ffffff")
                    w_row.pack(anchor="w", pady=2)

                    tk.Label(w_row, text=f"• Week {week_code}:", font=("Segoe UI", 9, "bold"), bg="white", fg="#2980b9", width=14, anchor="w").pack(side="left")
                    tk.Label(w_row, text=f"{pct}% ({comp}/{tot} missions)", font=("Segoe UI", 9), bg="white", fg="#2c3e50").pack(side="left")


# --- RUN APPLICATION ---
if __name__ == "__main__":
    root = tk.Tk()
    app = HeroTrackApp(root)
    root.mainloop()