import tkinter as tk
from tkinter import ttk
import time
from threading import Thread
import winsound
import math

class PomodoroTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("Pomodoro Timer")
        self.root.geometry("500x550")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")
        
        # Timer settings (in minutes, converted to seconds when needed)
        self.work_minutes = 25
        self.work_time = self.work_minutes * 60
        self.short_break = self.calculate_short_break()
        self.long_break = self.calculate_long_break()
        
        # State variables
        self.time_left = self.work_time
        self.total_time = self.work_time
        self.is_running = False
        self.is_break = False
        self.pomodoro_count = 0
        self.timer_thread = None
        self.mini_window = None
        self.is_minimized = False
        
        self.setup_ui()
        self.update_display()
        
        # Bind window state change events
        self.root.bind("<Unmap>", self.on_minimize)
        self.root.bind("<Map>", self.on_restore)
    
    def calculate_short_break(self):
        # Short break is 20% of work time (e.g., 25min work = 5min break)
        return int(self.work_minutes * 60 * 0.2)
    
    def calculate_long_break(self):
        # Long break is 60% of work time (e.g., 25min work = 15min break)
        return int(self.work_minutes * 60 * 0.6)
    
    def draw_circle(self):
        # Clear previous arc
        if self.circle_arc:
            self.canvas.delete(self.circle_arc)
        
        # Draw background circle
        self.canvas.delete("bg_circle")
        self.canvas.create_oval(
            20, 20, 180, 180,
            outline="#45475a",
            width=8,
            tags="bg_circle"
        )
        
        # Calculate progress
        if self.total_time > 0:
            progress = self.time_left / self.total_time
        else:
            progress = 1
        
        # Draw progress arc
        extent = -360 * progress  # Negative for clockwise
        color = "#f38ba8" if not self.is_break else "#a6e3a1" if "Short" in self.status_label.cget("text") else "#89b4fa"
        
        self.circle_arc = self.canvas.create_arc(
            20, 20, 180, 180,
            start=90,
            extent=extent,
            outline=color,
            width=8,
            style="arc"
        )
    
    def on_minimize(self, event):
        # Check if the main window is being minimized
        if self.root.state() == 'iconic' and not self.is_minimized:
            self.is_minimized = True
            self.create_mini_window()
    
    def on_restore(self, event):
        # Check if the main window is being restored
        if self.root.state() == 'normal' and self.is_minimized:
            self.is_minimized = False
            self.destroy_mini_window()
    
    def create_mini_window(self):
        if self.mini_window is None or not self.mini_window.winfo_exists():
            self.mini_window = tk.Toplevel(self.root)
            self.mini_window.title("Pomodoro")
            self.mini_window.geometry("150x80")
            self.mini_window.resizable(False, False)
            self.mini_window.attributes("-topmost", True)
            self.mini_window.configure(bg="#1e1e2e")
            
            # Position in top-right corner
            screen_width = self.mini_window.winfo_screenwidth()
            self.mini_window.geometry(f"+{screen_width - 170}+20")
            
            # Mini status
            self.mini_status = tk.Label(
                self.mini_window,
                text="Work" if not self.is_break else "Break",
                font=("Segoe UI", 10, "bold"),
                fg="#f38ba8" if not self.is_break else "#a6e3a1",
                bg="#1e1e2e"
            )
            self.mini_status.pack(pady=5)
            
            # Mini timer
            self.mini_time = tk.Label(
                self.mini_window,
                text="25:00",
                font=("Segoe UI", 24, "bold"),
                bg="#1e1e2e",
                fg="#cdd6f4"
            )
            self.mini_time.pack()
            
            # Click to restore
            restore_label = tk.Label(
                self.mini_window,
                text="(click to restore)",
                font=("Segoe UI", 7),
                fg="#a6adc8",
                bg="#1e1e2e",
                cursor="hand2"
            )
            restore_label.pack()
            restore_label.bind("<Button-1>", lambda e: self.restore_main_window())
            self.mini_time.bind("<Button-1>", lambda e: self.restore_main_window())
            self.mini_status.bind("<Button-1>", lambda e: self.restore_main_window())
            
            # Update mini window immediately
            self.update_mini_window()
    
    def destroy_mini_window(self):
        if self.mini_window and self.mini_window.winfo_exists():
            self.mini_window.destroy()
            self.mini_window = None
    
    def restore_main_window(self):
        self.root.deiconify()
        self.root.state('normal')
        self.is_minimized = False
        self.destroy_mini_window()
    
    def update_mini_window(self):
        if self.mini_window and self.mini_window.winfo_exists():
            minutes = self.time_left // 60
            seconds = self.time_left % 60
            self.mini_time.config(text=f"{minutes:02d}:{seconds:02d}")
            
            status_text = "Work" if not self.is_break else "Break"
            color = "#f38ba8" if not self.is_break else "#a6e3a1"
            self.mini_status.config(text=status_text, fg=color)
    
    def setup_ui(self):
        # Title
        title_label = tk.Label(
            self.root, 
            text="🍅 Pomodoro Timer", 
            font=("Segoe UI", 22, "bold"),
            pady=15,
            bg="#1e1e2e",
            fg="#cdd6f4"
        )
        title_label.pack()
        
        # Canvas for circular progress
        self.canvas = tk.Canvas(
            self.root,
            width=200,
            height=200,
            bg="#1e1e2e",
            highlightthickness=0
        )
        self.canvas.pack(pady=5)
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Work Session",
            font=("Segoe UI", 13),
            fg="#f38ba8",
            bg="#1e1e2e"
        )
        self.status_label.pack()
        
        # Create circle and text on canvas
        self.circle_arc = None
        self.time_text = self.canvas.create_text(
            100, 100,
            text="25:00",
            font=("Segoe UI", 38, "bold"),
            fill="#cdd6f4"
        )
        self.draw_circle()
        
        # Button frame
        button_frame = tk.Frame(self.root, bg="#1e1e2e")
        button_frame.pack(pady=15)
        
        # Start/Pause button
        self.start_button = tk.Button(
            button_frame,
            text="Start",
            command=self.toggle_timer,
            font=("Segoe UI", 11, "bold"),
            width=10,
            height=1,
            bg="#a6e3a1",
            fg="#1e1e2e",
            activebackground="#94d890",
            activeforeground="#1e1e2e",
            bd=0,
            cursor="hand2",
            relief="flat"
        )
        self.start_button.grid(row=0, column=0, padx=5)
        
        # Reset button
        self.reset_button = tk.Button(
            button_frame,
            text="Reset",
            command=self.reset_timer,
            font=("Segoe UI", 11, "bold"),
            width=10,
            height=1,
            bg="#89b4fa",
            fg="#1e1e2e",
            activebackground="#74a4e8",
            activeforeground="#1e1e2e",
            bd=0,
            cursor="hand2",
            relief="flat"
        )
        self.reset_button.grid(row=0, column=1, padx=5)
        
        # Skip button
        self.skip_button = tk.Button(
            button_frame,
            text="Skip",
            command=self.skip_session,
            font=("Segoe UI", 11, "bold"),
            width=10,
            height=1,
            bg="#fab387",
            fg="#1e1e2e",
            activebackground="#f5a872",
            activeforeground="#1e1e2e",
            bd=0,
            cursor="hand2",
            relief="flat"
        )
        self.skip_button.grid(row=0, column=2, padx=5)
        
        # Pomodoro count
        self.count_label = tk.Label(
            self.root,
            text="Pomodoros: 0",
            font=("Segoe UI", 11),
            bg="#1e1e2e",
            fg="#cdd6f4"
        )
        self.count_label.pack(pady=8)
        
        # Settings frame
        settings_frame = tk.LabelFrame(
            self.root,
            text="Session Settings",
            font=("Segoe UI", 10, "bold"),
            pady=10,
            padx=20,
            bg="#313244",
            fg="#cdd6f4",
            bd=0,
            relief="flat"
        )
        settings_frame.pack(pady=10, padx=20, fill="x")
        
        # Work duration setting
        work_frame = tk.Frame(settings_frame, bg="#313244")
        work_frame.pack(pady=5)
        
        tk.Label(
            work_frame,
            text="Work Duration (min):",
            font=("Segoe UI", 10),
            bg="#313244",
            fg="#cdd6f4"
        ).pack(side="left", padx=5)
        
        self.work_entry = tk.Spinbox(
            work_frame,
            from_=1,
            to=90,
            width=8,
            font=("Segoe UI", 10),
            textvariable=tk.IntVar(value=self.work_minutes),
            bg="#45475a",
            fg="#cdd6f4",
            buttonbackground="#585b70",
            bd=0,
            relief="flat"
        )
        self.work_entry.delete(0, "end")
        self.work_entry.insert(0, str(self.work_minutes))
        self.work_entry.pack(side="left", padx=5)
        
        tk.Button(
            work_frame,
            text="Apply",
            command=self.apply_settings,
            font=("Segoe UI", 9, "bold"),
            bg="#cba6f7",
            fg="#1e1e2e",
            activebackground="#b896e5",
            activeforeground="#1e1e2e",
            width=8,
            bd=0,
            cursor="hand2",
            relief="flat"
        ).pack(side="left", padx=5)
        
        # Break info label
        self.break_info_label = tk.Label(
            settings_frame,
            text=f"Short break: {int(self.short_break/60)}min | Long break: {int(self.long_break/60)}min",
            font=("Segoe UI", 9),
            fg="#a6adc8",
            bg="#313244"
        )
        self.break_info_label.pack(pady=5)
        
        # Button frame
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)
        
        # Start/Pause button
        self.start_button = tk.Button(
            button_frame,
            text="Start",
            command=self.toggle_timer,
            font=("Arial", 12),
            width=10,
            bg="#4CAF50",
            fg="white"
        )
        self.start_button.grid(row=0, column=0, padx=5)
        
        # Reset button
        self.reset_button = tk.Button(
            button_frame,
            text="Reset",
            command=self.reset_timer,
            font=("Arial", 12),
            width=10,
            bg="#2196F3",
            fg="white"
        )
        self.reset_button.grid(row=0, column=1, padx=5)
        
        # Skip button
        self.skip_button = tk.Button(
            button_frame,
            text="Skip",
            command=self.skip_session,
            font=("Arial", 12),
            width=10,
            bg="#FF9800",
            fg="white"
        )
        self.skip_button.grid(row=0, column=2, padx=5)
    
    def toggle_timer(self):
        if self.is_running:
            self.pause_timer()
        else:
            self.start_timer()
    
    def start_timer(self):
        self.is_running = True
        self.start_button.config(text="Pause", bg="#f38ba8", activebackground="#e87a94")
        if self.timer_thread is None or not self.timer_thread.is_alive():
            self.timer_thread = Thread(target=self.run_timer, daemon=True)
            self.timer_thread.start()
    
    def pause_timer(self):
        self.is_running = False
        self.start_button.config(text="Start", bg="#a6e3a1", activebackground="#94d890")
    
    def reset_timer(self):
        self.is_running = False
        self.is_break = False
        self.time_left = self.work_time
        self.total_time = self.work_time
        self.start_button.config(text="Start", bg="#a6e3a1", activebackground="#94d890")
        self.status_label.config(text="Work Session", fg="#f38ba8")
        self.update_display()
    
    def apply_settings(self):
        try:
            new_work_time = int(self.work_entry.get())
            if new_work_time < 1 or new_work_time > 90:
                return
            
            self.work_minutes = new_work_time
            self.work_time = self.work_minutes * 60
            self.short_break = self.calculate_short_break()
            self.long_break = self.calculate_long_break()
            
            # Update break info display
            self.break_info_label.config(
                text=f"Short break: {int(self.short_break/60)}min | Long break: {int(self.long_break/60)}min"
            )
            
            # Reset timer if not running
            if not self.is_running:
                self.reset_timer()
        except ValueError:
            pass
    
    def skip_session(self):
        self.is_running = False
        self.start_next_session()
        self.start_button.config(text="Start", bg="#a6e3a1", activebackground="#94d890")
    
    def run_timer(self):
        while self.time_left > 0 and self.is_running:
            time.sleep(1)
            if self.is_running:
                self.time_left -= 1
                self.update_display()
        
        if self.time_left == 0:
            self.timer_finished()
    
    def timer_finished(self):
        self.play_notification()
        if not self.is_break:
            self.pomodoro_count += 1
            self.count_label.config(text=f"Pomodoros: {self.pomodoro_count}")
        
        self.start_next_session()
        self.is_running = False
        self.start_button.config(text="Start", bg="#a6e3a1", activebackground="#94d890")
    
    def start_next_session(self):
        if not self.is_break:
            # Finished work, start break
            if self.pomodoro_count % 4 == 0 and self.pomodoro_count > 0:
                self.time_left = self.long_break
                self.total_time = self.long_break
                self.status_label.config(text="Long Break", fg="#89b4fa")
            else:
                self.time_left = self.short_break
                self.total_time = self.short_break
                self.status_label.config(text="Short Break", fg="#a6e3a1")
            self.is_break = True
        else:
            # Finished break, start work
            self.time_left = self.work_time
            self.total_time = self.work_time
            self.status_label.config(text="Work Session", fg="#f38ba8")
            self.is_break = False
        
        self.update_display()
    
    def update_display(self):
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        time_str = f"{minutes:02d}:{seconds:02d}"
        
        # Update canvas text
        self.canvas.itemconfig(self.time_text, text=time_str)
        
        # Update circular progress
        self.draw_circle()
        
        # Update mini window if it exists
        if self.is_minimized:
            self.update_mini_window()
    
    def play_notification(self):
        # Play Windows system beep
        try:
            winsound.Beep(1000, 500)  # 1000 Hz for 500ms
        except:
            pass

def main():
    root = tk.Tk()
    app = PomodoroTimer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
