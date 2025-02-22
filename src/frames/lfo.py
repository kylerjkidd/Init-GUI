# src/frames/lfo.py
import customtkinter
import tkinter
import time
from utils.logger import logger, LogLevel

class LFOFrame(customtkinter.CTkFrame):
    def __init__(self, master, serial_handler=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.serial_handler = serial_handler
        
        # Configure grid
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure((0, 1), weight=0)

        # Create components
        self._create_header()
        self._create_control_frame()

    def _create_header(self):
        """Create the LFO header with title and submit button"""
        header_frame = customtkinter.CTkFrame(self)
        header_frame.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        header_frame.grid_columnconfigure((0, 1), weight=1)

        self.label = customtkinter.CTkLabel(
            header_frame, 
            text="LFO",
            font=customtkinter.CTkFont(size=16, weight="bold"),
        )
        self.label.grid(row=0, column=0, padx=5, pady=2, sticky="w")

        self.submit_button = customtkinter.CTkButton(
            header_frame,
            text="Submit",
            command=self.submit,
            width=80,
            height=25
        )
        self.submit_button.grid(row=0, column=1, padx=5, pady=2, sticky="e")

    def _create_control_frame(self):
        """Create frame for sliders and waveform selection"""
        control_frame = customtkinter.CTkFrame(self)
        control_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        control_frame.grid_columnconfigure((0, 1), weight=1)

        # Vertical slider
        slider_config = ("frequency_slider", "Freq = ", "127", "frequency_label")
        
        slider = customtkinter.CTkSlider(
            control_frame,
            from_=0,
            to=255,
            number_of_steps=255,
            orientation="vertical",
            command=self.update_labels,
            height=150
        )
        slider.grid(row=0, column=0, padx=5, pady=(5, 0), sticky="ns")
        setattr(self, slider_config[0], slider)

        label = customtkinter.CTkLabel(
            control_frame,
            text=f"{slider_config[1]}{slider_config[2]}",
            width=80,
            anchor="center"
        )
        label.grid(row=1, column=0, padx=5, pady=(0, 5))
        setattr(self, slider_config[3], label)

        # Waveform frame
        wave_frame = customtkinter.CTkFrame(control_frame)
        wave_frame.grid(row=0, column=1, padx=5, pady=5, sticky="n")
        
        wave_label = customtkinter.CTkLabel(
            wave_frame,
            text="Waveform",
            anchor="center"
        )
        wave_label.grid(row=0, column=0, padx=5, pady=(0, 5))

        self.waveform_var = customtkinter.StringVar(value="OFF")
        self.waveform_combo = customtkinter.CTkComboBox(
            wave_frame,
            values=["OFF", "SQUARE", "TRIANGLE"],
            variable=self.waveform_var,
            width=120,
            height=30
        )
        self.waveform_combo.grid(row=1, column=0, padx=5, pady=0)

    def update_labels(self, _=None):
        """Update all slider labels"""
        self.frequency_label.configure(
            text=f"Freq = {int(self.frequency_slider.get()):03d}"
        )

    def submit(self):
        """Handle submit button click"""
        if not self.serial_handler:
            print("No serial handler connected")
            return

        # Get all current values
        values = self.get_values()
        
        try:
            # Send commands through serial handler
            self.serial_handler.send_serial(ord('S'), ord('5'), 1)  # suppress responses until end of frame
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('O'), ord('1'), values['frequency'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('O'), ord('2'), values['waveform'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('S'), ord('5'), 0)  # enable responses
            
            print("LFO values sent:", values)
            logger.info("Sent LFO values: " + str(values))
        except Exception as e:
            print("Error sending LFO values:", e)
            logger.error("Error sending LFO values: " + str(e))


    def get_values(self):
        """Return current values of all controls"""
        # Map waveform string to integer value
        waveform_map = {"OFF": 1, "SQUARE": 2, "TRIANGLE": 3}
        
        return {
            'frequency': int(self.frequency_slider.get()),
            'waveform': waveform_map[self.waveform_var.get()]
        }
    
    def set_values(self, settings):
        """Update LFO UI components with received values"""
        waveform_map_reverse = {1: "OFF", 2: "SQUARE", 3: "TRIANGLE"}
        
        self.waveform_var.set(waveform_map_reverse[settings['waveform']])
        
        self.frequency_slider.set(settings['frequency'])
        self.frequency_slider.update()
        
        self.update_labels()