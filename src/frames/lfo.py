# src/frames/lfo.py
import customtkinter
import tkinter

class LFOFrame(customtkinter.CTkFrame):
    def __init__(self, master, serial_handler=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.serial_handler = serial_handler
        
        # Configure grid layout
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
        """Create frame for frequency slider and waveform selection"""
        control_frame = customtkinter.CTkFrame(self)
        control_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        control_frame.grid_columnconfigure((0, 1), weight=1)

        # Frequency slider
        self.frequency_slider = customtkinter.CTkSlider(
            control_frame,
            from_=0,
            to=255,
            number_of_steps=255,
            orientation="vertical",
            command=self.update_labels,
            height=150
        )
        self.frequency_slider.grid(row=0, column=0, padx=5, pady=(5, 0), sticky="ns")
        
        # Frequency label
        self.frequency_label = customtkinter.CTkLabel(
            control_frame,
            text="Freq = 000",
            width=80,
            anchor="center"
        )
        self.frequency_label.grid(row=1, column=0, padx=5, pady=(0, 5))

        # Waveform section with label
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
        """Update frequency slider label"""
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
            self.serial_handler.send_serial(ord('L'), 1, values['frequency'])
            self.serial_handler.send_serial(ord('L'), 2, values['waveform'])
            
            print("LFO values sent:", values)
        except Exception as e:
            print("Error sending LFO values:", e)

    def get_values(self):
        """Return current values of all controls"""
        # Map waveform string to integer value
        waveform_map = {"OFF": 0, "SQUARE": 1, "TRIANGLE": 2}
        return {
            'frequency': int(self.frequency_slider.get()),
            'waveform': waveform_map[self.waveform_var.get()]
        }

    def set_values(self, values):
        """Set values for all controls"""
        try:
            if 'frequency' in values:
                self.frequency_slider.set(values['frequency'])
            if 'waveform' in values:
                # Map integer value back to string
                waveform_map = {0: "OFF", 1: "SQUARE", 2: "TRIANGLE"}
                self.waveform_var.set(waveform_map[values['waveform']])
            self.update_labels()
        except Exception as e:
            print("Error setting LFO values:", e)