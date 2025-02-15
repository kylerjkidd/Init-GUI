# src/frames/envelope.py
import customtkinter
import tkinter

class EnvelopeFrame(customtkinter.CTkFrame):
    def __init__(self, master, serial_handler=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.serial_handler = serial_handler
        
        # Configure grid layout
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

        # Create sliders
        slider_configs = [
            ("attack_slider", "A = ", "000"),
            ("decay_sustain_slider", "D/S = ", "000"),
            ("release_slider", "R = ", "000")
        ]

        for idx, (slider_name, label_text, initial_value) in enumerate(slider_configs):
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
            setattr(self, f"{slider_name.split('_')[0]}_label", label)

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
            switch_container.grid_columnconfigure(1, weight=0)  # Don't expand the label column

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
        self.attack_label.configure(text=f"A = {int(self.attack_slider.get()):03d}")
        self.decay_sustain_label.configure(text=f"D/S = {int(self.decay_sustain_slider.get()):03d}")
        self.release_label.configure(text=f"R = {int(self.release_slider.get()):03d}")

    def submit(self):
        """Handle submit button click"""
        if not self.serial_handler:
            print("No serial handler connected")
            return

        values = self.get_values()
        
        try:
            self.serial_handler.send_serial(ord('E'), 1, values['attack'])
            self.serial_handler.send_serial(ord('E'), 2, values['decay_sustain'])
            self.serial_handler.send_serial(ord('E'), 3, values['release'])
            self.serial_handler.send_serial(ord('E'), 4, values['inv_out'])
            self.serial_handler.send_serial(ord('E'), 5, values['loop'])
            
            print("Envelope values sent:", values)
        except Exception as e:
            print("Error sending envelope values:", e)

    def get_values(self):
        """Return current values of all controls"""
        return {
            'attack': int(self.attack_slider.get()),
            'decay_sustain': int(self.decay_sustain_slider.get()),
            'release': int(self.release_slider.get()),
            'inv_out': int(self.inv_out_switch.get()),
            'loop': int(self.loop_switch.get())
        }

    def set_values(self, values):
        """Set values for all controls"""
        try:
            if 'attack' in values:
                self.attack_slider.set(values['attack'])
            if 'decay_sustain' in values:
                self.decay_sustain_slider.set(values['decay_sustain'])
            if 'release' in values:
                self.release_slider.set(values['release'])
            if 'inv_out' in values:
                self.inv_out_switch.select() if values['inv_out'] else self.inv_out_switch.deselect()
            if 'loop' in values:
                self.loop_switch.select() if values['loop'] else self.loop_switch.deselect()
            self.update_labels()
        except Exception as e:
            print("Error setting envelope values:", e)