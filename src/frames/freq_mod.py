# src/frames/freq_mod.py
import customtkinter
import tkinter

class FreqModFrame(customtkinter.CTkFrame):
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
        """Create the FM header with title and submit button"""
        header_frame = customtkinter.CTkFrame(self)
        header_frame.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        header_frame.grid_columnconfigure((0, 1), weight=1)

        self.label = customtkinter.CTkLabel(
            header_frame, 
            text="FREQUENCY MODULATION",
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
        """Create frame for sliders"""
        control_frame = customtkinter.CTkFrame(self)
        control_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        control_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Create FM1 and FM2 sliders
        slider_configs = [
            ("fm1_intensity_slider", "Int = ", "000"),
            ("fm1_harmonic_slider", "Harm = ", "000"),
            ("fm2_intensity_slider", "Int = ", "000"),
            ("fm2_harmonic_slider", "Harm = ", "000")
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

            # Add FM1/FM2 group labels
            if idx == 0 or idx == 2:
                group_label = customtkinter.CTkLabel(
                    control_frame,
                    text=f"FM{idx//2 + 1}",
                    font=("Helvetica", 12, "bold")
                )
                group_label.grid(row=2, column=idx, columnspan=2, pady=(0, 5))

            label = customtkinter.CTkLabel(
                control_frame,
                text=f"{label_text}{initial_value}",
                width=80,
                anchor="center"
            )
            label.grid(row=1, column=idx, padx=5, pady=(0, 5))
            setattr(self, f"{slider_name.split('_')[0]}_label", label)

    def _create_switch_frame(self):
        """Create frame for enable switches"""
        switch_frame = customtkinter.CTkFrame(self)
        switch_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        switch_frame.grid_columnconfigure((0, 1), weight=1)

        # Create switches in a horizontal layout with containers
        switches = [
            ("FM1", "fm1_switch"),
            ("FM2", "fm2_switch")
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
                text=f"Enable {text}",
                anchor="w"
            )
            label.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            setattr(self, switch_name, switch)

    def update_labels(self, _=None):
        """Update all slider labels"""
        self.fm1_intensity_label.configure(text=f"Int = {int(self.fm1_intensity_slider.get()):03d}")
        self.fm1_harmonic_label.configure(text=f"Harm = {int(self.fm1_harmonic_slider.get()):03d}")
        self.fm2_intensity_label.configure(text=f"Int = {int(self.fm2_intensity_slider.get()):03d}")
        self.fm2_harmonic_label.configure(text=f"Harm = {int(self.fm2_harmonic_slider.get()):03d}")

    def submit(self):
        """Handle submit button click"""
        if not self.serial_handler:
            print("No serial handler connected")
            return

        values = self.get_values()
        
        try:
            self.serial_handler.send_serial(ord('M'), 1, values['fm1_intensity'])
            self.serial_handler.send_serial(ord('M'), 2, values['fm1_harmonic'])
            self.serial_handler.send_serial(ord('M'), 3, values['fm2_intensity'])
            self.serial_handler.send_serial(ord('M'), 4, values['fm2_harmonic'])
            self.serial_handler.send_serial(ord('M'), 5, values['fm1_enable'])
            self.serial_handler.send_serial(ord('M'), 6, values['fm2_enable'])
            
            print("Frequency modulation values sent:", values)
        except Exception as e:
            print("Error sending frequency modulation values:", e)

    def get_values(self):
        """Return current values of all controls"""
        return {
            'fm1_intensity': int(self.fm1_intensity_slider.get()),
            'fm1_harmonic': int(self.fm1_harmonic_slider.get()),
            'fm2_intensity': int(self.fm2_intensity_slider.get()),
            'fm2_harmonic': int(self.fm2_harmonic_slider.get()),
            'fm1_enable': int(self.fm1_switch.get()),
            'fm2_enable': int(self.fm2_switch.get())
        }

    def set_values(self, values):
        """Set values for all controls"""
        try:
            if 'fm1_intensity' in values:
                self.fm1_intensity_slider.set(values['fm1_intensity'])
            if 'fm1_harmonic' in values:
                self.fm1_harmonic_slider.set(values['fm1_harmonic'])
            if 'fm2_intensity' in values:
                self.fm2_intensity_slider.set(values['fm2_intensity'])
            if 'fm2_harmonic' in values:
                self.fm2_harmonic_slider.set(values['fm2_harmonic'])
            if 'fm1_enable' in values:
                self.fm1_switch.select() if values['fm1_enable'] else self.fm1_switch.deselect()
            if 'fm2_enable' in values:
                self.fm2_switch.select() if values['fm2_enable'] else self.fm2_switch.deselect()
            self.update_labels()
        except Exception as e:
            print("Error setting frequency modulation values:", e)