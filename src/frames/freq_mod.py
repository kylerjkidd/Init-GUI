# src/frames/freq_mod.py
import customtkinter
import tkinter
import time
from utils.logger import logger, LogLevel

class FreqModFrame(customtkinter.CTkFrame):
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
        """Create frame for FM sliders"""
        control_frame = customtkinter.CTkFrame(self)
        control_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        control_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Vertical sliders
        slider_configs = [
            ("fm1_index_slider", "Index = ", "1.5", "fm1_index_label"),
            ("fm1_ratio_slider", "Ratio = ", "2.0", "fm1_ratio_label"),
            ("fm2_index_slider", "Index = ", "1.5", "fm2_index_label"),
            ("fm2_ratio_slider", "Ratio = ", "2.0", "fm2_ratio_label")
        ]

        for idx, (slider_name, label_text, initial_value, label_name) in enumerate(slider_configs):
            slider = customtkinter.CTkSlider(
                control_frame,
                from_=0,
                to=42 if "index" in slider_name else 30,
                number_of_steps=42 if "index" in slider_name else 30,
                orientation="vertical",
                command=self.update_labels,
                height=150
            )
            slider.grid(row=0, column=idx, padx=5, pady=(5, 0), sticky="ns")
            setattr(self, slider_name, slider)

            slider.set(15 if "index" in slider_name else 6)  # Set default value

            # Add FM1/FM2 group labels
            if idx == 0 or idx == 2:
                group_label = customtkinter.CTkLabel(
                    control_frame,
                    text=f"FM Oscillator {idx//2 + 1}",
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
            setattr(self, label_name, label)

    def _create_switch_frame(self):
        """Create frame for enable switches"""
        switch_frame = customtkinter.CTkFrame(self)
        switch_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        switch_frame.grid_columnconfigure((0, 1), weight=1)

        switches = [
            ("FM1", "fm1_switch"),
            ("FM2", "fm2_switch")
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
                text=f"Enable {text}",
                anchor="w"
            )
            label.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            setattr(self, switch_name, switch)

    def update_labels(self, _=None):
        """Update all slider labels"""
        def calculate_mod_index(value):
            if value <= 20:  # 0-2 range with 0.10 steps
                return round(value * 0.10, 2)
            elif value <= 32:  # 2-5 range with 0.25 steps
                return round(2 + (value - 20) * 0.25, 2)
            else:  # 5-10 range with 0.50 steps
                return round(5 + (value - 32) * 0.50, 2)

        # FM1 labels
        fm1_index = calculate_mod_index(self.fm1_index_slider.get())
        self.fm1_index_label.configure(
            text=f"Index = {fm1_index:.2f}"
        )
        self.fm1_ratio_label.configure(
            text=f"Ratio = {(0.25 * self.fm1_ratio_slider.get() + 0.5):.2f}"
        )

        # FM2 labels
        fm2_index = calculate_mod_index(self.fm2_index_slider.get())
        self.fm2_index_label.configure(
            text=f"Index = {fm2_index:.2f}"
        )
        self.fm2_ratio_label.configure(
            text=f"Ratio = {(0.25 * self.fm2_ratio_slider.get() + 0.5):.2f}"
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
            
            self.serial_handler.send_serial(ord('Z'), ord('1'), values['fm1_enable'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('Z'), ord('2'), values['fm1_index'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('Z'), ord('3'), values['fm1_ratio'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('Z'), ord('4'), values['fm2_enable'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('Z'), ord('5'), values['fm2_index'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('Z'), ord('6'), values['fm2_ratio'])
            time.sleep(0.01)  # delay 10ms
            
            self.serial_handler.send_serial(ord('S'), ord('5'), 0)  # enable responses
            
            print("Frequency modulation values sent:", values)
            logger.info("Sent Frequency Modulation values: " + str(values))
        except Exception as e:
            print("Error sending frequency modulation values:", e)
            logger.error("Error sending frequency modulation values: " + str(e))

    def get_values(self):
        """Return current values of all controls"""
        return {
            'fm1_index': int(self.fm1_index_slider.get()),
            'fm1_ratio': int(self.fm1_ratio_slider.get()),
            'fm2_index': int(self.fm2_index_slider.get()),
            'fm2_ratio': int(self.fm2_ratio_slider.get()),
            'fm1_enable': int(self.fm1_switch.get()),
            'fm2_enable': int(self.fm2_switch.get())
        }
    
    def set_values(self, settings):
        """Update FM UI components with received values"""
        self.fm1_index_slider.set(settings['fm1_index'])
        self.fm1_index_slider.update()
        
        self.fm1_ratio_slider.set(settings['fm1_ratio'])
        self.fm1_ratio_slider.update()
        
        self.fm2_index_slider.set(settings['fm2_index'])
        self.fm2_index_slider.update()
        
        self.fm2_ratio_slider.set(settings['fm2_ratio'])
        self.fm2_ratio_slider.update()
        
        self.fm1_switch.select() if settings['fm1_enable'] else self.fm1_switch.deselect()
        self.fm2_switch.select() if settings['fm2_enable'] else self.fm2_switch.deselect()
        
        self.update_labels()