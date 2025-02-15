# src/frames/vca.py
import customtkinter
import tkinter

class VCAFrame(customtkinter.CTkFrame):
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
        """Create the VCA header with title and submit button"""
        header_frame = customtkinter.CTkFrame(self)
        header_frame.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        header_frame.grid_columnconfigure((0, 1), weight=1)

        self.label = customtkinter.CTkLabel(
            header_frame, 
            text="VCA",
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
        """Create frame for sliders and CV source selection"""
        control_frame = customtkinter.CTkFrame(self)
        control_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        control_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # CV Intensity slider
        self.cv_intensity_slider = customtkinter.CTkSlider(
            control_frame,
            from_=0,
            to=255,
            number_of_steps=255,
            orientation="vertical",
            command=self.update_labels,
            height=150
        )
        self.cv_intensity_slider.grid(row=0, column=0, padx=5, pady=(5, 0), sticky="ns")
        
        # Offset slider
        self.offset_slider = customtkinter.CTkSlider(
            control_frame,
            from_=0,
            to=255,
            number_of_steps=255,
            orientation="vertical",
            command=self.update_labels,
            height=150
        )
        self.offset_slider.grid(row=0, column=1, padx=5, pady=(5, 0), sticky="ns")

        # CV Source section with label
        cv_frame = customtkinter.CTkFrame(control_frame)
        cv_frame.grid(row=0, column=2, padx=5, pady=5, sticky="n")
        
        cv_label = customtkinter.CTkLabel(
            cv_frame,
            text="CV Source",
            anchor="center"
        )
        cv_label.grid(row=0, column=0, padx=5, pady=(0, 5))

        self.cv_source_var = customtkinter.StringVar(value="OFF")
        self.cv_source_combo = customtkinter.CTkComboBox(
            cv_frame,
            values=["OFF", "LFO", "ENV"],
            variable=self.cv_source_var,
            width=120,
            height=30
        )
        self.cv_source_combo.grid(row=1, column=0, padx=5, pady=0)

        # Slider labels
        self.cv_intensity_label = customtkinter.CTkLabel(
            control_frame,
            text="CV = 000",
            width=80,
            anchor="center"
        )
        self.cv_intensity_label.grid(row=1, column=0, padx=5, pady=(0, 5))

        self.offset_label = customtkinter.CTkLabel(
            control_frame,
            text="Off = 000",
            width=80,
            anchor="center"
        )
        self.offset_label.grid(row=1, column=1, padx=5, pady=(0, 5))

    def _create_switch_frame(self):
        """Create frame for bypass switch"""
        switch_frame = customtkinter.CTkFrame(self)
        switch_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        switch_frame.grid_columnconfigure(0, weight=1)

        switch_container = customtkinter.CTkFrame(switch_frame)
        switch_container.grid(row=0, column=0, padx=5, pady=5)

        # Bypass VCA switch
        self.bypass_switch = customtkinter.CTkSwitch(
            switch_container,
            text="Bypass VCA",
            offvalue=0,
            onvalue=1
        )
        self.bypass_switch.grid(row=0, column=0, padx=10, pady=2)

    def update_labels(self, _=None):
        """Update all slider labels"""
        self.cv_intensity_label.configure(text=f"CV = {int(self.cv_intensity_slider.get()):03d}")
        self.offset_label.configure(text=f"Off = {int(self.offset_slider.get()):03d}")

    def submit(self):
        """Handle submit button click"""
        if not self.serial_handler:
            print("No serial handler connected")
            return

        values = self.get_values()
        
        try:
            self.serial_handler.send_serial(ord('V'), 1, values['cv_intensity'])
            self.serial_handler.send_serial(ord('V'), 2, values['offset'])
            self.serial_handler.send_serial(ord('V'), 3, values['cv_source'])
            self.serial_handler.send_serial(ord('V'), 4, values['bypass'])
            
            print("VCA values sent:", values)
        except Exception as e:
            print("Error sending VCA values:", e)

    def get_values(self):
        """Return current values of all controls"""
        # Map CV source string to integer value
        cv_source_map = {"OFF": 0, "LFO": 1, "ENV": 2}
        return {
            'cv_intensity': int(self.cv_intensity_slider.get()),
            'offset': int(self.offset_slider.get()),
            'cv_source': cv_source_map[self.cv_source_var.get()],
            'bypass': int(self.bypass_switch.get())
        }

    def set_values(self, values):
        """Set values for all controls"""
        try:
            if 'cv_intensity' in values:
                self.cv_intensity_slider.set(values['cv_intensity'])
            if 'offset' in values:
                self.offset_slider.set(values['offset'])
            if 'cv_source' in values:
                # Map integer value back to string
                cv_source_map = {0: "OFF", 1: "LFO", 2: "ENV"}
                self.cv_source_var.set(cv_source_map[values['cv_source']])
            if 'bypass' in values:
                self.bypass_switch.select() if values['bypass'] else self.bypass_switch.deselect()
            self.update_labels()
        except Exception as e:
            print("Error setting VCA values:", e)