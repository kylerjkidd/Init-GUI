# src/frames/mixer.py
import customtkinter
import tkinter
import time
from utils.logger import logger, LogLevel

class MixerFrame(customtkinter.CTkFrame):
    def __init__(self, master, serial_handler=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.serial_handler = serial_handler
        
        # Configure grid
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure((0, 1, 2), weight=0)

        # Create components
        self._create_header()
        self._create_control_frame()
        self._create_switch_frame()

    def _create_header(self):
        """Create the mixer header with title and submit button"""
        header_frame = customtkinter.CTkFrame(self)
        header_frame.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        header_frame.grid_columnconfigure((0, 1), weight=1)

        self.label = customtkinter.CTkLabel(
            header_frame, 
            text="AUDIO MIXER",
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
        """Create frame for output mix sliders"""
        control_frame = customtkinter.CTkFrame(self)
        control_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        control_frame.grid_columnconfigure((0, 1), weight=1)

        # Vertical sliders
        slider_configs = [
            ("dac_slider", "DAC", "50%", "dac_label"),
            ("filter_slider", "Filter", "50%", "filter_label")
        ]

        for idx, (slider_name, label_text, initial_value, label_name) in enumerate(slider_configs):
            slider = customtkinter.CTkSlider(
                control_frame,
                from_=0,
                to=255,
                number_of_steps=255,
                orientation="vertical",
                command=self.update_labels,
                height=150
            )
            slider.grid(row=0, column=idx, padx=5, pady=(5, 0), sticky="ns")
            setattr(self, slider_name, slider)

            # Add header labels (DAC/FILTER)
            header_label = customtkinter.CTkLabel(
                control_frame,
                text=f"{label_text} OUT",
                font=("Helvetica", 12),
                anchor="center"
            )
            header_label.grid(row=1, column=idx, padx=5, pady=(0, 5))

            # Add value labels
            label = customtkinter.CTkLabel(
                control_frame,
                text=f"{label_text} = {initial_value}",
                width=80,
                anchor="center"
            )
            label.grid(row=2, column=idx, padx=5, pady=(0, 5))
            setattr(self, label_name, label)

    def _create_switch_frame(self):
        """Create frame for velocity switch"""
        switch_frame = customtkinter.CTkFrame(self)
        switch_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        switch_frame.grid_columnconfigure(0, weight=1)

        switch_container = customtkinter.CTkFrame(switch_frame)
        switch_container.grid(row=0, column=0, padx=5, pady=5)
        switch_container.grid_columnconfigure(1, weight=0)

        self.velocity_switch = customtkinter.CTkSwitch(
            switch_container,
            text="",
            offvalue=0,
            onvalue=1,
            width=40
        )
        self.velocity_switch.grid(row=0, column=0, padx=5, pady=5)

        label = customtkinter.CTkLabel(
            switch_container,
            text="Velocity Enable",
            anchor="w"
        )
        label.grid(row=0, column=1, padx=5, pady=5, sticky="w")

    def update_labels(self, _=None):
        """Update all slider labels"""
        self.dac_label.configure(
            text=f"DAC = {round(100*self.dac_slider.get()/255)}%"
        )
        self.filter_label.configure(
            text=f"Filter = {round(100*self.filter_slider.get()/255)}%"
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
            
            self.serial_handler.send_serial(ord('M'), ord('1'), values['dac_out'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('M'), ord('2'), values['filter_out'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('M'), ord('3'), values['velocity_enable'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('S'), ord('5'), 0)  # enable responses
            
            print("Mixer values sent:", values)
            logger.info("Sent Mixer values: " + str(values))
        except Exception as e:
            print("Error sending mixer values:", e)
            logger.error("Error sending mixer values: " + str(e))            

    def get_values(self):
        """Return current values of all controls"""
        return {
            'dac_out': int(self.dac_slider.get()),
            'filter_out': int(self.filter_slider.get()),
            'velocity_enable': int(self.velocity_switch.get())
        }
    
    def set_values(self, settings):
        """Update mixer UI components with received values"""
        self.dac_slider.set(settings['dac_out'])
        self.dac_slider.update()
        
        self.filter_slider.set(settings['filter_out'])
        self.filter_slider.update()
        
        self.velocity_switch.select() if settings['velocity_enable'] else self.velocity_switch.deselect()
        
        self.update_labels()