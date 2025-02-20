# frames/sequencer_tab.py
import customtkinter
import tkinter
import time
from utils.logger import logger, LogLevel

class SequencerTab:
    def __init__(self, master, serial_handler):
        self.master = master
        self.serial_handler = serial_handler
        self.setup_sequencer_tab()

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