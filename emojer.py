"""
Emojer - Always-on-top emoji suggestion widget for Windows
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import queue
import json
import os
from datetime import datetime
import pyperclip
from pynput import keyboard
from emoji_mapper import EmojiMapper
import re

class EmojerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Emojer")
        self.root.geometry("350x180")
        
        # Make window always on top
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.95)  # Slight transparency
        
        # Position window in top-right corner
        self.position_window()
        
        # Load settings
        self.settings_file = "settings.json"
        self.load_settings()
        
        # Initialize components
        self.emoji_mapper = EmojiMapper()
        self.text_buffer = []
        self.last_update = datetime.now()
        self.suggestion_queue = queue.Queue()
        
        # UI state
        self.is_minimized = False
        self.is_monitoring = True
        
        # Setup UI
        self.setup_ui()
        
        # Start keyboard monitoring
        self.start_monitoring()
        
        # Start suggestion update thread
        self.update_suggestions_periodically()
        
    def load_settings(self):
        """Load settings from file or create defaults"""
        default_settings = {
            "word_count": 10,
            "analyze_mode": "words",  # "words" or "sentence"
            "position_x": None,
            "position_y": None,
            "theme": "light",
            "auto_copy": False,
            "suggestion_count": 5
        }
        
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    self.settings = json.load(f)
                    # Add any missing default settings
                    for key, value in default_settings.items():
                        if key not in self.settings:
                            self.settings[key] = value
            except:
                self.settings = default_settings
        else:
            self.settings = default_settings
            self.save_settings()
    
    def save_settings(self):
        """Save current settings to file"""
        with open(self.settings_file, 'w') as f:
            json.dump(self.settings, f, indent=2)
    
    def position_window(self):
        """Position window based on settings or default to top-right"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        if self.settings.get("position_x") and self.settings.get("position_y"):
            x = self.settings["position_x"]
            y = self.settings["position_y"]
        else:
            x = screen_width - 360
            y = 10
        
        self.root.geometry(f"+{x}+{y}")
    
    def setup_ui(self):
        """Setup the user interface"""
        # Set theme colors
        if self.settings["theme"] == "dark":
            bg_color = "#2b2b2b"
            fg_color = "#ffffff"
            button_bg = "#404040"
            entry_bg = "#1e1e1e"
        else:
            bg_color = "#f0f0f0"
            fg_color = "#000000"
            button_bg = "#ffffff"
            entry_bg = "#ffffff"
        
        self.root.configure(bg=bg_color)
        
        # Header frame with title and controls
        header_frame = tk.Frame(self.root, bg=bg_color)
        header_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Title
        title_label = tk.Label(header_frame, text="🎯 Emojer", font=("Arial", 12, "bold"),
                              bg=bg_color, fg=fg_color)
        title_label.pack(side=tk.LEFT)
        
        # Control buttons
        settings_btn = tk.Button(header_frame, text="⚙️", command=self.open_settings,
                               bg=button_bg, fg=fg_color, relief=tk.FLAT, width=3)
        settings_btn.pack(side=tk.RIGHT, padx=2)
        
        toggle_btn = tk.Button(header_frame, text="⏸️" if self.is_monitoring else "▶️",
                             command=self.toggle_monitoring,
                             bg=button_bg, fg=fg_color, relief=tk.FLAT, width=3)
        toggle_btn.pack(side=tk.RIGHT, padx=2)
        self.toggle_button = toggle_btn
        
        minimize_btn = tk.Button(header_frame, text="➖", command=self.toggle_minimize,
                               bg=button_bg, fg=fg_color, relief=tk.FLAT, width=3)
        minimize_btn.pack(side=tk.RIGHT, padx=2)
        
        # Status label
        self.status_label = tk.Label(self.root, text="Monitoring your typing...",
                                    font=("Arial", 9), bg=bg_color, fg=fg_color)
        self.status_label.pack(fill=tk.X, padx=5)
        
        # Emoji suggestions frame
        self.suggestions_frame = tk.Frame(self.root, bg=bg_color)
        self.suggestions_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create emoji buttons (initially hidden)
        self.emoji_buttons = []
        for i in range(self.settings["suggestion_count"]):
            btn = tk.Button(self.suggestions_frame, text="", font=("Arial", 20),
                          bg=button_bg, fg=fg_color, relief=tk.FLAT,
                          width=3, height=1, command=lambda idx=i: self.copy_emoji(idx))
            btn.grid(row=i//5, column=i%5, padx=2, pady=2)
            self.emoji_buttons.append(btn)
            btn.grid_remove()  # Hide initially
        
        # No suggestions label
        self.no_suggestions_label = tk.Label(self.suggestions_frame,
                                            text="Start typing to see emoji suggestions!",
                                            font=("Arial", 10), bg=bg_color, fg=fg_color)
        self.no_suggestions_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Current text preview (for debugging/transparency)
        self.text_preview = tk.Label(self.root, text="", font=("Arial", 8),
                                    bg=bg_color, fg=fg_color, wraplength=340)
        self.text_preview.pack(fill=tk.X, padx=5, pady=2)
        
        # Make window draggable
        self.root.bind('<Button-1>', self.start_drag)
        self.root.bind('<B1-Motion>', self.on_drag)
        self.root.bind('<ButtonRelease-1>', self.stop_drag)
        
    def start_drag(self, event):
        """Start window drag"""
        self.drag_start_x = event.x
        self.drag_start_y = event.y
    
    def on_drag(self, event):
        """Handle window dragging"""
        x = self.root.winfo_x() + (event.x - self.drag_start_x)
        y = self.root.winfo_y() + (event.y - self.drag_start_y)
        self.root.geometry(f"+{x}+{y}")
    
    def stop_drag(self, event):
        """Stop window drag and save position"""
        self.settings["position_x"] = self.root.winfo_x()
        self.settings["position_y"] = self.root.winfo_y()
        self.save_settings()
    
    def toggle_minimize(self):
        """Toggle between minimized and normal view"""
        if self.is_minimized:
            self.root.geometry("350x180")
            self.suggestions_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.text_preview.pack(fill=tk.X, padx=5, pady=2)
            self.status_label.pack(fill=tk.X, padx=5)
        else:
            self.root.geometry("350x40")
            self.suggestions_frame.pack_forget()
            self.text_preview.pack_forget()
            self.status_label.pack_forget()
        
        self.is_minimized = not self.is_minimized
    
    def toggle_monitoring(self):
        """Toggle keyboard monitoring on/off"""
        self.is_monitoring = not self.is_monitoring
        self.toggle_button.config(text="⏸️" if self.is_monitoring else "▶️")
        self.status_label.config(text="Monitoring your typing..." if self.is_monitoring else "Monitoring paused")
    
    def start_monitoring(self):
        """Start keyboard monitoring in a separate thread"""
        def on_press(key):
            if not self.is_monitoring:
                return
            
            try:
                # Handle regular characters
                if hasattr(key, 'char') and key.char:
                    self.text_buffer.append(key.char)
                    self.last_update = datetime.now()
            except AttributeError:
                # Handle special keys
                if key == keyboard.Key.space:
                    self.text_buffer.append(' ')
                    self.last_update = datetime.now()
                elif key == keyboard.Key.backspace and self.text_buffer:
                    self.text_buffer.pop()
                    self.last_update = datetime.now()
                elif key == keyboard.Key.enter:
                    self.text_buffer.append('\n')
                    self.last_update = datetime.now()
        
        # Start keyboard listener
        listener = keyboard.Listener(on_press=on_press)
        listener_thread = threading.Thread(target=listener.start, daemon=True)
        listener_thread.start()
    
    def update_suggestions_periodically(self):
        """Periodically update emoji suggestions based on text buffer"""
        def update_loop():
            while True:
                try:
                    # Wait a bit before processing
                    threading.Event().wait(0.5)
                    
                    if not self.is_monitoring or not self.text_buffer:
                        continue
                    
                    # Get recent text based on settings
                    if self.settings["analyze_mode"] == "sentence":
                        # Get last sentence
                        text = ''.join(self.text_buffer)
                        sentences = re.split(r'[.!?\n]', text)
                        recent_text = sentences[-1] if sentences else text
                    else:
                        # Get last N words
                        text = ''.join(self.text_buffer)
                        words = text.split()
                        recent_words = words[-self.settings["word_count"]:]
                        recent_text = ' '.join(recent_words)
                    
                    if recent_text.strip():
                        # Get emoji suggestions
                        suggestions = self.emoji_mapper.analyze_text(
                            recent_text,
                            self.settings["suggestion_count"]
                        )
                        
                        # Update UI in main thread
                        self.root.after(0, self.display_suggestions, suggestions, recent_text)
                    
                    # Clean old buffer entries (keep last 500 chars)
                    if len(self.text_buffer) > 500:
                        self.text_buffer = self.text_buffer[-300:]
                        
                except Exception as e:
                    print(f"Error updating suggestions: {e}")
        
        update_thread = threading.Thread(target=update_loop, daemon=True)
        update_thread.start()
    
    def display_suggestions(self, suggestions, text):
        """Display emoji suggestions in the UI"""
        # Update text preview
        display_text = text[:50] + "..." if len(text) > 50 else text
        self.text_preview.config(text=f"Analyzing: {display_text}")
        
        # Store current suggestions for copying
        self.current_suggestions = suggestions
        
        if suggestions:
            self.no_suggestions_label.place_forget()
            
            # Show and update emoji buttons
            for i, btn in enumerate(self.emoji_buttons):
                if i < len(suggestions):
                    emoji, confidence = suggestions[i]
                    # Show confidence as a percentage in tooltip
                    btn.config(text=emoji)
                    btn.grid()
                    
                    # Create tooltip showing confidence
                    self.create_tooltip(btn, f"Confidence: {confidence*100:.0f}%")
                else:
                    btn.grid_remove()
        else:
            # Hide all buttons and show no suggestions message
            for btn in self.emoji_buttons:
                btn.grid_remove()
            self.no_suggestions_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    
    def create_tooltip(self, widget, text):
        """Create a tooltip for a widget"""
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = tk.Label(tooltip, text=text, background="#ffffe0", 
                           relief=tk.SOLID, borderwidth=1, font=("Arial", 9))
            label.pack()
            widget.tooltip = tooltip
        
        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
    
    def copy_emoji(self, index):
        """Copy emoji to clipboard"""
        if hasattr(self, 'current_suggestions') and index < len(self.current_suggestions):
            emoji = self.current_suggestions[index][0]
            pyperclip.copy(emoji)
            
            # Show confirmation
            self.status_label.config(text=f"Copied {emoji} to clipboard!")
            self.root.after(2000, lambda: self.status_label.config(
                text="Monitoring your typing..." if self.is_monitoring else "Monitoring paused"
            ))
            
            # If auto-copy is enabled, also simulate paste
            if self.settings["auto_copy"]:
                # Note: Auto-paste functionality would require additional permissions
                pass
    
    def open_settings(self):
        """Open settings window"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Emojer Settings")
        settings_window.geometry("400x350")
        settings_window.attributes('-topmost', True)
        
        # Settings frame
        frame = tk.Frame(settings_window, padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Word count setting
        tk.Label(frame, text="Number of words to analyze:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        word_count_var = tk.IntVar(value=self.settings["word_count"])
        word_count_spinbox = tk.Spinbox(frame, from_=1, to=50, textvariable=word_count_var, width=10)
        word_count_spinbox.grid(row=0, column=1, pady=5)
        
        # Analyze mode
        tk.Label(frame, text="Analysis mode:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        mode_var = tk.StringVar(value=self.settings["analyze_mode"])
        mode_frame = tk.Frame(frame)
        mode_frame.grid(row=1, column=1, pady=5)
        tk.Radiobutton(mode_frame, text="Words", variable=mode_var, value="words").pack(side=tk.LEFT)
        tk.Radiobutton(mode_frame, text="Sentence", variable=mode_var, value="sentence").pack(side=tk.LEFT)
        
        # Suggestion count
        tk.Label(frame, text="Number of suggestions:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        suggestion_var = tk.IntVar(value=self.settings["suggestion_count"])
        suggestion_spinbox = tk.Spinbox(frame, from_=1, to=10, textvariable=suggestion_var, width=10)
        suggestion_spinbox.grid(row=2, column=1, pady=5)
        
        # Theme
        tk.Label(frame, text="Theme:", font=("Arial", 10)).grid(row=3, column=0, sticky=tk.W, pady=5)
        theme_var = tk.StringVar(value=self.settings["theme"])
        theme_frame = tk.Frame(frame)
        theme_frame.grid(row=3, column=1, pady=5)
        tk.Radiobutton(theme_frame, text="Light", variable=theme_var, value="light").pack(side=tk.LEFT)
        tk.Radiobutton(theme_frame, text="Dark", variable=theme_var, value="dark").pack(side=tk.LEFT)
        
        # Auto-copy
        tk.Label(frame, text="Auto-copy to clipboard:", font=("Arial", 10)).grid(row=4, column=0, sticky=tk.W, pady=5)
        auto_copy_var = tk.BooleanVar(value=self.settings["auto_copy"])
        tk.Checkbutton(frame, variable=auto_copy_var).grid(row=4, column=1, pady=5)
        
        # Info text
        info_text = """
        Tips:
        • Click on any emoji to copy it to clipboard
        • Drag the window to reposition it
        • Use the minimize button to shrink the widget
        • Pause monitoring when not needed to save resources
        """
        tk.Label(frame, text=info_text, font=("Arial", 9), justify=tk.LEFT, fg="gray").grid(row=5, column=0, columnspan=2, pady=10)
        
        # Save button
        def save_settings():
            self.settings["word_count"] = word_count_var.get()
            self.settings["analyze_mode"] = mode_var.get()
            self.settings["suggestion_count"] = suggestion_var.get()
            self.settings["theme"] = theme_var.get()
            self.settings["auto_copy"] = auto_copy_var.get()
            self.save_settings()
            
            # Recreate emoji buttons if count changed
            if self.settings["suggestion_count"] != len(self.emoji_buttons):
                for btn in self.emoji_buttons:
                    btn.destroy()
                self.emoji_buttons = []
                
                # Get current theme colors
                if self.settings["theme"] == "dark":
                    button_bg = "#404040"
                    fg_color = "#ffffff"
                else:
                    button_bg = "#ffffff"
                    fg_color = "#000000"
                
                for i in range(self.settings["suggestion_count"]):
                    btn = tk.Button(self.suggestions_frame, text="", font=("Arial", 20),
                                  bg=button_bg, fg=fg_color, relief=tk.FLAT,
                                  width=3, height=1, command=lambda idx=i: self.copy_emoji(idx))
                    btn.grid(row=i//5, column=i%5, padx=2, pady=2)
                    self.emoji_buttons.append(btn)
                    btn.grid_remove()
            
            # Apply theme if changed
            if theme_var.get() != self.settings.get("theme"):
                messagebox.showinfo("Theme Change", "Please restart the application for theme changes to take full effect.")
            
            settings_window.destroy()
        
        tk.Button(frame, text="Save Settings", command=save_settings, bg="#4CAF50", fg="white", padx=20, pady=5).grid(row=6, column=0, columnspan=2, pady=10)
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = EmojerApp()
    app.run()
