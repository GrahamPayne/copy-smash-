import customtkinter as ctk
import pyautogui
import pygetwindow as gw
import time
import threading
import os
import random

# Disable pyautogui's built-in pause to allow faster typing speeds
pyautogui.PAUSE = 0

class AutoTyper:
    def __init__(self, root):
        self.root = root
        self.root.title("Copy Smash")
        self.root.geometry("550x620")

        # Set custom keyboard icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), 'keyboard_icon.ico')
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except:
            pass

        # Set appearance mode and color theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")

        # Main container with padding
        main_frame = ctk.CTkFrame(root, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title label
        title_label = ctk.CTkLabel(
            main_frame,
            text="Copy Smash",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=(0, 10))

        # Subtitle
        subtitle_label = ctk.CTkLabel(
            main_frame,
            text="Paste text below and let it type for you",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        subtitle_label.pack(pady=(0, 20))

        # Text input area
        text_label = ctk.CTkLabel(
            main_frame,
            text="Text to Type:",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        text_label.pack(fill="x", pady=(0, 5))

        self.text_area = ctk.CTkTextbox(
            main_frame,
            height=150,
            font=ctk.CTkFont(size=12),
            corner_radius=10
        )
        self.text_area.pack(fill="both", expand=True, pady=(0, 5))

        # Character counter and time estimate
        self.counter_label = ctk.CTkLabel(
            main_frame,
            text="0 characters | Est. time: 0.0s",
            font=ctk.CTkFont(size=11),
            text_color="gray",
            anchor="e"
        )
        self.counter_label.pack(fill="x", pady=(0, 15))

        # Bind text area changes to update counter
        self.text_area.bind("<KeyRelease>", lambda e: self.update_counter())
        self.text_area.bind("<<Modified>>", lambda e: self.update_counter())

        # Settings frame
        settings_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        settings_frame.pack(fill="x", pady=(0, 20))

        # Delay setting
        delay_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        delay_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))

        delay_label = ctk.CTkLabel(
            delay_frame,
            text="Delay (seconds):",
            font=ctk.CTkFont(size=12)
        )
        delay_label.pack(anchor="w", pady=(0, 5))

        self.delay_var = ctk.StringVar(value="3")
        self.delay_entry = ctk.CTkEntry(
            delay_frame,
            textvariable=self.delay_var,
            width=100,
            height=35,
            font=ctk.CTkFont(size=13)
        )
        self.delay_entry.pack(anchor="w")

        # Speed setting
        speed_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        speed_frame.pack(side="left", fill="x", expand=True, padx=(10, 0))

        speed_label = ctk.CTkLabel(
            speed_frame,
            text="Speed (WPM):",
            font=ctk.CTkFont(size=12)
        )
        speed_label.pack(anchor="w", pady=(0, 5))

        self.wpm_var = ctk.StringVar(value="60")
        self.speed_entry = ctk.CTkEntry(
            speed_frame,
            textvariable=self.wpm_var,
            width=100,
            height=35,
            font=ctk.CTkFont(size=13)
        )
        self.speed_entry.pack(anchor="w")

        # Bind speed changes to update counter
        self.wpm_var.trace_add("write", lambda *args: self.update_counter())

        # Humanizer toggle
        humanizer_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        humanizer_frame.pack(fill="x", pady=(5, 20))

        self.humanizer_var = ctk.BooleanVar(value=True)
        self.humanizer_switch = ctk.CTkSwitch(
            humanizer_frame,
            text="🤖 Humanizer (Natural typing variations)",
            variable=self.humanizer_var,
            font=ctk.CTkFont(size=13),
            onvalue=True,
            offvalue=False
        )
        self.humanizer_switch.pack(anchor="w")

        # Run button
        self.run_button = ctk.CTkButton(
            main_frame,
            text="▶ Run (Switch Window After Clicking)",
            command=self.start_typing,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            corner_radius=10,
            fg_color="#4CAF50",
            hover_color="#45a049",
            text_color="white"
        )
        self.run_button.pack(fill="x", pady=(0, 10))

        # Control buttons frame (pause and stop)
        control_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        control_frame.pack(fill="x", pady=(0, 15))

        self.pause_button = ctk.CTkButton(
            control_frame,
            text="⏸ Pause",
            command=self.pause_typing,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=8,
            fg_color="#4CAF50",
            hover_color="#45a049",
            text_color="black",
            text_color_disabled="black",
            state="disabled"
        )
        self.pause_button.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.stop_button = ctk.CTkButton(
            control_frame,
            text="⏹ Stop",
            command=self.stop_typing,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=8,
            fg_color="#4CAF50",
            hover_color="#45a049",
            text_color="black",
            text_color_disabled="black",
            state="disabled"
        )
        self.stop_button.pack(side="left", fill="x", expand=True, padx=(5, 0))

        # Threading control events
        self.pause_event = threading.Event()
        self.pause_event.set()  # Not paused initially
        self.stop_event = threading.Event()

        # Track target window
        self.target_window = None
        self.check_window_focus()

        # Status label
        self.status_label = ctk.CTkLabel(
            main_frame,
            text="Ready",
            font=ctk.CTkFont(size=13),
            text_color="gray"
        )
        self.status_label.pack()

        # Initialize counter
        self.update_counter()

    def check_window_focus(self):
        """Periodically check and remember the last active window that isn't this app"""
        try:
            active = gw.getActiveWindow()
            if active and "Copy Smash" not in active.title:
                self.target_window = active
                # Update status to show target window
                window_name = active.title[:30] + "..." if len(active.title) > 30 else active.title
                self.status_label.configure(text=f"Target: {window_name}", text_color="gray")
        except:
            pass
        # Check every 200ms
        self.root.after(200, self.check_window_focus)

    def update_counter(self):
        """Update character count and estimated typing time"""
        try:
            text = self.text_area.get("1.0", "end-1c")
            char_count = len(text)

            # Calculate estimated time based on WPM
            try:
                wpm = float(self.wpm_var.get())
                if wpm > 0:
                    # Convert WPM to characters per second (assuming average word = 5 chars)
                    chars_per_sec = (wpm * 5) / 60
                    est_time = char_count / chars_per_sec

                    if est_time < 60:
                        time_str = f"{est_time:.1f}s"
                    else:
                        minutes = int(est_time // 60)
                        seconds = int(est_time % 60)
                        time_str = f"{minutes}m {seconds}s"
                else:
                    time_str = "N/A"
            except (ValueError, ZeroDivisionError):
                time_str = "N/A"

            # Update label
            self.counter_label.configure(text=f"{char_count} characters | Est. time: {time_str}")
        except:
            pass

    def start_typing(self):
        """Start the typing process in a separate thread"""
        text = self.text_area.get("1.0", "end-1c").strip()

        if not text:
            self.status_label.configure(text="Error: No text to type!", text_color="#ff6b6b")
            return

        try:
            delay = float(self.delay_var.get())
            wpm = float(self.wpm_var.get())
            # Convert WPM to characters per second (assuming average word = 5 chars)
            chars_per_sec = (wpm * 5) / 60
        except ValueError:
            self.status_label.configure(text="Error: Invalid delay or speed value!", text_color="#ff6b6b")
            return

        # Reset control events
        self.stop_event.clear()
        self.pause_event.set()

        # Update button states
        self.run_button.configure(state="disabled")
        self.pause_button.configure(state="normal", text="⏸ Pause")
        self.stop_button.configure(state="normal")

        # Get humanizer setting
        use_humanizer = self.humanizer_var.get()

        # Run typing in separate thread to avoid freezing GUI
        thread = threading.Thread(target=self.type_text, args=(text, delay, chars_per_sec, use_humanizer))
        thread.daemon = True
        thread.start()

    def pause_typing(self):
        """Toggle pause state of typing"""
        if self.pause_event.is_set():
            # Currently running, so pause
            self.pause_event.clear()
            self.pause_button.configure(
                text="▶ Resume",
                fg_color="#ff6b6b",
                hover_color="#ff5252",
                text_color="#2b2b2b"
            )
            self.status_label.configure(text="Paused", text_color="#ffa500")
        else:
            # Currently paused, so resume
            self.pause_event.set()
            self.pause_button.configure(
                text="⏸ Pause",
                fg_color="#4CAF50",
                hover_color="#45a049",
                text_color="#2b2b2b"
            )
            self.status_label.configure(text="Typing...", text_color="#4CAF50")

    def stop_typing(self):
        """Stop the typing process"""
        self.stop_event.set()
        self.pause_event.set()  # Unpause if paused
        self.stop_button.configure(
            fg_color="#ff6b6b",
            hover_color="#ff5252",
            text_color="#2b2b2b"
        )
        self.status_label.configure(text="Stopped", text_color="#ff6b6b")

    def type_text(self, text, delay, chars_per_sec, use_humanizer):
        """Type the text character by character"""
        # Countdown
        for i in range(int(delay), 0, -1):
            # Check if stopped
            if self.stop_event.is_set():
                self.run_button.configure(state="normal")
                self.pause_button.configure(
                    state="disabled",
                    text="⏸ Pause",
                    fg_color="#4CAF50",
                    hover_color="#45a049",
                    text_color="black"
                )
                self.stop_button.configure(
                    state="disabled",
                    fg_color="#4CAF50",
                    hover_color="#45a049",
                    text_color="black"
                )
                return

            self.status_label.configure(text=f"Starting in {i} seconds...", text_color="#ffa500")
            time.sleep(1)

        # Activate the target window
        if self.target_window:
            try:
                self.target_window.activate()
                time.sleep(0.1)  # Brief pause to ensure window is focused
            except:
                pass

        self.status_label.configure(text="Typing...", text_color="#4CAF50")

        # Calculate delay between characters
        base_char_delay = 1.0 / chars_per_sec if chars_per_sec > 0 else 0.1

        # Type each character
        for char in text:
            # Check if stopped
            if self.stop_event.is_set():
                self.run_button.configure(state="normal")
                self.pause_button.configure(
                    state="disabled",
                    text="⏸ Pause",
                    fg_color="#4CAF50",
                    hover_color="#45a049",
                    text_color="black"
                )
                self.stop_button.configure(
                    state="disabled",
                    fg_color="#4CAF50",
                    hover_color="#45a049",
                    text_color="black"
                )
                return

            # Wait if paused
            self.pause_event.wait()

            # Re-focus target window if it lost focus
            if self.target_window:
                try:
                    active = gw.getActiveWindow()
                    if active and active.title != self.target_window.title:
                        self.target_window.activate()
                        time.sleep(0.05)
                except:
                    pass

            pyautogui.write(char, interval=0)

            # Apply humanizer if enabled
            if use_humanizer:
                if char == ' ' or char == '\n':
                    # Pause between words (150-350ms)
                    char_delay = random.uniform(0.15, 0.35)
                else:
                    # Fast clustered typing within words (50-70% of base delay)
                    variation = random.uniform(0.5, 0.7)
                    char_delay = base_char_delay * variation
            else:
                char_delay = base_char_delay

            time.sleep(char_delay)

        self.status_label.configure(text="Complete!", text_color="#66b3ff")
        self.run_button.configure(state="normal")
        self.pause_button.configure(
            state="disabled",
            text="⏸ Pause",
            fg_color="#4CAF50",
            hover_color="#45a049",
            text_color="black"
        )
        self.stop_button.configure(
            state="disabled",
            fg_color="#4CAF50",
            hover_color="#45a049",
            text_color="black"
        )

def main():
    root = ctk.CTk()
    app = AutoTyper(root)
    root.mainloop()

if __name__ == "__main__":
    main()
