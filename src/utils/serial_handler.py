# src/utils/serial_handler.py
import serial
import serial.tools.list_ports
from frames.settings_tab import SettingsFrame
from utils.logger import logger, LogLevel

class SerialHandler:
    def __init__(self):
        self.ser = None

    def get_com_ports(self):
        com_ports = serial.tools.list_ports.comports()
        return [i.device for i in com_ports]

    def connect_with_port(self, com_port, baud_rate=115200):
        try:
            self.ser = serial.Serial(
                port=com_port,
                baudrate=baud_rate,
                bytesize=8,
                parity=serial.PARITY_NONE,
                stopbits=1,
                timeout=8,
                write_timeout=2,     # Add write timeout
                inter_byte_timeout=1, # Add inter-byte timeout
                xonxoff=False,       # Disable software flow control
                rtscts=False,        # Disable hardware flow control
                dsrdtr=False,        # Disable hardware flow control
                exclusive=True,      # Exclusive access to the port
            )
            
            # Set buffer sizes (adjust these values based on your needs)
            if hasattr(self.ser, 'set_buffer_size'):  # Windows only in pyserial
                self.ser.set_buffer_size(rx_size=64, tx_size=64)
            
            print(f"Serial connection opened on {com_port} with baud rate {baud_rate}")
            logger.info("Serial connection opened on " + str(com_port) + " with baud rate: " + str(baud_rate))
            return True
        except serial.SerialException as e:
            self.ser = None
            print(f"Failed to open serial connection on {com_port}: {e}")
            logger.error("Failed to open serial connection on " + str(com_port) + " : " + str(e))
            return False

    def send_serial(self, byte1, byte2, byte3):
        if self.ser:
            command = chr(byte1) + chr(byte2) + chr(byte3)
            self.ser.write(command.encode('latin-1'))
            #logger.info(command)

    def clear_serial_buffers(self):
        """Clear buffers with defined size and timeout"""
        if not self.ser:
            return
            
        try:
            # Flush both buffers
            self.ser.flush()
            
            # Read any remaining data with timeout
            if self.ser.in_waiting:
                _ = self.ser.read(self.ser.in_waiting)
                
        except Exception as e:
            print(f"Error clearing buffers: {e}")