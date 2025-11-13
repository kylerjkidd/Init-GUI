# frames/sequencer_tab.py
import customtkinter
import tkinter
import time
from utils.logger import logger, LogLevel

class SequencerTab:
    def __init__(self, master, serial_handler):
        self.master = master
        self.serial_handler = serial_handler
        self.num_notes = 108  # Number of MIDI notes (C0 to B8)
        self.center_octave = 4  # Default center octave
        self.min_octave = 1  # Minimum center octave (prevents negative notes)
        self.max_octave = 9  # Maximum center octave (prevents notes > 127)
        self.current_step = 0  # Current step position
        self.current_row = 0  # Current row being played (for mono synth)
        self.is_playing = False  # Playback state
        self.step_count = 16  # Number of steps: 4, 8, or 16
        self.sequence_mode = "1 Row"  # "1 Row" or "2 Rows"
        self.last_played_note = None  # Track the last note played for note-off
        self.setup_sequencer_tab()
    
    def write_to_console(self, message):
        """Write message to debug console"""
        try:
            app = self.master.winfo_toplevel()
            if hasattr(app, 'settings_frame'):
                app.settings_frame.write_to_console(message)
        except Exception as e:
            print(f"Error writing to console: {e}")
    
    def get_note_name(self, midi_note):
        """Convert MIDI note number to note name (e.g., 12 -> C0)"""
        note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        octave = (midi_note // 12) - 1
        note = note_names[midi_note % 12]
        return f"{note}{octave}"
    
    def get_note_name_only(self, midi_note):
        """Convert MIDI note number to just the note name without octave (e.g., 12 -> C)"""
        note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        note = note_names[midi_note % 12]
        return note
    
    def get_note_range(self):
        """Get MIDI note numbers for ±1 octave around center octave"""
        # Center octave in MIDI (C of center octave)
        center_c = (self.center_octave + 1) * 12
        # Range: from C of (center-1) to B of (center+1)
        start_note = center_c - 12  # C of octave below
        end_note = center_c + 24 - 1  # B of octave above
        
        # Clamp to valid MIDI range (0-127)
        start_note = max(0, start_note)
        end_note = min(127, end_note)
        
        return range(start_note, end_note + 1)

    def get_midi_channel(self):
        """Get the current MIDI channel from settings tab (returns 0-15)"""
        try:
            app = self.master.winfo_toplevel()
            if hasattr(app, 'settings_frame'):
                # Get the MIDI channel from the dropdown (1-16) and convert to 0-15
                channel = int(app.settings_frame.settings_frame.midi_channel_menu.get()) - 1
                return channel
            else:
                print("Settings frame not found, using default channel 0")
                return 0  # Default to channel 0 if not found
        except Exception as e:
            print(f"Error getting MIDI channel: {e}")
            return 0  # Default to channel 0 on error

    def send_note_on(self, note, velocity=127):
        """Send MIDI note on command via serial"""
        if not self.serial_handler or not self.serial_handler.ser:
            msg = "No serial connection"
            print(msg)
            self.write_to_console(msg)
            return
        
        try:
            midi_channel = self.get_midi_channel()
            # MIDI Note On: 0x90 + channel, note number, velocity
            self.serial_handler.send_serial(0x90 + midi_channel, note, velocity)
            
            msg = f"Note On (Ch {midi_channel+1}): {self.get_note_name(note)} (MIDI {note}), Velocity: {velocity}"
            logger.info(msg)
            self.write_to_console(msg)
        except Exception as e:
            msg = f"Error sending note on: {e}"
            print(msg)
            logger.error(msg)
            self.write_to_console(msg)

    def send_note_off(self, note):
        """Send MIDI note off command via serial"""
        if not self.serial_handler or not self.serial_handler.ser:
            msg = "No serial connection"
            print(msg)
            self.write_to_console(msg)
            return
        
        try:
            midi_channel = self.get_midi_channel()
            # MIDI Note Off: 0x80 + channel, note number, 0
            self.serial_handler.send_serial(0x80 + midi_channel, note, 0)
            
            msg = f"Note Off (Ch {midi_channel+1}): {self.get_note_name(note)} (MIDI {note})"
            logger.info(msg)
            self.write_to_console(msg)
        except Exception as e:
            msg = f"Error sending note off: {e}"
            print(msg)
            logger.error(msg)
            self.write_to_console(msg)

    def note_name_to_midi(self, note_name, octave):
        """Convert note name and octave to MIDI note number"""
        note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        note_index = note_names.index(note_name)
        midi_note = (octave + 1) * 12 + note_index
        return midi_note

    def get_step_note(self, row, col):
        """Get the MIDI note number for a specific step"""
        note_name = self.note_dropdowns[row][col].get()
        octave_str = self.octave_dropdowns[row][col].get()
        octave = int(octave_str.split()[1])  # Extract number from "Oct X"
        return self.note_name_to_midi(note_name, octave)

    def play_current_step(self):
        """Play the note for the current step if it's active"""
        # Turn off the last played note if there was one
        if self.last_played_note is not None:
            self.send_note_off(self.last_played_note)
            time.sleep(0.065)  # 65ms delay between note off and note on
            self.last_played_note = None
        
        # Check if current step is active
        button_info = self.step_buttons[self.current_row][self.current_step]
        if button_info["active"]:
            # Get the note for this step
            note = self.get_step_note(self.current_row, self.current_step)
            # Play the note
            self.send_note_on(note, 127)
            # Remember this note for turning off later
            self.last_played_note = note

            self.write_to_console(note)
            logger.info(note)

    def update_step_visibility(self):
        """Show or hide step columns based on step_count"""
        for row in range(2):
            for col in range(16):
                if col < self.step_count:
                    # Show this step
                    self.step_buttons[row][col]["button"].grid()
                    self.note_dropdowns[row][col].grid()
                    self.octave_dropdowns[row][col].grid()
                    if col < len(self.position_indicators):
                        self.position_indicators[col].grid()
                else:
                    # Hide this step
                    self.step_buttons[row][col]["button"].grid_remove()
                    self.note_dropdowns[row][col].grid_remove()
                    self.octave_dropdowns[row][col].grid_remove()
                    if col < len(self.position_indicators):
                        self.position_indicators[col].grid_remove()

    def change_step_count(self, count_str):
        """Change the number of steps in the sequence"""
        # Extract the number from the string (e.g., "4 steps" -> 4)
        self.step_count = int(count_str.split()[0])
        
        # Update visibility of step columns
        self.update_step_visibility()
        
        # Reset sequence position when changing step count
        if self.is_playing:
            self.stop_sequence()

    def setup_sequencer_tab(self):
        """Set up content for the Sequencer tab"""
        # Create main frame for sequencer
        self.sequencer_frame = customtkinter.CTkFrame(self.master)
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
        self.sequencer_label.grid(row=0, column=0, columnspan=18, padx=20, pady=(20, 40), sticky="w")

        # Step position indicators
        self.position_indicators = []
        for col in range(16):
            indicator = customtkinter.CTkLabel(
                self.sequencer_frame,
                text="▼",
                font=customtkinter.CTkFont(size=16),
                text_color=("gray90", "gray20")
            )
            indicator.grid(row=0, column=col+1, padx=2, pady=(5, 5), sticky="s")
            self.position_indicators.append(indicator)

        # Initialize all storage lists
        self.step_buttons = []
        self.note_dropdowns = []
        self.octave_dropdowns = []
        self.row_indicators = []
        
        # Create grid for step buttons and notes (2x16 grid for 16 steps)
        for row in range(2):  # 2 voices/rows
            # Add row indicator on the left (visual marker for active row)
            row_indicator = customtkinter.CTkLabel(
                self.sequencer_frame,
                text="▶",
                font=customtkinter.CTkFont(size=16),
                text_color=("gray90", "gray20"),
                width=20
            )
            row_indicator.grid(row=(row*3)+1, column=0, padx=(5, 2), pady=2, sticky="e")
            self.row_indicators.append(row_indicator)
            
            # Add row label
            row_label = customtkinter.CTkLabel(
                self.sequencer_frame,
                text=f"Row {row+1}",
                width=60
            )
            row_label.grid(row=(row*3)+2, column=0, padx=(5, 5), pady=2, sticky="w")
            
            row_buttons = []
            row_note_dropdowns = []
            row_octave_dropdowns = []
            for col in range(16):  # 16 steps
                # Step button (narrower with larger text)
                button = customtkinter.CTkButton(
                    self.sequencer_frame,
                    text="",
                    width=65,
                    height=60,
                    fg_color="transparent",
                    border_width=2,
                    font=customtkinter.CTkFont(size=50, weight="bold"),
                    command=lambda r=row, c=col: self.toggle_step(r, c)
                )
                button.grid(row=(row*3)+1, column=col+1, padx=2, pady=2, sticky="")
                row_buttons.append({"button": button, "active": False, "enabled": True})
                
                # Octave dropdown
                octave_values = [f"Oct {i}" for i in range(1, 10)]
                octave_dropdown = customtkinter.CTkComboBox(
                    self.sequencer_frame,
                    values=octave_values,
                    width=65,
                    height=28,
                    fg_color=("#1f6aa5", "#1f6aa5"),
                    button_color=("#1a5a8f", "#1a5a8f"),
                    button_hover_color=("#144a75", "#144a75"),
                    text_color="white",
                    dropdown_fg_color=("#1f6aa5", "#1f6aa5"),
                    dropdown_text_color="white",
                    font=customtkinter.CTkFont(size=11, weight="bold"),
                    dropdown_font=customtkinter.CTkFont(size=10),
                    state="readonly",
                    border_width=0
                )
                octave_dropdown.set("Oct 4")
                octave_dropdown.grid(row=(row*3)+2, column=col+1, padx=2, pady=(0, 2), sticky="")
                row_octave_dropdowns.append(octave_dropdown)
                
                # Note dropdown
                note_values = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
                note_dropdown = customtkinter.CTkComboBox(
                    self.sequencer_frame,
                    values=note_values,
                    width=65,
                    height=28,
                    fg_color=("#1f6aa5", "#1f6aa5"),
                    button_color=("#1a5a8f", "#1a5a8f"),
                    button_hover_color=("#144a75", "#144a75"),
                    text_color="white",
                    dropdown_fg_color=("#1f6aa5", "#1f6aa5"),
                    dropdown_text_color="white",
                    font=customtkinter.CTkFont(size=11, weight="bold"),
                    dropdown_font=customtkinter.CTkFont(size=10),
                    state="readonly",
                    border_width=0
                )
                note_dropdown.set("C")
                note_dropdown.grid(row=(row*3)+3, column=col+1, padx=2, pady=(0, 2), sticky="")
                row_note_dropdowns.append(note_dropdown)
                    
            self.step_buttons.append(row_buttons)
            self.note_dropdowns.append(row_note_dropdowns)
            self.octave_dropdowns.append(row_octave_dropdowns)

        # Transport controls
        self.transport_frame = customtkinter.CTkFrame(self.sequencer_frame)
        self.transport_frame.grid(row=7, column=0, columnspan=18, padx=10, pady=(10, 10), sticky="ew")

        # Step count dropdown
        self.step_count_label = customtkinter.CTkLabel(
            self.transport_frame,
            text="Steps:"
        )
        self.step_count_label.grid(row=0, column=0, padx=(10, 5), pady=10)
        
        self.step_count_dropdown = customtkinter.CTkComboBox(
            self.transport_frame,
            values=["4 steps", "8 steps", "16 steps"],
            width=100,
            state="readonly",
            command=self.change_step_count
        )
        self.step_count_dropdown.set("16 steps")
        self.step_count_dropdown.grid(row=0, column=1, padx=(0, 10), pady=10)

        # Sequence mode dropdown
        self.mode_label = customtkinter.CTkLabel(
            self.transport_frame,
            text="Rows:"
        )
        self.mode_label.grid(row=0, column=2, padx=(10, 5), pady=10)
        
        self.mode_dropdown = customtkinter.CTkComboBox(
            self.transport_frame,
            values=["1 Row", "2 Rows"],
            width=100,
            state="readonly",
            command=self.change_sequence_mode
        )
        self.mode_dropdown.set("1 Row")
        self.mode_dropdown.grid(row=0, column=3, padx=(0, 10), pady=10)

        # Play button
        self.play_button = customtkinter.CTkButton(
            self.transport_frame,
            text="Play",
            width=100,
            command=self.toggle_playback
        )
        self.play_button.grid(row=0, column=4, padx=(20, 10), pady=10)

        # Stop button
        self.stop_button = customtkinter.CTkButton(
            self.transport_frame,
            text="Stop",
            width=100,
            command=self.stop_sequence
        )
        self.stop_button.grid(row=0, column=5, padx=10, pady=10)

        # Tempo slider
        self.tempo_label = customtkinter.CTkLabel(
            self.transport_frame,
            text="Tempo (BPM):"
        )
        self.tempo_label.grid(row=0, column=6, padx=(20, 10), pady=10)

        self.tempo_slider = customtkinter.CTkSlider(
            self.transport_frame,
            from_=40,
            to=180,
            number_of_steps=140,
            width=200,
            command=self.update_tempo_display
        )
        self.tempo_slider.grid(row=0, column=7, padx=10, pady=10)
        self.tempo_slider.set(120)  # Default tempo

        # Tempo value display
        self.tempo_value_label = customtkinter.CTkLabel(
            self.transport_frame,
            text="120",
            width=40
        )
        self.tempo_value_label.grid(row=0, column=8, padx=(0, 10), pady=10)

    def update_tempo_display(self, value):
        """Update the tempo value label when slider moves"""
        self.tempo_value_label.configure(text=f"{int(value)}")
    
    def change_sequence_mode(self, mode):
        """Change between 1 Row and 2 Rows mode"""
        self.sequence_mode = mode
        # Reset sequence position when changing modes
        if self.is_playing:
            self.stop_sequence()
    
    def get_enabled_rows(self):
        """Get list of enabled row indices based on sequence mode"""
        if self.sequence_mode == "1 Row":
            return [0]  # Only Row 1 enabled
        else:  # 2 Rows
            return [0, 1]  # Both rows enabled
    
    def update_position_indicator(self):
        """Update the visual position indicator"""
        for i, indicator in enumerate(self.position_indicators):
            if i == self.current_step:
                indicator.configure(text_color=("#1f6aa5", "#1f6aa5"))
            else:
                indicator.configure(text_color=("gray90", "gray20"))
        
        # Update row indicators - light up current row always
        for row in range(2):
            if row == self.current_row and row in self.get_enabled_rows():
                self.row_indicators[row].configure(text_color=("#1f6aa5", "#1f6aa5"))
            else:
                self.row_indicators[row].configure(text_color=("gray90", "gray20"))
    
    def advance_step(self):
        """Advance to the next step in the sequence"""
        enabled_rows = self.get_enabled_rows()
        if not enabled_rows:
            return
        
        # Play the current step before advancing
        self.play_current_step()
        
        # Move to next step (left to right), wrapping at step_count
        self.current_step = (self.current_step + 1) % self.step_count
        
        # If we wrapped back to step 0, move to next row
        if self.current_step == 0:
            current_row_index = enabled_rows.index(self.current_row) if self.current_row in enabled_rows else 0
            next_row_index = (current_row_index + 1) % len(enabled_rows)
            self.current_row = enabled_rows[next_row_index]
        
        self.update_position_indicator()

    def toggle_row(self, row):
        """Enable or disable a row"""
        # This method is no longer needed since we use mode dropdown
        pass

    def toggle_step(self, row, col):
        """Toggle step button state"""
        button_info = self.step_buttons[row][col]
        button_info["active"] = not button_info["active"]
        button_info["button"].configure(
            fg_color=("gray75", "gray25") if button_info["active"] else "transparent"
        )

    def toggle_playback(self):
        """Toggle sequence playback"""
        self.is_playing = not self.is_playing
        if self.is_playing:
            self.play_button.configure(text="Pause")
            self.current_step = 0
            # Start with first enabled row
            enabled_rows = self.get_enabled_rows()
            self.current_row = enabled_rows[0] if enabled_rows else 0
            self.update_position_indicator()
            
            msg = "Sequencer started"
            self.write_to_console(msg)
            logger.info(msg)
            
            self.schedule_next_step()
        else:
            self.play_button.configure(text="Play")
            
            # Turn off any currently playing note
            if self.last_played_note is not None:
                self.send_note_off(self.last_played_note)
                self.last_played_note = None
            
            msg = "Sequencer paused"
            self.write_to_console(msg)
            logger.info(msg)
            
            # Reset position indicators to default
            for indicator in self.position_indicators:
                indicator.configure(text_color=("gray90", "gray20"))
            for indicator in self.row_indicators:
                indicator.configure(text_color=("gray90", "gray20"))
    
    def schedule_next_step(self):
        """Schedule the next step based on tempo"""
        if not self.is_playing:
            return
        
        # Calculate delay in milliseconds based on tempo
        tempo = self.tempo_slider.get()
        delay_ms = int((60.0 / tempo) * 250)  # 250ms = 16th note at 60 BPM
        
        # Advance step and schedule next
        self.advance_step()
        self.master.after(delay_ms, self.schedule_next_step)

    def stop_sequence(self):
        """Stop sequence playback"""
        self.is_playing = False
        self.play_button.configure(text="Play")
        self.current_step = 0
        self.current_row = 0
        
        # Turn off any currently playing note
        if self.last_played_note is not None:
            self.send_note_off(self.last_played_note)
            self.last_played_note = None
        
        msg = "Sequencer stopped"
        self.write_to_console(msg)
        logger.info(msg)
        
        # Reset position indicators to default
        for indicator in self.position_indicators:
            indicator.configure(text_color=("gray90", "gray20"))
        for indicator in self.row_indicators:
            indicator.configure(text_color=("gray90", "gray20"))