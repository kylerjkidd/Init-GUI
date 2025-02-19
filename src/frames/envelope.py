# src/frames/envelope.py
import customtkinter
import tkinter
import time
from utils.logger import logger, LogLevel

class EnvelopeFrame(customtkinter.CTkFrame):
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
        """Create the envelope header with title and submit button"""
        header_frame = customtkinter.CTkFrame(self)
        header_frame.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        header_frame.grid_columnconfigure((0, 1), weight=1)

        self.label = customtkinter.CTkLabel(
            header_frame, 
            text="ENVELOPE",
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
        """Create frame for ADSR sliders"""
        control_frame = customtkinter.CTkFrame(self)
        control_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        control_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Vertical sliders
        slider_configs = [
            ("attack_slider", "A = ", "127", "attack_label"),
            ("decay_sustain_slider", "D/S = ", "127", "decay_sustain_label"),
            ("release_slider", "R = ", "127", "release_label")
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

            label = customtkinter.CTkLabel(
                control_frame,
                text=f"{label_text}{initial_value}",
                width=80,
                anchor="center"
            )
            label.grid(row=1, column=idx, padx=5, pady=(0, 5))
            setattr(self, label_name, label)

    def _create_switch_frame(self):
        """Create frame for switches in a horizontal layout"""
        switch_frame = customtkinter.CTkFrame(self)
        switch_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        switch_frame.grid_columnconfigure((0, 1), weight=1)

        # Create switches in a horizontal layout
        switches = [
            ("Invert Out", "inv_out_switch"),
            ("Loop Envelope", "loop_switch")
        ]

        for idx, (text, switch_name) in enumerate(switches):
            switch_container = customtkinter.CTkFrame(switch_frame)
            switch_container.grid(row=0, column=idx, padx=5, pady=5)
            switch_container.grid_columnconfigure(1, weight=0)

            switch = customtkinter.CTkSwitch(
                switch_container,
                text="",
                offvalue=0,
                onvalue=1,
                width=40
            )
            switch.grid(row=0, column=0, padx=5, pady=5)

            label = customtkinter.CTkLabel(
                switch_container,
                text=text,
                anchor="w"
            )
            label.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            setattr(self, switch_name, switch)

    def update_labels(self, _=None):
        """Update all slider labels"""
        self.attack_label.configure(
            text=f"A = {int(self.attack_slider.get()):03d}"
        )
        self.decay_sustain_label.configure(
            text=f"D/S = {int(self.decay_sustain_slider.get()):03d}"
        )
        self.release_label.configure(
            text=f"R = {int(self.release_slider.get()):03d}"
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
            
            self.serial_handler.send_serial(ord('E'), ord('1'), values['attack'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('E'), ord('2'), values['decay_sustain'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('E'), ord('3'), values['release'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('E'), ord('4'), values['inv_out'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('E'), ord('5'), values['env_loop'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('S'), ord('5'), 0)  # enable responses
            
            print("Envelope values sent:", values)
            logger.info("Sent Envelope values: " + str(values))
        except Exception as e:
            print("Error sending envelope values:", e)
            logger.error(f"Error sending envelope values: {str(e)}")

    def get_values(self):
        """Return current values of all controls"""
        return {
            'attack': int(self.attack_slider.get()),
            'decay_sustain': int(self.decay_sustain_slider.get()),
            'release': int(self.release_slider.get()),
            'inv_out': int(self.inv_out_switch.get()),
            'env_loop': int(self.loop_switch.get())
        }
    
    def set_values(self, settings):
        """Update envelope UI components with received values"""

        self.attack_slider.set(settings['attack'])
        self.attack_slider.update()
        
        self.decay_sustain_slider.set(settings['decay_sustain'])
        self.decay_sustain_slider.update()
        
        self.release_slider.set(settings['release'])
        self.release_slider.update()

        self.inv_out_switch.select() if settings['inv_out'] else self.inv_out_switch.deselect()
        
        self.loop_switch.select() if settings['env_loop'] else self.loop_switch.deselect()
            
        self.update_labels()