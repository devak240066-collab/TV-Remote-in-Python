import tkinter as tk
from tkinter import messagebox

# ==========================================
# THE MODEL (The Logic Brain)
# ==========================================
class Television:
    def __init__(self):
        self.is_on = False
        self.volume = 15
        self.channel = 1
        self.is_muted = False
        self._saved_volume = 15
        self.max_vol = 50
        self.max_ch = 99

    def toggle_power(self):
        self.is_on = not self.is_on
        # Reset temp states when turning off
        if not self.is_on:
            self.is_muted = False
            
    def volume_up(self):
        if not self.is_on: return
        if self.is_muted: self.toggle_mute()
        if self.volume < self.max_vol:
            self.volume += 1

    def volume_down(self):
        if not self.is_on: return
        if self.is_muted: self.toggle_mute()
        if self.volume > 0:
            self.volume -= 1

    def toggle_mute(self):
        if not self.is_on: return
        if self.is_muted:
            self.volume = self._saved_volume
            self.is_muted = False
        else:
            self._saved_volume = self.volume
            self.volume = 0
            self.is_muted = True

    def channel_up(self):
        if not self.is_on: return
        self.channel += 1
        if self.channel > self.max_ch: self.channel = 1

    def channel_down(self):
        if not self.is_on: return
        self.channel -= 1
        if self.channel < 1: self.channel = self.max_ch

    def set_channel(self, ch_num):
        if not self.is_on: return
        if 1 <= ch_num <= self.max_ch:
            self.channel = ch_num
            return True
        return False

# ==========================================
# THE VIEW (The GUI Interface)
# ==========================================
class TVRemoteGUI:
    def __init__(self, root):
        self.tv = Television()
        self.root = root
        self.root.title("TV Remote Sim")
        self.root.geometry("250x450")
        self.root.configure(bg="#333333")

        # Buffer to store typed channel numbers (e.g., typing "1" then "2" for ch 12)
        self.input_buffer = ""

        self.setup_ui()
        self.update_screen()

    def setup_ui(self):
        # --- The TV Screen Display ---
        screen_frame = tk.Frame(self.root, bg="black", bd=5, relief=tk.SUNKEN)
        screen_frame.pack(pady=20, padx=10, fill=tk.X)
        
        self.screen_label = tk.Label(screen_frame, text="", font=("Courier New", 14, "bold"), 
                                     bg="black", fg="#00FF00", height=2)
        self.screen_label.pack(fill=tk.BOTH, expand=True)

        # --- Controls Container ---
        controls_frame = tk.Frame(self.root, bg="#333333")
        controls_frame.pack(pady=5)

        # Styles for buttons
        btn_style = {'font': ('Arial', 10, 'bold'), 'width': 5, 'bg': '#555555', 'fg': 'white', 'activebackground': '#777777'}
        pwr_style = {**btn_style, 'bg': '#AA0000', 'activebackground': '#FF0000', 'width': 12}

        # Row 1: Power
        btn_pwr = tk.Button(controls_frame, text="POWER", command=self.press_power, **pwr_style)
        btn_pwr.grid(row=0, column=0, columnspan=3, pady=(0, 15))

        # Rows 2-5: Number Pad & Mute/OK
        nums = [
            ('1', 1, 0), ('2', 1, 1), ('3', 1, 2),
            ('4', 2, 0), ('5', 2, 1), ('6', 2, 2),
            ('7', 3, 0), ('8', 3, 1), ('9', 3, 2),
            ('MUTE', 4, 0), ('0', 4, 1), ('OK', 4, 2),
        ]
        for txt, r, c in nums:
            cmd = lambda t=txt: self.press_numpad(t)
            btn = tk.Button(controls_frame, text=txt, command=cmd, **btn_style)
            btn.grid(row=r, column=c, padx=2, pady=2)

        # Row 6-7: Vol / Ch Rockers
        tk.Label(controls_frame, text="VOL", bg="#333333", fg="#AAAAAA").grid(row=5, column=0, pady=(15,0))
        tk.Label(controls_frame, text="CH", bg="#333333", fg="#AAAAAA").grid(row=5, column=2, pady=(15,0))

        btn_vu = tk.Button(controls_frame, text="+", command=lambda: self.generic_action(self.tv.volume_up), **btn_style)
        btn_vu.grid(row=6, column=0, padx=2, pady=2)
        
        btn_cu = tk.Button(controls_frame, text="+", command=lambda: self.generic_action(self.tv.channel_up), **btn_style)
        btn_cu.grid(row=6, column=2, padx=2, pady=2)

        btn_vd = tk.Button(controls_frame, text="-", command=lambda: self.generic_action(self.tv.volume_down), **btn_style)
        btn_vd.grid(row=7, column=0, padx=2, pady=2)
        
        btn_cd = tk.Button(controls_frame, text="-", command=lambda: self.generic_action(self.tv.channel_down), **btn_style)
        btn_cd.grid(row=7, column=2, padx=2, pady=2)

    # --- Controller Functions (Connecting UI to Logic) ---

    def update_screen(self, temp_msg=None):
        """Updates the label to show current TV state or temporary messages"""
        if not self.tv.is_on:
            self.screen_label.config(text="\n[ OFF ]", fg="#555555")
            return

        # If we are typing numbers, show that instead of normal status
        if self.input_buffer:
             self.screen_label.config(text=f"Go to Ch:\n> {self.input_buffer}_", fg="yellow")
             return
             
        # Normal Status Display
        fg_color = "#00FF00" # Green normally
        
        if self.tv.is_muted:
             vol_txt = "MUTED"
             fg_color = "orange"
        else:
             # Visual volume bar, e.g., [|||||     ]
             bars = int(self.tv.volume / self.tv.max_vol * 10)
             vol_bar = "|" * bars + "." * (10-bars)
             vol_txt = f"VOL: {self.tv.volume:<2} [{vol_bar}]"

        status_text = f"CH: {self.tv.channel}\n{vol_txt}"
        
        if temp_msg:
             status_text = temp_msg

        self.screen_label.config(text=status_text, fg=fg_color)

    def press_power(self):
        self.tv.toggle_power()
        self.input_buffer = "" # Clear any pending channel typing
        self.update_screen()

    def generic_action(self, tv_method):
        """Helper for simple buttons (vol+/-, ch+/-)"""
        self.input_buffer = "" # Interrupt typing if another button is pressed
        tv_method()
        self.update_screen()

    def press_numpad(self, key):
        if not self.tv.is_on: return

        if key == 'MUTE':
            self.input_buffer = ""
            self.tv.toggle_mute()
        
        elif key.isdigit():
            # Add digit to buffer (limit to 2 digits for simplicity)
            if len(self.input_buffer) < 2:
                self.input_buffer += key
        
        elif key == 'OK':
            if self.input_buffer:
                if self.tv.set_channel(int(self.input_buffer)):
                    pass # Success
                else:
                     # Flash error briefly (complex in Tkinter, skipping for simplicity)
                     print("Invalid channel") 
                self.input_buffer = ""
        
        self.update_screen()


if __name__ == "__main__":
    # Create the main Tkinter window
    root = tk.Tk()
    # Initialize our application wrapper
    app = TVRemoteGUI(root)
    # Start the event loop
    root.mainloop()