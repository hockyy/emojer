"""
Emojer - Windows-native style emoji suggestion widget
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
from pynput.keyboard import Key, Controller as KeyboardController
from emoji_mapper import EmojiMapper
from text_processor import TextProcessor
import re
import string
import sys

class EmojerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Emojer")
        
        # Use Windows native styling
        self.setup_windows_style()
        
        # Window properties  
        self.root.geometry("450x350")
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.96)
        self.root.resizable(False, False)
        
        # Load settings first
        self.settings_file = "settings.json"
        self.load_settings()
        
        # Position window after settings are loaded
        self.position_window()
        
        # Initialize components
        print("Initializing Emojer...")
        print("Loading emoji database...")
        self.emoji_mapper = EmojiMapper()
        print("Loading spell checker...")
        self.text_processor = TextProcessor()
        
        # Initialize keyboard controller for direct emoji typing
        self.keyboard_controller = KeyboardController()
        
        self.text_buffer = []
        self.last_update = datetime.now()
        
        # UI state
        self.is_minimized = False
        self.is_monitoring = True
        
        # Setup UI
        self.setup_ui()
        
        # Start keyboard monitoring
        self.start_monitoring()
        
        # Start suggestion update thread
        self.update_suggestions_periodically()
        
        print("Emojer ready!")
    
    def setup_windows_style(self):
        """Setup Windows native styling"""
        try:
            # Try to use Windows native theme
            style = ttk.Style()
            style.theme_use('vista')  # Windows Vista/7/8/10 style
            
            # Configure colors for better Windows integration
            self.bg_color = "#f0f0f0"
            self.fg_color = "#000000" 
            self.button_bg = "#e1e1e1"
            self.accent_color = "#0078d4"  # Windows 10 accent blue
            
            self.root.configure(bg=self.bg_color)
            
        except:
            # Fallback to default
            self.bg_color = "#f0f0f0"
            self.fg_color = "#000000"
            self.button_bg = "#ffffff"
            self.accent_color = "#4a90e2"
    
    def load_settings(self):
        """Load settings from file or create defaults"""
        default_settings = {
            "word_count": 10,
            "analyze_mode": "words",  # "words" or "sentence"
            "position_x": None,
            "position_y": None,
            "theme": "light",
            "auto_copy": False,
            "suggestion_count": 6
        }
        
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    self.settings = json.load(f)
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
            x = screen_width - 470  # Account for window size
            y = 20
        
        self.root.geometry(f"+{x}+{y}")
    
    def setup_ui(self):
        """Setup the modern Windows-style UI"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header with Windows-style buttons
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Title with emoji
        title_label = ttk.Label(header_frame, text="🎯 Emojer", 
                               font=("Segoe UI", 11, "bold"))
        title_label.pack(side=tk.LEFT)
        
        # Button frame
        btn_frame = ttk.Frame(header_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        # Windows-style buttons
        self.toggle_button = ttk.Button(btn_frame, text="⏸", width=3,
                                       command=self.toggle_monitoring)
        self.toggle_button.pack(side=tk.RIGHT, padx=2)
        
        settings_btn = ttk.Button(btn_frame, text="⚙", width=3,
                                 command=self.open_settings)
        settings_btn.pack(side=tk.RIGHT, padx=2)
        
        minimize_btn = ttk.Button(btn_frame, text="−", width=3,
                                 command=self.toggle_minimize)
        minimize_btn.pack(side=tk.RIGHT, padx=2)
        
        # Status bar
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.status_label = ttk.Label(status_frame, text="Ready to monitor typing...",
                                     font=("Segoe UI", 9))
        self.status_label.pack(side=tk.LEFT)
        
        # Shortcuts info
        ttk.Label(status_frame, text="F11: Clear", 
                 font=("Segoe UI", 8), foreground="gray").pack(side=tk.RIGHT)
        
        # Analysis info display (moved up)
        analysis_frame = ttk.LabelFrame(main_frame, text="Text Analysis", padding="5")
        analysis_frame.pack(fill=tk.X, pady=(5, 0))
        
        # Raw buffer display
        buffer_frame = ttk.Frame(analysis_frame)
        buffer_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(buffer_frame, text="📝 Raw Buffer:", font=("Segoe UI", 8, "bold")).pack(anchor=tk.W)
        self.buffer_display = ttk.Label(buffer_frame, text="[empty]", 
                                       font=("Consolas", 8),
                                       foreground="#666666",
                                       wraplength=400,
                                       background="#f8f8f8",
                                       relief="sunken",
                                       padding="3")
        self.buffer_display.pack(fill=tk.X)
        
        # Separator
        ttk.Separator(analysis_frame, orient='horizontal').pack(fill=tk.X, pady=5)
        
        # Processed text being analyzed
        processed_frame = ttk.Frame(analysis_frame)
        processed_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(processed_frame, text="🔍 Analyzing:", font=("Segoe UI", 8, "bold")).pack(anchor=tk.W)
        self.analysis_text = ttk.Label(processed_frame, text="Waiting for text...", 
                                      font=("Segoe UI", 9),
                                      foreground="navy",
                                      wraplength=400,
                                      background="#f0f8ff",
                                      relief="sunken",
                                      padding="3")
        self.analysis_text.pack(fill=tk.X)
        
        # Analysis results (sentiment, method used, etc.)
        self.analysis_details = ttk.Label(analysis_frame, text="", 
                                         font=("Segoe UI", 8),
                                         foreground="gray",
                                         wraplength=400)
        self.analysis_details.pack(fill=tk.X, pady=(2, 0))
        
        # Emoji suggestions area (moved below analysis)
        self.setup_emoji_area(main_frame)
        
        # Make window draggable
        self.make_draggable(main_frame)
    
    def setup_emoji_area(self, parent):
        """Setup emoji display area with better emoji rendering"""
        # Create simple frame for suggestions (no notebook for more space)
        suggestions_container = ttk.LabelFrame(parent, text="Emoji Suggestions", padding="5")
        suggestions_container.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        # Create emoji grid with better styling
        self.suggestions_frame = ttk.Frame(suggestions_container)
        self.suggestions_frame.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        
        # Create emoji buttons with better fonts for colored emojis
        self.emoji_buttons = []
        emoji_font = self.get_best_emoji_font()
        
        for i in range(self.settings["suggestion_count"]):
            row = i // 100
            col = i % 100
            
            btn = tk.Button(self.suggestions_frame, 
                           text="", 
                           font=emoji_font,
                           width=3, height=1,
                           relief="raised",
                           bd=2,
                           bg=self.button_bg,
                           activebackground=self.accent_color,
                           activeforeground="white",
                           cursor="hand2",
                           command=lambda idx=i: self.copy_emoji(idx))
            
            btn.grid(row=row, column=col, padx=3, pady=3)
            self.emoji_buttons.append(btn)
            
            # Don't configure grid weights so buttons keep natural size
        
        # Initially hide all buttons
        self.hide_all_emoji_buttons()
        
        # No suggestions message
        self.no_suggestions_frame = ttk.Frame(suggestions_container)
        self.no_suggestions_frame.pack(expand=True, fill=tk.BOTH)
        
        no_suggestions_label = ttk.Label(self.no_suggestions_frame,
                                        text="Start typing to see suggestions!",
                                        font=("Segoe UI", 9),
                                        foreground="gray")
        no_suggestions_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    
    def get_best_emoji_font(self):
        """Get the best available font for colored emoji display"""
        # Try different fonts that support colored emojis on Windows
        emoji_fonts = [
            ("Segoe UI Emoji", 16),      # Windows 10+ colored emojis
            ("Noto Color Emoji", 16),    # Google's colored emoji font
            ("Apple Color Emoji", 16),   # macOS emoji font
            ("EmojiOne", 16),           # Open source emoji font
            ("Symbola", 16),            # Fallback with basic emoji support
            ("Arial Unicode MS", 16),   # Basic Unicode support
            ("Segoe UI", 16),           # Windows default
        ]
        
        for font_name, size in emoji_fonts:
            try:
                # Test if font exists by creating a temporary label
                test_label = tk.Label(self.root, font=(font_name, size))
                test_label.destroy()
                print(f"Using emoji font: {font_name}")
                return (font_name, size)
            except:
                continue
        
        # Fallback
        return ("Arial", 16)
    
    def hide_all_emoji_buttons(self):
        """Hide all emoji buttons"""
        for btn in self.emoji_buttons:
            btn.grid_remove()
    
    def make_draggable(self, widget):
        """Make window draggable by clicking on widget"""
        def start_drag(event):
            self.drag_start_x = event.x_root - self.root.winfo_x()
            self.drag_start_y = event.y_root - self.root.winfo_y()
        
        def on_drag(event):
            x = event.x_root - self.drag_start_x
            y = event.y_root - self.drag_start_y
            self.root.geometry(f"+{x}+{y}")
        
        def stop_drag(event):
            self.settings["position_x"] = self.root.winfo_x()
            self.settings["position_y"] = self.root.winfo_y()
            self.save_settings()
        
        widget.bind("<Button-1>", start_drag)
        widget.bind("<B1-Motion>", on_drag)
        widget.bind("<ButtonRelease-1>", stop_drag)
    
    def start_monitoring(self):
        """Start keyboard monitoring in a separate thread"""
        def on_press(key):
            if not self.is_monitoring:
                return
            
            try:
                # Handle regular characters
                if hasattr(key, 'char') and key.char:
                    if key.char and key.char in string.printable:
                        self.text_buffer.append(key.char)
                        self.last_update = datetime.now()
            except (AttributeError, TypeError):
                pass
            
            # Handle special keys
            try:
                if key == keyboard.Key.space:
                    self.text_buffer.append(' ')
                    # Correct typos when space is pressed
                    self.text_buffer = self.text_processor.process_new_word(self.text_buffer)
                    self.last_update = datetime.now()
                elif key == keyboard.Key.backspace and self.text_buffer:
                    if self.text_buffer:
                        self.text_buffer.pop()
                    self.last_update = datetime.now()
                elif key == keyboard.Key.enter:
                    self.text_buffer.append(' ')
                    self.last_update = datetime.now()
                elif key == keyboard.Key.tab:
                    self.text_buffer.append(' ')
                    self.last_update = datetime.now()
                elif key == keyboard.Key.f11:
                    self.clear_text_buffer()
            except:
                pass
        
        listener = keyboard.Listener(on_press=on_press)
        listener_thread = threading.Thread(target=listener.start, daemon=True)
        listener_thread.start()
    
    def clear_text_buffer(self):
        """Clear the text buffer and reset analysis"""
        self.text_buffer = []
        self.last_update = datetime.now()
        
        self.root.after(0, lambda: self.status_label.config(text="Buffer cleared! (F11)"))
        self.root.after(2000, lambda: self.status_label.config(
            text="Ready to monitor typing..." if self.is_monitoring else "Monitoring paused"
        ))
        
        self.root.after(0, lambda: self.display_suggestions([], "", "Buffer cleared"))
        # Also update the buffer display immediately
        self.root.after(0, lambda: self.buffer_display.config(text="[cleared]"))
    
    def toggle_monitoring(self):
        """Toggle keyboard monitoring on/off"""
        self.is_monitoring = not self.is_monitoring
        self.toggle_button.config(text="⏸" if self.is_monitoring else "▶")
        self.status_label.config(text="Ready to monitor typing..." if self.is_monitoring else "Monitoring paused")
    
    def toggle_minimize(self):
        """Toggle between minimized and normal view"""
        if self.is_minimized:
            self.root.geometry("450x350")
            self.is_minimized = False
        else:
            self.root.geometry("450x90")
            self.is_minimized = True
    
    def update_suggestions_periodically(self):
        """Periodically update emoji suggestions based on text buffer"""
        def update_loop():
            while True:
                try:
                    threading.Event().wait(0.5)
                    
                    if not self.is_monitoring or not self.text_buffer:
                        continue
                    
                    text = ''.join(self.text_buffer)
                    text = self.text_processor.clean_text(text)
                    
                    if self.settings["analyze_mode"] == "sentence":
                        recent_text = self.text_processor.extract_last_sentence(text)
                    else:
                        recent_text = self.text_processor.extract_clean_words(text, self.settings["word_count"])
                    
                    if recent_text.strip():
                        # Get suggestions and analysis info
                        suggestions, analysis_info = self.emoji_mapper.analyze_text(
                            recent_text,
                            self.settings["suggestion_count"]
                        )
                        
                        self.root.after(0, self.display_suggestions, suggestions, recent_text, analysis_info)
                    
                    if len(self.text_buffer) > 500:
                        self.text_buffer = self.text_buffer[-300:]
                        
                except Exception as e:
                    print(f"Error updating suggestions: {e}")
        
        update_thread = threading.Thread(target=update_loop, daemon=True)
        update_thread.start()
    
    def display_suggestions(self, suggestions, text, analysis_info=""):
        """Display emoji suggestions and analysis info in the UI"""
        # Update raw buffer display
        if hasattr(self, 'text_buffer') and self.text_buffer:
            buffer_text = ''.join(self.text_buffer)
            if len(buffer_text) > 80:
                display_buffer = buffer_text[-77:] + "..."
            else:
                display_buffer = buffer_text
            # Show special characters visibly
            display_buffer = display_buffer.replace('\n', '↵').replace('\t', '→')
            self.buffer_display.config(text=display_buffer or "[empty]")
        else:
            self.buffer_display.config(text="[empty]")
        
        # Update processed text display
        if text:
            display_text = text if len(text) <= 60 else text[:57] + "..."
            self.analysis_text.config(text=display_text)
        else:
            self.analysis_text.config(text="Waiting for text...")
        
        # Update analysis details
        if analysis_info:
            self.analysis_details.config(text=analysis_info)
        else:
            self.analysis_details.config(text="")
        
        self.current_suggestions = suggestions
        
        if suggestions:
            self.no_suggestions_frame.pack_forget()
            self.suggestions_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
            
            # Show and update emoji buttons
            for i, btn in enumerate(self.emoji_buttons):
                if i < len(suggestions):
                    emoji, confidence = suggestions[i]
                    btn.config(text=emoji, state="normal")
                    btn.grid()
                    
                    # Add tooltip
                    self.create_tooltip(btn, f"Confidence: {confidence*100:.0f}%\\nClick to copy!")
                else:
                    btn.grid_remove()
        else:
            self.suggestions_frame.pack_forget()
            self.no_suggestions_frame.pack(expand=True, fill=tk.BOTH)
            self.hide_all_emoji_buttons()
            
            # Update analysis when no suggestions
            if not suggestions and text:
                self.analysis_details.config(text="No matching emojis found for this text")
            elif not suggestions and not text:
                # Clear displays when no text
                self.buffer_display.config(text="[empty]")
                self.analysis_text.config(text="Waiting for text...")
                self.analysis_details.config(text="")
    
    def create_tooltip(self, widget, text):
        """Create a Windows-style tooltip"""
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.configure(bg="#ffffe0", relief="solid", bd=1)
            
            label = ttk.Label(tooltip, text=text, background="#ffffe0",
                             font=("Segoe UI", 9))
            label.pack()
            
            # Position tooltip
            x = event.x_root + 10
            y = event.y_root + 10
            tooltip.geometry(f"+{x}+{y}")
            
            widget.tooltip = tooltip
        
        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
    
    def copy_emoji(self, index):
        """Type emoji directly at cursor location and copy to clipboard"""
        if hasattr(self, 'current_suggestions') and index < len(self.current_suggestions):
            emoji = self.current_suggestions[index][0]
            
            # Copy to clipboard as backup
            pyperclip.copy(emoji)
            
            # Type the emoji directly at current cursor position
            try:
                # Small delay to ensure proper typing
                self.root.after(100, lambda: self.type_emoji_directly(emoji))
                
                # Show feedback
                self.status_label.config(text=f"Typed {emoji} directly + copied to clipboard!")
                
            except Exception as e:
                print(f"Error typing emoji directly: {e}")
                self.status_label.config(text=f"Copied {emoji} to clipboard (direct typing failed)")
            
            self.root.after(3000, lambda: self.status_label.config(
                text="Ready to monitor typing..." if self.is_monitoring else "Monitoring paused"
            ))
    
    def type_emoji_directly(self, emoji):
        """Type emoji directly using keyboard controller"""
        try:
            # Pause monitoring briefly to avoid capturing our own typing
            was_monitoring = self.is_monitoring
            self.is_monitoring = False
            
            # Type the emoji
            self.keyboard_controller.type(emoji)
            
            # Resume monitoring after a short delay
            self.root.after(200, lambda: setattr(self, 'is_monitoring', was_monitoring))
            
        except Exception as e:
            print(f"Error in direct emoji typing: {e}")
            # Re-enable monitoring if it was on
            self.is_monitoring = was_monitoring
    
    def open_settings(self):
        """Open Windows-style settings dialog"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Emojer Settings")
        settings_window.geometry("450x400")
        settings_window.attributes('-topmost', True)
        settings_window.resizable(False, False)
        settings_window.configure(bg=self.bg_color)
        
        # Center the dialog
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Use ttk for native Windows styling
        main_frame = ttk.Frame(settings_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Settings sections
        ttk.Label(main_frame, text="Text Analysis", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        ttk.Label(main_frame, text="Words to analyze:").grid(row=1, column=0, sticky=tk.W, pady=5)
        word_count_var = tk.IntVar(value=self.settings["word_count"])
        word_count_spin = ttk.Spinbox(main_frame, from_=1, to=50, textvariable=word_count_var, width=10)
        word_count_spin.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(main_frame, text="Analysis mode:").grid(row=2, column=0, sticky=tk.W, pady=5)
        mode_var = tk.StringVar(value=self.settings["analyze_mode"])
        mode_frame = ttk.Frame(main_frame)
        mode_frame.grid(row=2, column=1, sticky=tk.W, pady=5)
        ttk.Radiobutton(mode_frame, text="Last N words", variable=mode_var, value="words").pack(side=tk.LEFT)
        ttk.Radiobutton(mode_frame, text="Last sentence", variable=mode_var, value="sentence").pack(side=tk.LEFT)
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=3, column=0, columnspan=2, sticky='ew', pady=15)
        
        ttk.Label(main_frame, text="Display", font=("Segoe UI", 10, "bold")).grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        ttk.Label(main_frame, text="Number of suggestions:").grid(row=5, column=0, sticky=tk.W, pady=5)
        suggestion_var = tk.IntVar(value=self.settings["suggestion_count"])
        suggestion_spin = ttk.Spinbox(main_frame, from_=3, to=9, textvariable=suggestion_var, width=10)
        suggestion_spin.grid(row=5, column=1, sticky=tk.W, pady=5)
        
        # Info section
        ttk.Separator(main_frame, orient='horizontal').grid(row=6, column=0, columnspan=2, sticky='ew', pady=15)
        
        info_frame = ttk.LabelFrame(main_frame, text="Tips", padding="10")
        info_frame.grid(row=7, column=0, columnspan=2, sticky='ew', pady=10)
        
        info_text = """• Press F11 to clear typing history
• Raw Buffer shows exactly what was typed
• Analyzing shows processed/corrected text
• Auto spell-correction happens when you press Space
• Click emoji to type it directly + copy to clipboard
• Direct typing works in most applications
• Drag window to reposition it
• Minimize button creates compact view"""
        
        ttk.Label(info_frame, text=info_text, font=("Segoe UI", 9), justify=tk.LEFT).pack()
        
        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=20)
        
        def save_and_close():
            self.settings["word_count"] = word_count_var.get()
            self.settings["analyze_mode"] = mode_var.get()
            self.settings["suggestion_count"] = suggestion_var.get()
            self.save_settings()
            
            # Refresh emoji buttons if count changed
            if self.settings["suggestion_count"] != len(self.emoji_buttons):
                self.refresh_emoji_buttons()
            
            settings_window.destroy()
        
        ttk.Button(btn_frame, text="Save", command=save_and_close).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=settings_window.destroy).pack(side=tk.RIGHT)
    
    def refresh_emoji_buttons(self):
        """Refresh emoji buttons when count changes"""
        # This would require recreating the emoji area - simplified for now
        messagebox.showinfo("Settings Saved", "Please restart Emojer for suggestion count changes to take effect.")
    
    def run(self):
        """Start the application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    try:
        app = EmojerApp()
        app.run()
    except Exception as e:
        print(f"Error: {e}")
        input("Press Enter to exit...")