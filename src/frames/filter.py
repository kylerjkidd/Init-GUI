# src/frames/filter.py
import customtkinter
import tkinter

class FilterFrame(customtkinter.CTkFrame):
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
        """Create the filter header with title and submit button"""
        header_frame = customtkinter.CTkFrame(self)
        header_frame.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        header_frame.grid_columnconfigure((0, 1), weight=1)

        self.label = customtkinter.CTkLabel(
            header_frame, 
            text="LOW PASS FILTER",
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
        control_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Vertical sliders
        slider_configs = [
            ("cutoff_slider", "Cut = ", "127"),
            ("resonance_slider", "Res = ", "127"),
            ("cv_intensity_slider", "CV = ", "127")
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

        # CV Source combo box
        cv_frame = customtkinter.CTkFrame(control_frame)
        cv_frame.grid(row=0, column=3, padx=5, pady=5, sticky="n")
        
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

    def update_labels(self, _=None):
        """Update all slider labels"""
        self.cutoff_label.configure(
            text=f"Cut = {int(self.cutoff_slider.get()):03d}"
        )
        self.resonance_label.configure(
            text=f"Res = {int(self.resonance_slider.get()):03d}"
        )
        self.cv_intensity_label.configure(
            text=f"CV = {int(self.cv_intensity_slider.get()):03d}"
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
            self.serial_handler.send_serial(ord('F'), 1, values['cutoff'])
            self.serial_handler.send_serial(ord('F'), 2, values['resonance'])
            self.serial_handler.send_serial(ord('F'), 3, values['cv_intensity'])
            self.serial_handler.send_serial(ord('F'), 4, values['cv_source'])
            
            print("Filter values sent:", values)
        except Exception as e:
            print("Error sending filter values:", e)

    def get_values(self):
        """Return current values of all controls"""
        # Map CV source string to integer value
        cv_source_map = {"OFF": 0, "LFO": 1, "ENV": 2}
        
        return {
            'cutoff': int(self.cutoff_slider.get()),
            'resonance': int(self.resonance_slider.get()),
            'cv_intensity': int(self.cv_intensity_slider.get()),
            'cv_source': cv_source_map[self.cv_source_var.get()]
        }