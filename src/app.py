# src/app.py
import tkinter
import tkinter.messagebox
import customtkinter
import time
from utils.serial_handler import SerialHandler
from utils.logger import logger, LogLevel
from frames.oscillator import OscillatorFrame
from frames.filter import FilterFrame
from frames.lfo import LFOFrame
from frames.envelope import EnvelopeFrame
from frames.vca import VCAFrame
from frames.freq_mod import FreqModFrame
from frames.mixer import MixerFrame

class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        # Initialize serial handler
        self.serial_handler = SerialHandler()
        
        # Set up logging
        logger.set_min_level(LogLevel.INFO)  # Set desired minimum log level
        logger.add_callback(self.log_to_console)

        # Set up main window
        self.setup_window()
        
        # Create main layout
        self.create_sidebar()
        self.create_tabview()
        self.setup_frames()

    def setup_window(self):
        """Configure main window properties"""
        self.title("Init Mixed Signal Synthesizer Configurator")
        
        # Center window on screen
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - 1400) // 2
        y = (screen_height - 700) // 2
        self.geometry(f"{1700}x{850}+{x}+{y}")

        # Configure grid layout
        self.grid_columnconfigure((1, 2, 3), weight=1)
        self.grid_rowconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(3, weight=0)
        self.grid_rowconfigure(4, weight=0)

    def create_tabview(self):
        """Create tabview for multiple pages"""
        self.tabview = customtkinter.CTkTabview(
            self,
            width=140,
            corner_radius=0
        )
        self.tabview.grid(
            row=0,
            column=1,
            columnspan=3,
            rowspan=3,
            padx=(20, 20),
            pady=(20, 20),
            sticky="nsew"
        )

        # Add tabs
        self.tab_1 = self.tabview.add("Synthesizer")
        self.tab_3 = self.tabview.add("Sequencer")  # New sequencer tab
        self.tab_2 = self.tabview.add("Settings")

        # Configure grid for tabs
        self.tab_1.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.tab_1.grid_rowconfigure((0, 1), weight=1)
        
        # Configure sequencer tab grid
        self.tab_3.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.tab_3.grid_rowconfigure((0, 1, 2), weight=1)
        
        self.tab_2.grid_columnconfigure(0, weight=1)
        self.tab_2.grid_rowconfigure((0, 1, 2), weight=0)

        # Create scrollable frame in first tab
        self.scrollbarframe = customtkinter.CTkScrollableFrame(
            self.tab_1,
            corner_radius=0,
            fg_color="transparent"
        )
        self.scrollbarframe.grid(
            row=0,
            column=0,
            columnspan=4,
            rowspan=2,
            padx=(10, 10),
            pady=(10, 10),
            sticky="nsew"
        )

        # Configure scrollable frame grid
        self.scrollbarframe.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.scrollbarframe.grid_columnconfigure(8, weight=0)
        self.scrollbarframe.grid_rowconfigure((0, 1), weight=1)
        self.scrollbarframe.grid_rowconfigure(2, weight=0)

        # Add content to sequencer tab
        self.setup_sequencer_tab()

        # Add content to settings tab
        self.setup_settings_tab()

    def setup_sequencer_tab(self):
        """Set up content for the Sequencer tab"""
        # Create main frame for sequencer
        self.sequencer_frame = customtkinter.CTkFrame(self.tab_3)
        self.sequencer_frame.grid(
            row=0,
            column=0,
            columnspan=4,
            padx=20,
            pady=20,
            sticky="nsew"
        )

        # Sequencer title
        self.sequencer_label = customtkinter.CTkLabel(
            self.sequencer_frame,
            text="Step Sequencer",
            font=customtkinter.CTkFont(size=16, weight="bold")
        )
        self.sequencer_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        # Create grid for step buttons (4x16 grid for 16 steps)
        self.step_buttons = []
        for row in range(4):  # 4 voices/rows
            row_buttons = []
            for col in range(16):  # 16 steps
                button = customtkinter.CTkButton(
                    self.sequencer_frame,
                    text="",
                    width=40,
                    height=40,
                    fg_color="transparent",
                    border_width=2,
                    command=lambda r=row, c=col: self.toggle_step(r, c)
                )
                button.grid(row=row+1, column=col, padx=2, pady=2)
                row_buttons.append({"button": button, "active": False})
            self.step_buttons.append(row_buttons)

        # Transport controls
        self.transport_frame = customtkinter.CTkFrame(self.sequencer_frame)
        self.transport_frame.grid(row=5, column=0, columnspan=16, pady=(20, 10), sticky="ew")

        # Play button
        self.play_button = customtkinter.CTkButton(
            self.transport_frame,
            text="Play",
            width=100,
            command=self.toggle_playback
        )
        self.play_button.grid(row=0, column=0, padx=10, pady=10)

        # Stop button
        self.stop_button = customtkinter.CTkButton(
            self.transport_frame,
            text="Stop",
            width=100,
            command=self.stop_sequence
        )
        self.stop_button.grid(row=0, column=1, padx=10, pady=10)

        # Tempo slider
        self.tempo_label = customtkinter.CTkLabel(
            self.transport_frame,
            text="Tempo (BPM):"
        )
        self.tempo_label.grid(row=0, column=2, padx=(20, 10), pady=10)

        self.tempo_slider = customtkinter.CTkSlider(
            self.transport_frame,
            from_=40,
            to=240,
            number_of_steps=200,
            width=200
        )
        self.tempo_slider.grid(row=0, column=3, padx=10, pady=10)
        self.tempo_slider.set(120)  # Default tempo

    def toggle_step(self, row, col):
        """Toggle step button state"""
        button_info = self.step_buttons[row][col]
        button_info["active"] = not button_info["active"]
        button_info["button"].configure(
            fg_color=("gray75", "gray25") if button_info["active"] else "transparent"
        )

    def toggle_playback(self):
        """Toggle sequence playback"""
        # Implementation for starting/stopping sequence playback
        pass

    def stop_sequence(self):
        """Stop sequence playback"""
        # Implementation for stopping sequence
        pass

    def setup_settings_tab(self):
            """Set up content for the Settings tab"""
            # MIDI Settings Section
            self.midi_label = customtkinter.CTkLabel(
                self.tab_2,
                text="MIDI Settings",
                font=customtkinter.CTkFont(size=16, weight="bold")
            )
            self.midi_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

            # MIDI Channel Selection
            self.midi_channel_frame = customtkinter.CTkFrame(self.tab_2)
            self.midi_channel_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")
            
            self.midi_channel_label = customtkinter.CTkLabel(
                self.midi_channel_frame,
                text="MIDI Channel:"
            )
            self.midi_channel_label.grid(row=0, column=0, padx=10, pady=10)
            
            self.midi_channel_menu = customtkinter.CTkOptionMenu(
                self.midi_channel_frame,
                values=[str(i) for i in range(1, 17)],
                width=100
            )
            self.midi_channel_menu.grid(row=0, column=1, padx=10, pady=10)
            self.midi_channel_menu.set("1")

            # System Settings Section
            self.system_label = customtkinter.CTkLabel(
                self.tab_2,
                text="System Settings",
                font=customtkinter.CTkFont(size=16, weight="bold")
            )
            self.system_label.grid(row=2, column=0, padx=20, pady=(20, 10), sticky="w")

            # Create frame for system settings
            self.system_frame = customtkinter.CTkFrame(self.tab_2)
            self.system_frame.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="ew")

            # Add various system settings (checkboxes, sliders, etc.)
            self.auto_connect_checkbox = customtkinter.CTkCheckBox(
                self.system_frame,
                text="Auto-connect on startup"
            )
            self.auto_connect_checkbox.grid(row=0, column=0, padx=20, pady=10, sticky="w")

            self.debug_mode_checkbox = customtkinter.CTkCheckBox(
                self.system_frame,
                text="Enable debug mode"
            )
            self.debug_mode_checkbox.grid(row=1, column=0, padx=20, pady=10, sticky="w")

            # Add Submit Settings button
            self.submit_settings_button = customtkinter.CTkButton(
                self.system_frame,
                text="Save Settings",
                command=self.submit_settings,
                fg_color="transparent",
                border_width=2,
                text_color=("gray10", "#DCE4EE"),
                width=200
            )
            self.submit_settings_button.grid(row=2, column=0, padx=20, pady=(10, 20), sticky="w")

            # Configure tab grid to push console to bottom
            self.tab_2.grid_rowconfigure(8, weight=1)  # Add empty row with weight to push console down
            
            # Console Section
            self.console_label = customtkinter.CTkLabel(
                self.tab_2,
                text="Console Output",
                font=customtkinter.CTkFont(size=16, weight="bold")
            )
            self.console_label.grid(row=9, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="w")

            # Console frame
            self.console_frame = customtkinter.CTkFrame(self.tab_2)
            self.console_frame.grid(
                row=10,
                column=0,
                columnspan=2,  # Span both columns to match entry + button width
                padx=20,
                pady=(0, 10),
                sticky="nsew"
            )
            self.console_frame.grid_columnconfigure(0, weight=1)  # Make console frame expandable
            
            # Add text widget for console output
            self.console_output = customtkinter.CTkTextbox(
                self.console_frame,
                height=150,
                wrap="word"
            )
            self.console_output.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
            
            # Make the text widget read-only
            self.console_output.configure(state="disabled")

            # Command Entry Section
            # Configure grid for command entry row
            self.tab_2.grid_columnconfigure(0, weight=1)  # Make entry box expand
            self.tab_2.grid_columnconfigure(1, weight=0)  # Keep button at natural width

            self.entry = customtkinter.CTkEntry(
                self.tab_2,
                placeholder_text="Manual Command Entry"
            )
            self.entry.grid(
                row=11,
                column=0,
                padx=(20, 10),
                pady=(0, 20),
                sticky="ew"
            )

            self.main_button_1 = customtkinter.CTkButton(
                master=self.tab_2,
                text="SEND SERIAL COMMAND",
                fg_color="transparent",
                border_width=2,
                text_color=("gray10", "#DCE4EE"),
                command=self.send_manual_command,
                width=200  # Fixed width for the button
            )
            self.main_button_1.grid(
                row=11,
                column=1,
                padx=(0, 20),
                pady=(0, 20),
                sticky="e"
            )

    def submit_settings(self):
        """Handle settings submission"""
        if not self.serial_handler.ser:
            print("No serial connection available")
            logger.error("No serial connection available")
            return
            
        try:
            # Get MIDI channel
            midi_channel = int(self.midi_channel_menu.get())
            
            # Get checkbox states
            auto_connect = self.auto_connect_checkbox.get()
            debug_mode = self.debug_mode_checkbox.get()
            
            # Send settings to serial handler
            # Example command format: 'S' for settings, followed by specific setting IDs
            self.serial_handler.send_serial(ord('S'), ord('1'), midi_channel)  # MIDI channel
            self.serial_handler.send_serial(ord('S'), ord('2'), 1 if auto_connect else 0)  # Auto-connect setting
            self.serial_handler.send_serial(ord('S'), ord('3'), 1 if debug_mode else 0)  # Debug mode setting
            
            print("Settings updated successfully")
            logger.info("Settings updated successfully")
            
        except Exception as e:
            print(f"Error updating settings: {e}")
            logger.error(f"Error updating settings: {e}")

    def create_sidebar(self):
        """Create and configure sidebar"""
        self.sidebar_frame = customtkinter.CTkFrame(self, width=140, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=11, sticky="nsew")
        
        # Logo
        self.logo_label = customtkinter.CTkLabel(
            self.sidebar_frame, 
            text="Init Synthesizer", 
            font=customtkinter.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Serial port controls
        self.setup_serial_controls()
        
        # Add a separator label
        self.separator_label = customtkinter.CTkLabel(
            self.sidebar_frame,
            text="─" * 20,  # Create a line with dashes
            font=customtkinter.CTkFont(size=12)
        )
        self.separator_label.grid(row=4, column=0, padx=20, pady=(10, 10))
        
        # Preset controls
        self.setup_preset_controls()
        
        # Add another separator
        self.separator_label2 = customtkinter.CTkLabel(
            self.sidebar_frame,
            text="─" * 20,
            font=customtkinter.CTkFont(size=12)
        )
        self.separator_label2.grid(row=11, column=0, padx=20, pady=(10, 10))
        
        # Appearance controls
        self.setup_appearance_controls()

    def setup_serial_controls(self):
        """Set up serial port connection controls"""
        self.sidebar_button_1 = customtkinter.CTkButton(
            self.sidebar_frame, 
            text="Scan Serial Ports", 
            command=self.scan_ports
        )
        self.sidebar_button_1.grid(row=1, column=0, padx=20, pady=10)

        self.port_values = self.serial_handler.get_com_ports()
        self.combobox_1 = customtkinter.CTkComboBox(
            self.sidebar_frame, 
            values=self.port_values
        )
        self.combobox_1.grid(row=2, column=0, padx=20, pady=(10, 10))

        if self.port_values:  # Check if there are any available ports
            self.combobox_1.set(self.port_values[0])  # Set first available port as default
        else:
            self.combobox_1.set("Scan ports...")  # Prompt to scan if no ports available

        self.sidebar_button_2 = customtkinter.CTkButton(
            self.sidebar_frame, 
            text="Connect",
            command=self.connect_port
        )
        self.sidebar_button_2.grid(row=3, column=0, padx=20, pady=10)

    def create_main_area(self):
        """Create scrollable main area"""
        self.scrollbarframe = customtkinter.CTkScrollableFrame(
            self, 
            corner_radius=0,
            fg_color="transparent"
        )
        self.scrollbarframe.grid(
            row=0, 
            column=1, 
            columnspan=3,
            rowspan=3,
            padx=(20, 20),
            pady=(20, 20),
            sticky="nsew"
        )
        
        # Configure grid
        self.scrollbarframe.grid_columnconfigure((0,1,2,3), weight=1)
        self.scrollbarframe.grid_columnconfigure(8, weight=0)
        self.scrollbarframe.grid_rowconfigure((0,1), weight=1)
        self.scrollbarframe.grid_rowconfigure(2, weight=0)

    def setup_frames(self):
        """Create and arrange all synthesizer control frames"""
        # Oscillator 1
        self.oscillator1 = OscillatorFrame(
            self.scrollbarframe,
            "OSCILLATOR 1",
            serial_handler=self.serial_handler
        )
        self.oscillator1.grid(row=0, column=0, padx=(20, 0), pady=(20, 0), sticky="nsew")

        # Oscillator 2
        self.oscillator2 = OscillatorFrame(
            self.scrollbarframe,
            "OSCILLATOR 2",
            serial_handler=self.serial_handler
        )
        self.oscillator2.grid(row=0, column=1, padx=(20, 0), pady=(20, 0), sticky="nsew")

        # Filter
        self.filter = FilterFrame(
            self.scrollbarframe,
            serial_handler=self.serial_handler
        )
        self.filter.grid(row=0, column=2, columnspan=2, padx=(20, 10), pady=(20, 0), sticky="nsew")

        # LFO Frame
        self.lfo = LFOFrame(
            self.scrollbarframe,
            serial_handler=self.serial_handler
        )
        self.lfo.grid(row=0, column=4, columnspan=1, padx=(10, 20), pady=(20, 0), sticky="nsew")
        
        # Envelope Frame
        self.envelope = EnvelopeFrame(
            self.scrollbarframe,
            serial_handler=self.serial_handler
        )
        self.envelope.grid(row=1, column=0, columnspan=1, padx=(20, 0), pady=(20, 0), sticky="nsew")
        
        # VCA Frame
        self.vca = VCAFrame(
            self.scrollbarframe,
            serial_handler=self.serial_handler
        )
        self.vca.grid(row=1, column=1, columnspan=1, padx=(20, 0), pady=(20, 0), sticky="nsew")
        
        # Frequency Modulation Frame
        self.freq_mod = FreqModFrame(
            self.scrollbarframe,
            serial_handler=self.serial_handler
        )
        self.freq_mod.grid(row=1, column=2, columnspan=2, padx=(20, 10), pady=(20, 0), sticky="nsew")
        
        # Mixer Frame
        self.mixer = MixerFrame(
            self.scrollbarframe,
            serial_handler=self.serial_handler
        )
        self.mixer.grid(row=1, column=4, columnspan=1, padx=(10, 20), pady=(20, 0), sticky="nsew")

    def setup_appearance_controls(self):
        """Set up appearance and scaling controls"""
        # Appearance mode selection
        self.appearance_mode_label = customtkinter.CTkLabel(
            self.sidebar_frame,
            text="Appearance Mode:",
            anchor="w"
        )
        self.appearance_mode_label.grid(row=12, column=0, padx=20, pady=(10, 0))
        
        self.appearance_mode_menu = customtkinter.CTkOptionMenu(
            self.sidebar_frame,
            values=["Light", "Dark", "System"],
            command=self.change_appearance_mode_event
        )
        self.appearance_mode_menu.grid(row=13, column=0, padx=20, pady=(10, 10))
        
        # UI Scaling selection
        self.scaling_label = customtkinter.CTkLabel(
            self.sidebar_frame,
            text="UI Scaling:",
            anchor="w"
        )
        self.scaling_label.grid(row=14, column=0, padx=20, pady=(10, 0))
        
        self.scaling_menu = customtkinter.CTkOptionMenu(
            self.sidebar_frame,
            values=["70%", "80%", "90%", "100%", "110%", "120%"],
            command=self.change_scaling_event
        )
        self.scaling_menu.grid(row=15, column=0, padx=20, pady=(10, 20))

    def save_preset(self):
        """Save current settings as a preset"""
        if not self.serial_handler.ser:
            print("No serial connection available")
            logger.error("No serial connection available")

            return
        
        # Convert waveform selection to number
        preset_map = {"Preset Slot 1": 0, "Preset Slot 2": 1, "Preset Slot 3": 2, "Preset Slot 4": 3, "Preset Slot 5": 4}
            
        try:
            # Send preset save command
            self.serial_handler.send_serial(ord('P'), ord('1'), preset_map[self.preset_combobox.get()]) 
            print("Preset saved to slot", preset_map[self.preset_combobox.get()])
            logger.info("Preset saved to slot " + str(preset_map[self.preset_combobox.get()]))
        except Exception as e:
            print("Error saving preset:", e)   
            logger.error("Error saving preset: " + str(e))

    def load_preset(self):
        """Load selected preset settings"""
        if not self.serial_handler.ser:
            print("No serial connection available")
            logger.error("No serial connection available")
            return
        
        # Convert waveform selection to number
        preset_map = {"Preset Slot 1": 0, "Preset Slot 2": 1, "Preset Slot 3": 2, "Preset Slot 4": 3, "Preset Slot 5": 4}

        try:
            # Send preset load command
            self.serial_handler.send_serial(ord('P'), ord('2'), preset_map[self.preset_combobox.get()]) 
            print("Preset loaded from slot", preset_map[self.preset_combobox.get()])
            logger.info("Preset loaded from slot " + str(preset_map[self.preset_combobox.get()]))
        except Exception as e:
            print("Error loading preset:", e)   
            logger.error("Error saving preset: " + str(e))

        # delay 100ms
        time.sleep(0.25)

        try:

            # Read synthesizer parameters to the PC
            self.read_synth_parameters()

            print("Reading preset data from serial bus")
            logger.info("Reading preset data from serial bus")
        except Exception as e:
            print("Error loading preset: ", e)
            logger.error("Error saving preset: " + str(e))
      
    def initialize_synth(self):
        """Initialize synthesizer with default settings"""
        if not self.serial_handler.ser:
            print("No serial connection available")
            logger.error("No serial connection available")          
            return
            
        try:
            # Send initialization commands
            self.serial_handler.send_serial(ord('I'), 0, 0)  # Example init command

            # delay 100ms
            time.sleep(0.1)

            # Read synthesizer parameters to the PC
            self.read_synth_parameters()

            print("Synthesizer initialized")
            logger.info("Synthesizer initialized")
        except Exception as e:
            print("Error initializing synthesizer:", e)
            logger.error("Error saving preset: " + str(e))   

    def load_from_synth(self):
        """Load current synthesizer settings"""
        if not self.serial_handler.ser:
            print("No serial connection available")
            logger.error("No serial connection available")          
            return
            
        try:
            self.serial_handler.send_serial(ord('S'), ord('8'), ord('1'))  # Dummy command

            # delay 100ms
            time.sleep(0.1)

            # Read synthesizer parameters to the PC
            self.read_synth_parameters()

            print("Synthesizer settings loaded")
            logger.info("Synthesizer settings loaded")
        except Exception as e:
            print("Error loading from synthesizer:", e)
            logger.error("Error saving preset: " + str(e))  

    def setup_preset_controls(self):
        """Set up preset saving and loading controls"""
        # Preset controls starting at row 5
        
        # Preset Label
        self.preset_label = customtkinter.CTkLabel(
            self.sidebar_frame,
            text="Preset Controls:",
            font=customtkinter.CTkFont(weight="bold")
        )
        self.preset_label.grid(row=5, column=0, padx=20, pady=(10, 5))
        
        # Preset selection combobox
        self.preset_values = ["Preset Slot 1", "Preset Slot 2", "Preset Slot 3", "Preset Slot 4", "Preset Slot 5"]
        self.preset_combobox = customtkinter.CTkComboBox(
            self.sidebar_frame,
            values=self.preset_values
        )
        self.preset_combobox.grid(row=6, column=0, padx=20, pady=(5, 10))
        self.preset_combobox.set(self.preset_values[0])
        
        # Save and Load buttons in a frame
        self.preset_buttons_frame = customtkinter.CTkFrame(self.sidebar_frame)
        self.preset_buttons_frame.grid(row=7, column=0, padx=20, pady=(0, 10))
        
        # Save preset button
        self.save_preset_button = customtkinter.CTkButton(
            self.preset_buttons_frame,
            text="Save Preset",
            command=self.save_preset,
            width=100
        )
        self.save_preset_button.grid(row=0, column=0, padx=5, pady=5)
        
        # Load preset button
        self.load_preset_button = customtkinter.CTkButton(
            self.preset_buttons_frame,
            text="Load Preset",
            command=self.load_preset,
            width=100
        )
        self.load_preset_button.grid(row=1, column=0, padx=5, pady=5)
        
        # System control buttons
        self.initialize_button = customtkinter.CTkButton(
            self.sidebar_frame,
            text="Initialize Synth",
            command=self.initialize_synth
        )
        self.initialize_button.grid(row=8, column=0, padx=20, pady=(5, 5))
        
        # Readback current settings
        self.readback_button = customtkinter.CTkButton(
            self.sidebar_frame,
            text="Load Current Settings",
            command=self.load_from_synth
        )
        self.readback_button.grid(row=9, column=0, padx=20, pady=(5, 10))          

    def read_synth_parameters(self):
        MAX_RETRIES = 3
        SYNC_BYTE = 0x55  # Define a sync byte
        
        for attempt in range(MAX_RETRIES):
            try:
                # Clear any existing data
                #self.serial_handler.clear_serial_buffers()
                
                # Send preset load command and wait for acknowledgment
                self.serial_handler.send_serial(ord('P'), ord('5'), 0)
                response = self.serial_handler.ser.read(3)
                
                if not response or len(response) != 3:
                    raise Exception("No valid response received")
                    
                # Wait for sync byte
                sync = None
                timeout_start = time.time()
                while time.time() - timeout_start < 1.0:  # 1 second timeout
                    if self.serial_handler.ser.in_waiting:
                        sync = int.from_bytes(self.serial_handler.ser.read(1), 'big')
                        if sync == SYNC_BYTE:
                            break
                    time.sleep(0.01)
                    
                if sync != SYNC_BYTE:
                    raise Exception("Failed to receive sync byte")

                # Read length of incoming data
                data_length = int.from_bytes(self.serial_handler.ser.read(2), 'big')
                
                # Read all data into buffer
                data_buffer = self.serial_handler.ser.read(data_length)
                if len(data_buffer) != data_length:
                    raise Exception(f"Incomplete data received: {len(data_buffer)} != {data_length}")
                
                # Calculate running checksum
                calculated_checksum = 0
                for byte in data_buffer[:-1]:  # Exclude the checksum byte
                    calculated_checksum ^= byte
                
                received_checksum = data_buffer[-1]
                if calculated_checksum != received_checksum:
                    raise Exception("Checksum mismatch")
                
                # Parse the data buffer into settings
                offset = 0
                
                # System settings (8 bytes)
                system_settings = {
                    'vca_mod_source': data_buffer[offset],
                    'vca_bypass': data_buffer[offset + 1],
                    'vcf_mod_source': data_buffer[offset + 2],
                    'fm1_enable': data_buffer[offset + 3],
                    'fm2_enable': data_buffer[offset + 4],
                    'env_invert_mode': data_buffer[offset + 5],
                    'env_loop_mode': data_buffer[offset + 6],
                    'lfo_waveform': data_buffer[offset + 7]
                }
                offset += 8
                
                # Oscillator settings (16 bytes total)
                oscillator1_settings = {
                    'waveform': data_buffer[offset],
                    'note_offset': data_buffer[offset + 2],
                    'detune': data_buffer[offset + 4],
                    'phase': data_buffer[offset + 6],
                    'fm_index': data_buffer[offset + 8],
                    'fm_harmonic': data_buffer[offset + 10],
                    'duty_cycle': data_buffer[offset + 12],
                    'volume': data_buffer[offset + 14]
                }
                
                oscillator2_settings = {
                    'waveform': data_buffer[offset + 1],
                    'note_offset': data_buffer[offset + 3],
                    'detune': data_buffer[offset + 5],
                    'phase': data_buffer[offset + 7],
                    'fm_index': data_buffer[offset + 9],
                    'fm_harmonic': data_buffer[offset + 11],
                    'duty_cycle': data_buffer[offset + 13],
                    'volume': data_buffer[offset + 15]
                }
                offset += 16
                
                # Remaining settings...
                mixer_settings = {
                    'dac_level': data_buffer[offset],
                    'filter_level': data_buffer[offset + 1]
                }
                offset += 2
                
                filter_settings = {
                    'cv_enable': data_buffer[offset],
                    'cv_select': data_buffer[offset + 1],
                    'cv_intensity': data_buffer[offset + 2],
                    'cutoff': data_buffer[offset + 3],
                    'resonance': data_buffer[offset + 4]
                }
                offset += 5
                
                lfo_settings = {
                    'output_enable': data_buffer[offset],
                    'waveform': data_buffer[offset + 1],
                    'frequency': data_buffer[offset + 2]
                }
                offset += 3
                
                vca_settings = {
                    'cv_enable': data_buffer[offset],
                    'cv_select': data_buffer[offset + 1],
                    'output_enable': data_buffer[offset + 2],
                    'output_select': data_buffer[offset + 3],
                    'cv_intensity': data_buffer[offset + 4],
                    'offset': data_buffer[offset + 5]
                }
                offset += 6
                
                envelope_settings = {
                    'enable': data_buffer[offset],
                    'loop': data_buffer[offset + 1],
                    'invert': data_buffer[offset + 2],
                    'attack': data_buffer[offset + 3],
                    'release': data_buffer[offset + 4],
                    'decay': data_buffer[offset + 5]
                }
                
                # Update synth parameters
                self.oscillator1.set_values(oscillator1_settings)
                self.oscillator2.set_values(oscillator2_settings)
                # Add other parameter updates as needed
                
                return True
                
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt == MAX_RETRIES - 1:
                    raise Exception(f"Failed to read parameters after {MAX_RETRIES} attempts")
                time.sleep(0.1)  # Wait before retry

    def create_console_output(self):
        """Create console output text area"""
        self.console_frame = customtkinter.CTkFrame(self)
        self.console_frame.grid(
            row=3,
            column=1,
            columnspan=3,
            padx=(20, 20),
            pady=(20, 0),
            sticky="nsew"
        )
        
        # Add label
        self.console_label = customtkinter.CTkLabel(
            self.console_frame,
            text="Console Output:",
            anchor="w"
        )
        self.console_label.grid(row=0, column=0, padx=10, pady=(5, 0), sticky="w")
        
        # Add text widget for console output
        self.console_output = customtkinter.CTkTextbox(
            self.console_frame,
            height=100,
            wrap="word"
        )
        self.console_output.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="nsew")
        self.console_frame.grid_columnconfigure(0, weight=1)
        
        # Make the text widget read-only
        self.console_output.configure(state="disabled")

    def log_to_console(self, message):
        """Add message to console output"""
        self.console_output.configure(state="normal")
        self.console_output.insert("end", f"{message}\n")
        self.console_output.see("end")  # Scroll to bottom
        self.console_output.configure(state="disabled")

    # Event handlers
    def scan_ports(self):
        """Scan and update available serial ports"""
        ports = self.serial_handler.get_com_ports()
        self.combobox_1.configure(values=ports)
        if ports:
            self.combobox_1.set(ports[0])

    def connect_port(self):
        """Connect to selected serial port"""
        port = self.combobox_1.get().strip()
        self.serial_handler.connect_with_port(port)

    def send_manual_command(self):
        """Send manual command through serial port"""
        command = self.entry.get().strip()
        if command and self.serial_handler.ser:
            self.serial_handler.ser.write(command.encode('ascii'))

    def change_appearance_mode_event(self, new_appearance_mode: str):
        customtkinter.set_appearance_mode(new_appearance_mode)

    def change_scaling_event(self, new_scaling: str):
        new_scaling_float = int(new_scaling.replace("%", "")) / 100
        customtkinter.set_widget_scaling(new_scaling_float)