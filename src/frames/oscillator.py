# src/frames/oscillator.py
import customtkinter
import tkinter
import time
from utils.logger import logger, LogLevel

class OscillatorFrame(customtkinter.CTkFrame):
    def __init__(self, master, title, serial_handler=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.serial_handler = serial_handler
        self.title = title
        
        # Configure grid
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure((0, 1, 2), weight=0)

        # Create components
        self._create_header()
        self._create_control_frame()
        self._create_horizontal_slider_frame()

    def _create_header(self):
        """Create the oscillator header/title"""
        header_frame = customtkinter.CTkFrame(self)
        header_frame.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        header_frame.grid_columnconfigure((0, 1), weight=1)

        self.label = customtkinter.CTkLabel(
            header_frame, 
            text=self.title, 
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
        control_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Semitone slider
        self.semitone_slider = customtkinter.CTkSlider(
            control_frame,
            from_=0,
            to=24,
            number_of_steps=24,
            orientation="vertical",
            command=self.update_labels,
            height=150
        )
        self.semitone_slider.grid(row=0, column=0, padx=5, pady=(5, 0), sticky="ns")

        # Detune slider
        self.detune_slider = customtkinter.CTkSlider(
            control_frame,
            from_=0,
            to=200,
            number_of_steps=200,
            orientation="vertical",
            command=self.update_labels,
            height=150
        )
        self.detune_slider.grid(row=0, column=1, padx=5, pady=(5, 0), sticky="ns")

        # Waveform section with label
        wave_frame = customtkinter.CTkFrame(control_frame)
        wave_frame.grid(row=0, column=2, padx=5, pady=5, sticky="n")
        
        wave_label = customtkinter.CTkLabel(
            wave_frame,
            text="Waveform",
            anchor="center"
        )
        wave_label.grid(row=0, column=0, padx=5, pady=(0, 5))

        self.waveform_var = customtkinter.StringVar(value="SAWTOOTH")
        self.waveform_combo = customtkinter.CTkComboBox(
            wave_frame,
            values=["OFF", "SINE", "PWM", "TRIANGLE", "SAWTOOTH", "TRAPEZOID", "TRI-SAW"],
            variable=self.waveform_var,
            width=120,
            height=30
        )
        self.waveform_combo.grid(row=1, column=0, padx=5, pady=0)

        # Slider labels
        self.semitone_label = customtkinter.CTkLabel(control_frame, text="Semi = 0", width=80, anchor="center")
        self.semitone_label.grid(row=1, column=0, padx=5, pady=(0, 5))

        self.detune_label = customtkinter.CTkLabel(control_frame, text="Det = 0", width=80, anchor="center")
        self.detune_label.grid(row=1, column=1, padx=5, pady=(0, 5))

    def _create_horizontal_slider_frame(self):
        """Create frame for horizontal sliders (volume, phase, and duty)"""
        slider_frame = customtkinter.CTkFrame(self)
        slider_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=(0, 5))
        slider_frame.grid_columnconfigure(1, weight=1)

        # Volume slider
        self.volume_label = customtkinter.CTkLabel(slider_frame, text="Volume", width=50)
        self.volume_label.grid(row=0, column=0, padx=(5, 0), pady=2)
        
        self.volume_slider = customtkinter.CTkSlider(
            slider_frame,
            from_=0,
            to=63,
            number_of_steps=63,
            command=self.update_labels
        )
        self.volume_slider.grid(row=0, column=1, padx=5, pady=2, sticky="ew")
        self.volume_slider.set(39)  # Set initial value
        
        self.volume_value = customtkinter.CTkLabel(slider_frame, text="61%", width=40)
        self.volume_value.grid(row=0, column=2, padx=(0, 5), pady=2)

        # Phase slider
        self.phase_label = customtkinter.CTkLabel(slider_frame, text="Phase", width=50)
        self.phase_label.grid(row=1, column=0, padx=(5, 0), pady=2)
        
        self.phase_slider = customtkinter.CTkSlider(
            slider_frame,
            from_=0,
            to=180,
            number_of_steps=180,
            command=self.update_labels
        )
        self.phase_slider.grid(row=1, column=1, padx=5, pady=2, sticky="ew")
        
        degree_sign = u"\u00b0"

        self.phase_value = customtkinter.CTkLabel(slider_frame, text="0"+degree_sign, width=40)
        self.phase_value.grid(row=1, column=2, padx=(0, 5), pady=2)

        # Duty slider
        self.duty_label = customtkinter.CTkLabel(slider_frame, text="Duty/Mix", width=50)
        self.duty_label.grid(row=2, column=0, padx=(5, 0), pady=2)
        
        self.duty_slider = customtkinter.CTkSlider(
            slider_frame,
            from_=0,
            to=99,
            number_of_steps=100,
            command=self.update_labels
        )
        self.duty_slider.grid(row=2, column=1, padx=5, pady=2, sticky="ew")
        
        self.duty_value = customtkinter.CTkLabel(slider_frame, text="50%", width=40)
        self.duty_value.grid(row=2, column=2, padx=(0, 5), pady=2)

    def update_labels(self, _=None):
        """Update all slider labels"""
        degree_sign = u"\u00b0"
        
        self.semitone_label.configure(text=f"Semi = {int(self.semitone_slider.get()-12)}")
        self.detune_label.configure(text=f"Det = {int(self.detune_slider.get()-100)}")
        self.volume_value.configure(text=f"{int(100*self.volume_slider.get()/63)}%")
        self.phase_value.configure(text=f"{int(self.phase_slider.get()-90)}{degree_sign}")
        self.duty_value.configure(text=f"{round((self.duty_slider.get()+1))}%")

    def submit(self):
        """Handle submit button click"""
        if not self.serial_handler:
            print("No serial handler connected")
            return

        # Get frame command based on oscillator number
        frame_command = 'X' if self.title == "OSCILLATOR 1" else 'Y'
        
        # Convert waveform selection to number
        waveform_map = {"OFF": 0, "SINE": 1, "PWM": 2, "TRIANGLE": 3, "SAWTOOTH": 4, "TRAPEZOID": 5, "TRI-SAW": 6}
        
        # Get all current values
        values = {
            'semitone': int(self.semitone_slider.get()),
            'detune': int(self.detune_slider.get()),
            'volume': int(self.volume_slider.get()),
            'phase': int(self.phase_slider.get()),
            'duty': int(self.duty_slider.get()),
            'waveform': waveform_map[self.waveform_var.get()]
        }

        # Send commands through serial handler
        try:
            self.serial_handler.send_serial(ord('S'), ord('5'), 1) # suppress responses until end of frame
            time.sleep(0.01) # delay 10ms

            self.serial_handler.send_serial(ord(frame_command), ord('1'), values['semitone'])
            time.sleep(0.01) # delay 10ms

            self.serial_handler.send_serial(ord(frame_command), ord('2'), values['detune'])
            time.sleep(0.01) # delay 10ms
            
            self.serial_handler.send_serial(ord(frame_command), ord('3'), values['waveform'])
            time.sleep(0.01) # delay 10ms

            self.serial_handler.send_serial(ord(frame_command), ord('4'), values['volume'])
            time.sleep(0.01) # delay 10ms

            self.serial_handler.send_serial(ord(frame_command), ord('5'), values['duty'])
            time.sleep(0.01) # delay 10ms

            self.serial_handler.send_serial(ord(frame_command), ord('6'), values['phase'])
            time.sleep(0.01) # delay 10ms
            
            self.serial_handler.send_serial(ord('S'), ord('5'), 0) # enable responses
            time.sleep(0.01) # delay 10ms

            print(f"Sent {self.title} values:", values)
            logger.info("Sent " + str(self.title) + " values: " + str(values))

        except Exception as e:
            print(f"Error sending {self.title} values:", e)
            logger.error("Error sending " + str(self.title) + " values: " + str(e))

    def get_values(self):
        """Return current values of all controls"""
        waveform_map = {"OFF": 0, "SINE": 1, "PWM": 2, "TRIANGLE": 3, "SAWTOOTH": 4, "TRAPEZOID": 5, "TRI-SAW": 6}
        return {
            'semitone': int(self.semitone_slider.get()),
            'detune': int(self.detune_slider.get()),
            'volume': int(self.volume_slider.get()),
            'phase': int(self.phase_slider.get()),
            'duty': int(self.duty_slider.get()),
            'waveform': waveform_map[self.waveform_var.get()]
        }
        
    def set_values(self, settings):
        """Update oscillator UI components with received values"""
        waveform_map_reverse = {0: "OFF", 1: "SINE", 2: "PWM", 3: "TRIANGLE", 4: "SAWTOOTH", 5: "TRAPEZOID", 6: "TRI-SAW"}

        self.waveform_var.set(waveform_map_reverse[settings['waveform']])

        self.semitone_slider.set(settings['note_offset'])
        self.semitone_slider.update()

        self.detune_slider.set(settings['detune'])
        self.detune_slider.update()

        self.phase_slider.set(settings['phase'])
        self.phase_slider.update()

        self.duty_slider.set(settings['duty_cycle'])
        self.duty_slider.update()

        self.volume_slider.set(settings['volume'])
        self.volume_slider.update()

        self.update_labels()