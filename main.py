#!/usr/bin/env python3
"""
NFA to DFA Converter Application
Main entry point for the GUI application that converts NFAs to DFAs and visualizes them.
"""

import sys
from PyQt5.QtWidgets import QApplication
from src.gui.main_window import MainWindow

def main():
    """Main function to start the application."""
    app = QApplication(sys.argv)
    app.setApplicationName("NFA to DFA Converter")
    app.setApplicationVersion("1.0.0")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
