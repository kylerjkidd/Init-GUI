# src/frames/mixer.py
import customtkinter
import tkinter

class MixerFrame(customtkinter.CTkFrame):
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

        # Create sliders
        slider_configs = [
            ("dac_slider", "DAC", "000"),
            ("filter_slider", "Filter", "000")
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

            # Add header labels (DAC/FILTER)
            header_label = customtkinter.CTkLabel(
                control_frame,
                text=f"{label_text} OUT",
                font=("Helvetica", 12),
                anchor="center"
            )
            header_label.grid(row=1, column=idx, padx=5, pady=(0, 5))

            # Add value labels
            value_label = customtkinter.CTkLabel(
                control_frame,
                text=f"{initial_value}%",
                width=80,
                anchor="center"
            )
            value_label.grid(row=2, column=idx, padx=5, pady=(0, 5))
            setattr(self, f"{slider_name.split('_')[0]}_value", value_label)

    def _create_switch_frame(self):
        """Create frame for velocity switch"""
        switch_frame = customtkinter.CTkFrame(self)
        switch_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        switch_frame.grid_columnconfigure(0, weight=1)

        switch_container = customtkinter.CTkFrame(switch_frame)
        switch_container.grid(row=0, column=0, padx=5, pady=5)
        switch_container.grid_columnconfigure(1, weight=0)  # Don't expand the label column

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
        """Update value labels for sliders"""
        self.dac_value.configure(text=f"{int(100*self.dac_slider.get()/255):03d}%")
        self.filter_value.configure(text=f"{int(100*self.filter_slider.get()/255):03d}%")

    def submit(self):
        """Handle submit button click"""
        if not self.serial_handler:
            print("No serial handler connected")
            return

        values = self.get_values()
        
        try:
            self.serial_handler.send_serial(ord('X'), 1, values['dac_out'])
            self.serial_handler.send_serial(ord('X'), 2, values['filter_out'])
            self.serial_handler.send_serial(ord('X'), 3, values['velocity_enable'])
            
            print("Mixer values sent:", values)
        except Exception as e:
            print("Error sending mixer values:", e)

    def get_values(self):
        """Return current values of all controls"""
        return {
            'dac_out': int(self.dac_slider.get()),
            'filter_out': int(self.filter_slider.get()),
            'velocity_enable': int(self.velocity_switch.get())
        }

    def set_values(self, values):
        """Set values for all controls"""
        try:
            if 'dac_out' in values:
                self.dac_slider.set(values['dac_out'])
            if 'filter_out' in values:
                self.filter_slider.set(values['filter_out'])
            if 'velocity_enable' in values:
                self.velocity_switch.select() if values['velocity_enable'] else self.velocity_switch.deselect()
            self.update_labels()
        except Exception as e:
            print("Error setting mixer values:", e)