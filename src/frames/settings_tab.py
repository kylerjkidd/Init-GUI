# frames/settings_tab.py
import customtkinter
import tkinter
import time
from utils.logger import logger

class SettingsFrame(customtkinter.CTkFrame):
    def __init__(self, master, serial_handler=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.serial_handler = serial_handler
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1) 

        # Create components
        self._create_settings_frame()
        self._create_console_frame()
        self._create_command_frame()

    def _create_settings_frame(self):
        """Create combined settings section"""
        settings_frame = customtkinter.CTkFrame(self)
        settings_frame.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        settings_frame.grid_columnconfigure(1, weight=1)

        # Header
        header_label = customtkinter.CTkLabel(
            settings_frame,
            text="Device Settings",
            font=customtkinter.CTkFont(size=16, weight="bold")
        )
        header_label.grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 5), sticky="w")

        # MIDI Channel
        channel_label = customtkinter.CTkLabel(settings_frame, text="MIDI Channel:")
        channel_label.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="w")
        
        self.midi_channel_menu = customtkinter.CTkOptionMenu(
            settings_frame,
            values=[str(i) for i in range(1, 17)],
            width=100
        )
        self.midi_channel_menu.grid(row=1, column=1, padx=10, pady=(0, 10), sticky="w")
        self.midi_channel_menu.set("1")

        # Firmware Version
        firmware_label = customtkinter.CTkLabel(settings_frame, text="Firmware Version:")
        firmware_label.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="w")
        
        self.firmware_version = customtkinter.CTkLabel(
            settings_frame,
            text="v0.0.0",  # This should be updated with actual firmware version
            width=100
        )
        self.firmware_version.grid(row=2, column=1, padx=10, pady=(0, 10), sticky="w")

        # Checkboxes
        self.auto_connect_checkbox = customtkinter.CTkCheckBox(
            settings_frame,
            text="Auto-connect on startup"
        )
        self.auto_connect_checkbox.grid(row=3, column=0, columnspan=2, padx=10, pady=5, sticky="w")

        self.debug_mode_checkbox = customtkinter.CTkCheckBox(
            settings_frame,
            text="Enable debug mode"
        )
        self.debug_mode_checkbox.grid(row=4, column=0, columnspan=2, padx=10, pady=5, sticky="w")

        # Save Settings button
        self.submit_settings_button = customtkinter.CTkButton(
            settings_frame,
            text="Save Settings",
            command=self.submit_settings,
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "#DCE4EE"),
            width=200
        )
        self.submit_settings_button.grid(row=5, column=0, columnspan=2, padx=10, pady=10, sticky="w")

        # Read Parameters button
        self.read_params_button = customtkinter.CTkButton(
            settings_frame,
            text="Read Parameters",
            command=self.read_parameters,
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "#DCE4EE"),
            width=200
        )
        self.read_params_button.grid(row=6, column=0,  padx=10, pady=10, sticky="w")

    def read_parameters(self):
        """Proxy method to call app's read_system_parameters"""
        app = self.winfo_toplevel()
        if hasattr(app, 'read_system_parameters'):
            app.read_system_parameters()

    def _create_console_frame(self):
        """Create console output section"""
        console_frame = customtkinter.CTkFrame(self)
        console_frame.grid(row=4, column=0, padx=5, pady=5, sticky="sew")
        console_frame.grid_columnconfigure(0, weight=1)
        console_frame.grid_rowconfigure(1, weight=1)

        # Header
        header_label = customtkinter.CTkLabel(
            console_frame,
            text="Console Output",
            font=customtkinter.CTkFont(size=16, weight="bold")
        )
        header_label.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")

        # Console output
        self.console_output = customtkinter.CTkTextbox(
            console_frame,
            height=150,
            wrap="word"
        )
        self.console_output.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        self.console_output.configure(state="disabled")

    def _create_command_frame(self):
        """Create command entry section"""
        command_frame = customtkinter.CTkFrame(self)
        command_frame.grid(row=5, column=0, padx=5, pady=5, sticky="ew")
        command_frame.grid_columnconfigure(0, weight=1)

        # Command entry and button
        self.command_entry = customtkinter.CTkEntry(
            command_frame,
            placeholder_text="Manual Command Entry"
        )
        self.command_entry.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        self.send_command_button = customtkinter.CTkButton(
            command_frame,
            text="SEND SERIAL COMMAND",
            command=self.send_manual_command,
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "#DCE4EE"),
            width=200
        )
        self.send_command_button.grid(row=0, column=1, padx=10, pady=10)

    def submit_settings(self):
        """Handle settings submission"""
        if not self.serial_handler or not self.serial_handler.ser:
            print("No serial connection available")
            logger.error("No serial connection available")
            return
            
        try:
            midi_channel = int(self.midi_channel_menu.get())
            auto_connect = self.auto_connect_checkbox.get()
            debug_mode = self.debug_mode_checkbox.get()
            
            self.serial_handler.send_serial(ord('S'), ord('1'), midi_channel)
            time.sleep(0.01)
            self.serial_handler.send_serial(ord('S'), ord('2'), 1 if auto_connect else 0)
            time.sleep(0.01)
            self.serial_handler.send_serial(ord('S'), ord('3'), 1 if debug_mode else 0)
            
            print("Settings updated successfully")
            logger.info("Settings updated successfully")
            
        except Exception as e:
            print(f"Error updating settings: {e}")
            logger.error(f"Error updating settings: {e}")

    def send_manual_command(self):
        """Send manual command through serial port"""
        command = self.command_entry.get().strip()
        if command and self.serial_handler and self.serial_handler.ser:
            try:
                self.serial_handler.ser.write(command.encode('ascii'))
                print(f"Sent command: {command}")
                logger.info(f"Sent command: {command}")
            except Exception as e:
                print(f"Error sending command: {e}")
                logger.error(f"Error sending command: {e}")

    def write_to_console(self, message):
        """Write message to console output"""
        self.console_output.configure(state="normal")
        self.console_output.insert("end", f"{message}\n")
        self.console_output.see("end")
        self.console_output.configure(state="disabled")

class SettingsTab:
    def __init__(self, master, serial_handler):
        self.parent = master
        self.serial_handler = serial_handler
        self.tab = master 

        # Configure grid
        self.tab.grid_columnconfigure(0, weight=1)
        self.tab.grid_rowconfigure(0, weight=1)
        
        # Create main settings frame
        self.settings_frame = SettingsFrame(
            self.tab, 
            serial_handler=self.serial_handler,
        )
        self.settings_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
    def write_to_console(self, message):
        """Proxy method to write to console"""
        self.settings_frame.write_to_console(message)
        
    def get_console_output(self):
        """Proxy method to get console output widget"""
        return self.settings_frame.console_output
    
    def update_firmware_version(self, version):
        """Update the displayed firmware version"""
        self.firmware_version.configure(text=f"v{version}")