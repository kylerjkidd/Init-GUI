# frames/settings_tab.py
import customtkinter
import tkinter
import time
from utils.logger import logger

class SettingsTab:
    def __init__(self, parent, serial_handler):
        self.parent = parent
        self.serial_handler = serial_handler
        self.tab = parent
        self.setup_settings_tab()

    def setup_settings_tab(self):
        """Set up content for the Settings tab"""
        self.setup_midi_settings()
        self.setup_system_settings()
        self.setup_console()
        self.setup_command_entry()

    def setup_midi_settings(self):
        """Set up MIDI settings section"""
        self.midi_label = customtkinter.CTkLabel(
            self.tab,
            text="MIDI Settings",
            font=customtkinter.CTkFont(size=16, weight="bold")
        )
        self.midi_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        self.midi_channel_frame = customtkinter.CTkFrame(self.tab)
        self.midi_channel_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.midi_channel_label = customtkinter.CTkLabel(
            self.midi_channel_frame,
            text="MIDI Channel:"
        )
        self.midi_channel_label.grid(row=0, column=0, padx=10, pady=10)
        
        self.midi_channel_menu = customtkinter.CTkOptionMenu(
            self.midi_channel_frame,
            values=[str(i) for i in range(1, 17)],
            width=100
        )
        self.midi_channel_menu.grid(row=0, column=1, padx=10, pady=10)
        self.midi_channel_menu.set("1")

    def setup_system_settings(self):
        """Set up system settings section"""
        self.system_label = customtkinter.CTkLabel(
            self.tab,
            text="System Settings",
            font=customtkinter.CTkFont(size=16, weight="bold")
        )
        self.system_label.grid(row=2, column=0, padx=20, pady=(20, 10), sticky="w")

        self.system_frame = customtkinter.CTkFrame(self.tab)
        self.system_frame.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="ew")

        self.auto_connect_checkbox = customtkinter.CTkCheckBox(
            self.system_frame,
            text="Auto-connect on startup"
        )
        self.auto_connect_checkbox.grid(row=0, column=0, padx=20, pady=10, sticky="w")

        self.debug_mode_checkbox = customtkinter.CTkCheckBox(
            self.system_frame,
            text="Enable debug mode"
        )
        self.debug_mode_checkbox.grid(row=1, column=0, padx=20, pady=10, sticky="w")

        self.submit_settings_button = customtkinter.CTkButton(
            self.system_frame,
            text="Save Settings",
            command=self.submit_settings,
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "#DCE4EE"),
            width=200
        )
        self.submit_settings_button.grid(row=2, column=0, padx=20, pady=(10, 20), sticky="w")

    def setup_console(self):
        """Set up console output section"""
        self.tab.grid_rowconfigure(8, weight=1)
        
        self.console_label = customtkinter.CTkLabel(
            self.tab,
            text="Console Output",
            font=customtkinter.CTkFont(size=16, weight="bold")
        )
        self.console_label.grid(row=9, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="w")

        self.console_frame = customtkinter.CTkFrame(self.tab)
        self.console_frame.grid(
            row=10,
            column=0,
            columnspan=2,
            padx=20,
            pady=(0, 10),
            sticky="nsew"
        )
        self.console_frame.grid_columnconfigure(0, weight=1)
        
        self.console_output = customtkinter.CTkTextbox(
            self.console_frame,
            height=150,
            wrap="word"
        )
        self.console_output.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.console_output.configure(state="disabled")

    def setup_command_entry(self):
        """Set up command entry section"""
        self.tab.grid_columnconfigure(0, weight=1)
        self.tab.grid_columnconfigure(1, weight=0)

        self.entry = customtkinter.CTkEntry(
            self.tab,
            placeholder_text="Manual Command Entry"
        )
        self.entry.grid(
            row=11,
            column=0,
            padx=(20, 10),
            pady=(0, 20),
            sticky="ew"
        )

        self.send_command_button = customtkinter.CTkButton(
            master=self.tab,
            text="SEND SERIAL COMMAND",
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "#DCE4EE"),
            command=self.send_manual_command,
            width=200
        )
        self.send_command_button.grid(
            row=11,
            column=1,
            padx=(0, 20),
            pady=(0, 20),
            sticky="e"
        )

    def submit_settings(self):
        """Handle settings submission"""
        if not self.serial_handler.ser:
            print("No serial connection available")
            logger.error("No serial connection available")
            return
            
        try:
            midi_channel = int(self.midi_channel_menu.get())
            auto_connect = self.auto_connect_checkbox.get()
            debug_mode = self.debug_mode_checkbox.get()
            
            self.serial_handler.send_serial(ord('S'), ord('1'), midi_channel)
            self.serial_handler.send_serial(ord('S'), ord('2'), 1 if auto_connect else 0)
            self.serial_handler.send_serial(ord('S'), ord('3'), 1 if debug_mode else 0)
            
            print("Settings updated successfully")
            logger.info("Settings updated successfully")
            
        except Exception as e:
            print(f"Error updating settings: {e}")
            logger.error(f"Error updating settings: {e}")

    def send_manual_command(self):
        """Send manual command through serial port"""
        command = self.entry.get().strip()
        if command and self.serial_handler.ser:
            self.serial_handler.ser.write(command.encode('ascii'))

    def write_to_console(self, message):
        """Write message to console output"""
        self.console_output.configure(state="normal")
        self.console_output.insert("end", f"{message}\n")
        self.console_output.see("end")
        self.console_output.configure(state="disabled")

    def get_console_output(self):
        """Return console output widget for external access"""
        return self.console_output