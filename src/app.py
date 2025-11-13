# src/app.py
import tkinter
import tkinter.messagebox
import customtkinter
import time
import serial  # Added for direct serial communication in validate_device
from utils.serial_handler import SerialHandler
from utils.logger import logger, LogLevel
from frames.oscillator import OscillatorFrame
from frames.filter import FilterFrame
from frames.lfo import LFOFrame
from frames.envelope import EnvelopeFrame
from frames.vca import VCAFrame
from frames.freq_mod import FreqModFrame
from frames.mixer import MixerFrame
from frames.sequencer_tab import SequencerTab
from frames.settings_tab import SettingsTab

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
        self.tab_3 = self.tabview.add("Sequencer")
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

    def log_to_console(self, message):
        """Add message to console output"""
        # This needs to target your settings tab's console output
        if hasattr(self, 'settings_frame') and hasattr(self.settings_frame, 'write_to_console'):
            self.settings_frame.write_to_console(message)
        # Fallback to standard print if console isn't available yet
        else:
            print(message)    

    def setup_sequencer_tab(self):
        """Configure sequencer tab layout and components"""
        # Initialize the sequencer tab with the correct master and serial handler
        self.sequencer_frame = SequencerTab(
            master=self.tab_3,  # Use the sequencer tab as master
            serial_handler=self.serial_handler
        )    

    def setup_settings_tab(self):
        """Configure settings tab layout and components"""
        # Initialize the settings tab with the correct master and serial handler
        self.settings_frame = SettingsTab(
            master=self.tab_2,  # Use the settings tab as master
            serial_handler=self.serial_handler,
        )    

        logger.remove_callback(self.log_to_console)  # Remove the old callback
        logger.add_callback(self.settings_frame.write_to_console)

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
        self.separator_label.grid(row=5, column=0, padx=20, pady=(10, 10))
        
        # Preset controls
        self.setup_preset_controls()
        
        # Add another separator
        self.separator_label2 = customtkinter.CTkLabel(
            self.sidebar_frame,
            text="─" * 20,
            font=customtkinter.CTkFont(size=12)
        )
        self.separator_label2.grid(row=12, column=0, padx=20, pady=(10, 10))
        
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

        # Add Auto Connect button
        self.sidebar_button_auto = customtkinter.CTkButton(
            self.sidebar_frame, 
            text="Auto Connect",
            command=self.auto_connect
        )
        self.sidebar_button_auto.grid(row=3, column=0, padx=20, pady=10)

        self.sidebar_button_2 = customtkinter.CTkButton(
            self.sidebar_frame, 
            text="Connect",
            command=self.connect_port
        )
        self.sidebar_button_2.grid(row=4, column=0, padx=20, pady=10)

    def validate_device(self, port):
        """
        Validate device by sending 'S63' command and checking for 'INIT-xxx' response
        Returns the serial number if valid, None otherwise
        """
        temp_serial = None
        try:
            # Create a temporary serial connection directly
            temp_serial = serial.Serial(
                port=port,
                baudrate=115200,
                bytesize=8,
                parity=serial.PARITY_NONE,
                stopbits=1,
                timeout=1,
                write_timeout=2
            )
            
            # Clear any existing data in the buffer
            temp_serial.reset_input_buffer()
            time.sleep(0.1)
            
            # Send command to request serial number
            temp_serial.write(b'S63')
            time.sleep(0.3)  # Wait for response
            
            # Read response
            if temp_serial.in_waiting:
                response = temp_serial.read(temp_serial.in_waiting).decode('ascii', errors='ignore')
                
                # Check if response contains INIT-xxx pattern
                if 'INIT-' in response:
                    # Extract the serial number
                    start_idx = response.find('INIT-')
                    serial_num = response[start_idx:start_idx+8]  # INIT-xxx is 8 characters
                    logger.info(f"Found valid device on {port}: {serial_num}")
                    return serial_num
            
            return None
            
        except Exception as e:
            # Silently fail for port scanning - only log if it's not a typical "port in use" error
            if "PermissionError" not in str(type(e).__name__) and "could not open port" not in str(e).lower():
                logger.error(f"Error validating device on {port}: {str(e)}")
            return None
        finally:
            # Always close the temporary connection
            if temp_serial and temp_serial.is_open:
                try:
                    temp_serial.close()
                except:
                    pass

    def auto_connect(self):
        """Automatically scan all ports and connect to the Init Synthesizer"""
        logger.info("Starting auto-connect scan...")
        
        # Get all available ports
        ports = self.serial_handler.get_com_ports()
        
        if not ports:
            logger.warning("No serial ports found")
            tkinter.messagebox.showwarning(
                "No Ports Found",
                "No serial ports detected. Please check your connections."
            )
            return
        
        logger.info(f"Scanning {len(ports)} port(s)...")
        
        # Try each port
        for port in ports:
            logger.info(f"Checking port: {port}")
            
            serial_num = self.validate_device(port)
            
            if serial_num:
                # Found the device!
                self.combobox_1.set(port)
                logger.info(f"Successfully connected to Init Synthesizer ({serial_num}) on {port}")
                
                # Connect and load settings
                self.connect_port()
                
                tkinter.messagebox.showinfo(
                    "Device Found",
                    f"Successfully connected to Init Synthesizer\nSerial Number: {serial_num}\nPort: {port}"
                )
                return
        
        # No device found
        logger.warning("Init Synthesizer not found on any port")
        tkinter.messagebox.showwarning(
            "Device Not Found",
            "Could not find Init Synthesizer on any available serial port.\n\nPlease check:\n- Device is powered on\n- USB cable is connected\n- Drivers are installed"
        )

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
        self.appearance_mode_label.grid(row=13, column=0, padx=20, pady=(10, 0))
        
        self.appearance_mode_menu = customtkinter.CTkOptionMenu(
            self.sidebar_frame,
            values=["Light", "Dark", "System"],
            command=self.change_appearance_mode_event
        )
        self.appearance_mode_menu.grid(row=14, column=0, padx=20, pady=(10, 10))
        
        # UI Scaling selection
        self.scaling_label = customtkinter.CTkLabel(
            self.sidebar_frame,
            text="UI Scaling:",
            anchor="w"
        )
        self.scaling_label.grid(row=15, column=0, padx=20, pady=(10, 0))
        
        self.scaling_menu = customtkinter.CTkOptionMenu(
            self.sidebar_frame,
            values=["70%", "80%", "90%", "100%", "110%", "120%"],
            command=self.change_scaling_event
        )
        self.scaling_menu.grid(row=16, column=0, padx=20, pady=(10, 20))

    def save_preset(self):
        """Save current settings as a preset"""
        if not self.serial_handler.ser:
            print("No serial connection available")
            logger.error("No serial connection available")

            return
        
        settings = self.read_system_parameters(update=True)
        current_write_protect = settings['write_protect']

        if current_write_protect:
            print("Please disable write protect in settings to save presets")
            logger.error("Please disable write protect in settings to save presets")
        else:
        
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
            #self.serial_handler.send_serial(ord('S'), ord('9'), ord('1'))  # Dummy command

            # delay 100ms
            time.sleep(0.1)

            # Read synthesizer parameters to the PC
            self.read_synth_parameters()

            print("Synthesizer settings loaded")
            logger.info("Synthesizer settings loaded")
        except Exception as e:
            print("Error loading from synthesizer:", e)
            logger.error("Error loading preset: " + str(e))  

    def setup_preset_controls(self):
        """Set up preset saving and loading controls"""
        # Preset controls starting at row 6
        
        # Preset Label
        self.preset_label = customtkinter.CTkLabel(
            self.sidebar_frame,
            text="Preset Controls:",
            font=customtkinter.CTkFont(weight="bold")
        )
        self.preset_label.grid(row=6, column=0, padx=20, pady=(10, 5))
        
        # Preset selection combobox
        self.preset_values = ["Preset Slot 1", "Preset Slot 2", "Preset Slot 3", "Preset Slot 4", "Preset Slot 5"]
        self.preset_combobox = customtkinter.CTkComboBox(
            self.sidebar_frame,
            values=self.preset_values
        )
        self.preset_combobox.grid(row=7, column=0, padx=20, pady=(5, 10))
        self.preset_combobox.set(self.preset_values[0])
        
        # Save and Load buttons in a frame
        self.preset_buttons_frame = customtkinter.CTkFrame(self.sidebar_frame)
        self.preset_buttons_frame.grid(row=8, column=0, padx=20, pady=(0, 10))
        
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
        self.initialize_button.grid(row=9, column=0, padx=20, pady=(5, 5))
        
        # Readback current settings
        self.readback_button = customtkinter.CTkButton(
            self.sidebar_frame,
            text="Load Current Settings",
            command=self.load_from_synth
        )
        self.readback_button.grid(row=10, column=0, padx=20, pady=(5, 10))          

    def read_synth_parameters(self):
        MAX_RETRIES = 3
        SYNC_BYTE = 0x55  # Define a sync byte
        
        for attempt in range(MAX_RETRIES):
            try:
                
                # Send preset load command and wait for acknowledgment
                self.serial_handler.send_serial(ord('P'), ord('5'), 0)
                
                time.sleep(0.01)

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
                
                # Synth settings (8 bytes)
                synth_settings = {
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
                
                # Mixer settings (2 bytes total)
                mixer_settings = {
                    'dac_out': data_buffer[offset],
                    'filter_out': data_buffer[offset + 1],

                    # velocity enable will be read on the last byte
                    'velocity_enable': 0
                }
                offset += 2
                
                # Filter settings (5 bytes total)
                filter_settings = {
                    'cv_enable': data_buffer[offset],
                    'cv_select': data_buffer[offset + 1],

                    'cv_intensity': data_buffer[offset + 2],
                    'cutoff': data_buffer[offset + 3],
                    'resonance': data_buffer[offset + 4],

                    # cv_enable and cv_select are internal signals, use system byte for source
                    'cv_source': synth_settings['vcf_mod_source']
                }
                offset += 5
                
                # LFO settings (3 bytes total)
                lfo_settings = {
                    'output_enable': data_buffer[offset],
                    'output_waveform': data_buffer[offset + 1],

                    'frequency': data_buffer[offset + 2],

                    # output enable and waveform are internal signals, use system byte for source
                    'waveform': synth_settings['lfo_waveform']
                }
                offset += 3

                # VCA settings (6 bytes total)
                vca_settings = {
                    'cv_enable': data_buffer[offset],
                    'cv_select': data_buffer[offset + 1],
                    'output_enable': data_buffer[offset + 2],
                    'output_select': data_buffer[offset + 3],

                    'cv_intensity': data_buffer[offset + 4],
                    'offset': data_buffer[offset + 5],

                    # cv enable, cv select, output enable and output select are internal signals, use system bytes for source
                    'cv_source': synth_settings['vca_mod_source'],
                    'bypass': synth_settings['vca_bypass']
                }
                offset += 6
                
                # Envelope settings (6 bytes total)
                envelope_settings = {
                    'enable': data_buffer[offset],
                    'loop': data_buffer[offset + 1],
                    'invert': data_buffer[offset + 2],

                    'attack': data_buffer[offset + 3],
                    'release': data_buffer[offset + 4],
                    'decay_sustain': data_buffer[offset + 5],

                    # enable, loop, and invert are internal signals, use system bytes for source
                    'env_loop': synth_settings['env_loop_mode'],
                    'inv_out': synth_settings['env_invert_mode']
                }
                offset += 1

                # Frequency modulation settings
                freq_mod_settings = {
                    'fm1_enable': synth_settings['fm1_enable'],
                    'fm2_enable': synth_settings['fm2_enable'],
                    'fm1_index': oscillator1_settings['fm_index'],
                    'fm1_ratio': oscillator1_settings['fm_harmonic'],
                    'fm2_index': oscillator2_settings['fm_index'],
                    'fm2_ratio': oscillator2_settings['fm_harmonic']
                }

                mixer_settings['velocity_setting'] = data_buffer[offset]

                # Update synth parameters
                self.oscillator1.set_values(oscillator1_settings)
                self.oscillator2.set_values(oscillator2_settings)
                self.mixer.set_values(mixer_settings)
                self.filter.set_values(filter_settings)
                self.lfo.set_values(lfo_settings)
                self.vca.set_values(vca_settings)
                self.envelope.set_values(envelope_settings)
                self.freq_mod.set_values(freq_mod_settings)
                
                return True
                
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt == MAX_RETRIES - 1:
                    raise Exception(f"Failed to read parameters after {MAX_RETRIES} attempts")
                time.sleep(0.1)  # Wait before retry

    def read_system_parameters(self, update):
        MAX_RETRIES = 3
        SYNC_BYTE = 0x55  # Define a sync byte
        
        for attempt in range(MAX_RETRIES):
            try:
                
                # Send setting load command
                self.serial_handler.send_serial(ord('S'), ord('0'), 0)

                time.sleep(0.1)
                    
                # Wait for sync byte
                sync = None
                timeout_start = time.time()
                while time.time() - timeout_start < 1.0:  # 1 second timeout
                    if self.serial_handler.ser.in_waiting:
                        sync = int.from_bytes(self.serial_handler.ser.read(1), 'big')
                        if sync == SYNC_BYTE:
                            break
                    time.sleep(0.01)
                    
                print(sync)    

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
                    'major_version': data_buffer[offset],
                    'minor_version': data_buffer[offset + 1],
                    'revision': data_buffer[offset + 2],
                    'serial_cmd_echo': data_buffer[offset + 3],
                    'midi_tx_pol': data_buffer[offset + 4],
                    'midi_tx_en': data_buffer[offset + 5],
                    'write_protect': data_buffer[offset + 6],
                    'midi_channel': data_buffer[offset + 7]
                }
                offset += 8

                received_checksum = data_buffer[offset]

                # Update system parameters or return them back to be read later
                if update:
                    self.settings_frame.settings_frame.set_values(system_settings)
                else:
                    return system_settings
                
                return system_settings
                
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
        if hasattr(self, 'settings_tab'): 
            self.settings_tab.write_to_console(message)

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
        
        # Check if a valid port is selected
        if not port or port == "Scan ports...":
            tkinter.messagebox.showerror(
                "No Port Selected",
                "Please select a serial port from the dropdown menu.\n\nClick 'Scan Serial Ports' to refresh the list."
            )
            logger.error("Connection attempt failed: No port selected")
            return
        
        # Attempt to connect
        connection_success = self.serial_handler.connect_with_port(port)
        
        if not connection_success:
            tkinter.messagebox.showerror(
                "Connection Failed",
                f"Failed to connect to {port}\n\nPlease check:\n- Device is connected\n- Port is not in use by another application\n- You have permission to access the port"
            )
            logger.error(f"Connection attempt failed on port: {port}")
            return
        
        # Connection successful, load settings
        try:
            self.load_from_synth()
            self.read_system_parameters(update=True)
        except Exception as e:
            tkinter.messagebox.showwarning(
                "Connection Established",
                f"Connected to {port}, but failed to load settings:\n{str(e)}\n\nYou may need to reconnect the synthesizer or connect to a different port."
            )
            logger.warning(f"Connected to {port} but failed to load settings: {str(e)}")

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