"""
Main Window GUI Component

This module contains the MainWindow class that provides the PyQt5 GUI
for the NFA to DFA converter application.
"""

import sys
from typing import Optional
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QTextEdit, QPushButton, QMessageBox,
    QSplitter, QGroupBox, QScrollArea, QFrame
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QIcon, QPixmap

from ..automata.nfa import NFA
from ..automata.dfa import SubsetConstruction
from .graph_visualizer import GraphVisualizer


class ConversionWorker(QThread):
    """
    Worker thread for NFA to DFA conversion to prevent GUI freezing.
    """
    conversion_complete = pyqtSignal(object)  # DFA object
    conversion_error = pyqtSignal(str)  # Error message
    
    def __init__(self, nfa: NFA):
        super().__init__()
        self.nfa = nfa
    
    def run(self):
        """Run the conversion in a separate thread."""
        try:
            dfa = SubsetConstruction.nfa_to_dfa(self.nfa)
            self.conversion_complete.emit(dfa)
        except Exception as e:
            self.conversion_error.emit(str(e))


class MainWindow(QMainWindow):
    """
    Main application window providing the GUI interface.
    """
    
    def __init__(self):
        super().__init__()
        self.current_nfa: Optional[NFA] = None
        self.current_dfa = None
        self.graph_visualizer = GraphVisualizer()
        
        self.init_ui()
        # Make window larger and resizable
        self.setMinimumSize(1400, 900)
        self.resize(1600, 1000)
        self.setMaximumSize(2400, 1600)  # Allow maximizing but with reasonable limits
        
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("NFA to DFA Converter - Enhanced UI")
        self.setGeometry(100, 100, 1600, 1000)
        
        # Set application-wide font - larger for better visibility
        app_font = QFont()
        app_font.setFamily("Segoe UI")  # Use a clear, modern font
        app_font.setPointSize(13)  # Increased from 11 to 13
        app_font.setWeight(QFont.Normal)
        self.setFont(app_font)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Create left and right panels
        left_panel = self.create_input_panel()
        right_panel = self.create_output_panel()
        
        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([600, 1000])  # Adjusted for larger window
        splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #cccccc;
                width: 3px;
            }
            QSplitter::handle:hover {
                background-color: #999999;
            }
        """)
        
        main_layout.addWidget(splitter)
        
    def create_input_panel(self) -> QWidget:
        """Create the left panel with input fields."""
        panel = QWidget()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Title
        title_label = QLabel("NFA Input Specification")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(20)  # Increased from 16 to 20
        title_font.setFamily("Segoe UI")
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #2c3e50; margin: 10px 0px;")
        layout.addWidget(title_label)
        
        # Input fields group
        input_group = QGroupBox("Automaton Definition")
        input_layout = QGridLayout()
        input_group.setLayout(input_layout)
        
        # Style the group box
        input_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                margin: 10px 0px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
                color: #34495e;
            }
        """)
        
        # States input
        states_label = QLabel("States:")
        states_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        input_layout.addWidget(states_label, 0, 0)
        self.states_input = QLineEdit()
        self.states_input.setPlaceholderText("e.g., q0, q1, q2")
        self.states_input.setFont(QFont("Segoe UI", 13))
        self.states_input.setStyleSheet("padding: 10px; border: 2px solid #bdc3c7; border-radius: 4px; font-size: 14px;")
        self.states_input.setMinimumHeight(40)
        input_layout.addWidget(self.states_input, 0, 1)
        
        # Alphabet input
        alphabet_label = QLabel("Alphabet:")
        alphabet_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        input_layout.addWidget(alphabet_label, 1, 0)
        self.alphabet_input = QLineEdit()
        self.alphabet_input.setPlaceholderText("e.g., a, b")
        self.alphabet_input.setFont(QFont("Segoe UI", 13))
        self.alphabet_input.setStyleSheet("padding: 10px; border: 2px solid #bdc3c7; border-radius: 4px; font-size: 14px;")
        self.alphabet_input.setMinimumHeight(40)
        input_layout.addWidget(self.alphabet_input, 1, 1)
        
        # Start state input
        start_label = QLabel("Start State:")
        start_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        input_layout.addWidget(start_label, 2, 0)
        self.start_state_input = QLineEdit()
        self.start_state_input.setPlaceholderText("e.g., q0")
        self.start_state_input.setFont(QFont("Segoe UI", 13))
        self.start_state_input.setStyleSheet("padding: 10px; border: 2px solid #bdc3c7; border-radius: 4px; font-size: 14px;")
        self.start_state_input.setMinimumHeight(40)
        input_layout.addWidget(self.start_state_input, 2, 1)
        
        # Final states input
        final_label = QLabel("Final States:")
        final_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        input_layout.addWidget(final_label, 3, 0)
        self.final_states_input = QLineEdit()
        self.final_states_input.setPlaceholderText("e.g., q1, q2")
        self.final_states_input.setFont(QFont("Segoe UI", 13))
        self.final_states_input.setStyleSheet("padding: 10px; border: 2px solid #bdc3c7; border-radius: 4px; font-size: 14px;")
        self.final_states_input.setMinimumHeight(40)
        input_layout.addWidget(self.final_states_input, 3, 1)
        
        layout.addWidget(input_group)
        
        # Transitions input group
        transitions_group = QGroupBox("Transition Function")
        transitions_layout = QVBoxLayout()
        transitions_group.setLayout(transitions_layout)
        
        # Style the transitions group box
        transitions_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                margin: 10px 0px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
                color: #34495e;
            }
        """)
        
        transitions_label = QLabel("Transitions (format: state, symbol = next_states):")
        transitions_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        transitions_label.setStyleSheet("color: #2c3e50; margin: 5px 0px;")
        transitions_layout.addWidget(transitions_label)
        
        self.transitions_input = QTextEdit()
        self.transitions_input.setPlaceholderText(
            "Example:\n"
            "q0, a = q0, q1\n"
            "q0, b = q0\n"
            "q1, b = q2"
        )
        self.transitions_input.setFont(QFont("Consolas", 13))  # Monospace for better alignment - larger
        self.transitions_input.setStyleSheet("""
            QTextEdit {
                padding: 12px;
                border: 2px solid #bdc3c7;
                border-radius: 4px;
                font-size: 14px;
                line-height: 1.5;
                background-color: #f8f9fa;
            }
        """)
        self.transitions_input.setMinimumHeight(180)  # Increased from 150
        self.transitions_input.setMaximumHeight(250)  # Allow more space
        transitions_layout.addWidget(self.transitions_input)
        
        layout.addWidget(transitions_group)
        
        # Control buttons
        buttons_layout = QHBoxLayout()
        
        self.convert_button = QPushButton("Convert NFA → DFA")
        self.convert_button.clicked.connect(self.convert_nfa_to_dfa)
        self.convert_button.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.convert_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                font-weight: bold;
                padding: 12px 20px;
                border: none;
                border-radius: 6px;
                font-size: 15px;
                min-height: 20px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
            QPushButton:pressed {
                background-color: #239b56;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        buttons_layout.addWidget(self.convert_button)
        
        self.clear_button = QPushButton("Clear All")
        self.clear_button.clicked.connect(self.clear_inputs)
        self.clear_button.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.clear_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                font-weight: bold;
                padding: 12px 20px;
                border: none;
                border-radius: 6px;
                font-size: 15px;
                min-height: 25px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:pressed {
                background-color: #a93226;
            }
        """)
        buttons_layout.addWidget(self.clear_button)
        
        layout.addLayout(buttons_layout)
        
        # Load example button
        self.load_example_button = QPushButton("Load Example")
        self.load_example_button.clicked.connect(self.load_example)
        self.load_example_button.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.load_example_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                font-weight: bold;
                padding: 12px 20px;
                border: none;
                border-radius: 6px;
                font-size: 15px;
                min-height: 25px;
                margin: 5px 0px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)
        layout.addWidget(self.load_example_button)
        
        # Add stretch to push everything to the top
        layout.addStretch()
        
        return panel
    
    def create_output_panel(self) -> QWidget:
        """Create the right panel for output and visualization."""
        panel = QWidget()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Title
        title_label = QLabel("Conversion Results")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(20)  # Increased from 16 to 20
        title_font.setFamily("Segoe UI")
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #2c3e50; margin: 10px 0px;")
        layout.addWidget(title_label)
        
        # Output text area
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setMaximumHeight(350)  # Much larger for better visibility
        self.output_text.setMinimumHeight(250)
        self.output_text.setPlaceholderText("Conversion results will appear here...")
        self.output_text.setFont(QFont("Consolas", 16))  # Much larger monospace font
        self.output_text.setStyleSheet("""
            QTextEdit {
                padding: 20px;
                border: 2px solid #bdc3c7;
                border-radius: 4px;
                background-color: #f8f9fa;
                font-size: 17px;
                line-height: 1.6;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.output_text)
        
        # Visualization buttons
        viz_buttons_layout = QHBoxLayout()
        
        self.visualize_button = QPushButton("Visualize DFA")
        self.visualize_button.clicked.connect(self.visualize_dfa)
        self.visualize_button.setEnabled(False)
        self.visualize_button.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.visualize_button.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                font-weight: bold;
                padding: 12px 20px;
                border: none;
                border-radius: 6px;
                font-size: 15px;
                min-height: 25px;
            }
            QPushButton:hover:enabled {
                background-color: #e67e22;
            }
            QPushButton:pressed:enabled {
                background-color: #d35400;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        viz_buttons_layout.addWidget(self.visualize_button)
        
        self.save_button = QPushButton("Save Graph")
        self.save_button.clicked.connect(self.save_graph)
        self.save_button.setEnabled(False)
        self.save_button.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.save_button.setStyleSheet("""
            QPushButton {
                background-color: #8e44ad;
                color: white;
                font-weight: bold;
                padding: 12px 20px;
                border: none;
                border-radius: 6px;
                font-size: 15px;
                min-height: 25px;
            }
            QPushButton:hover:enabled {
                background-color: #7d3c98;
            }
            QPushButton:pressed:enabled {
                background-color: #6c3483;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        viz_buttons_layout.addWidget(self.save_button)
        
        layout.addLayout(viz_buttons_layout)
        
        # Graph display area
        graph_group = QGroupBox("DFA Visualization")
        graph_layout = QVBoxLayout()
        graph_group.setLayout(graph_layout)
        
        # Style the visualization group box
        graph_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                margin: 10px 0px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
                color: #34495e;
            }
        """)
        
        # Scroll area for the graph
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setMinimumHeight(550)  # Much larger for bigger graphs
        
        self.graph_display_widget = QLabel("Graph will appear here after conversion and visualization.")
        self.graph_display_widget.setAlignment(Qt.AlignCenter)
        self.graph_display_widget.setFont(QFont("Segoe UI", 14))
        self.graph_display_widget.setStyleSheet("""
            background-color: #f8f9fa; 
            border: 2px dashed #bdc3c7; 
            border-radius: 8px;
            color: #7f8c8d;
            padding: 20px;
        """)
        self.graph_display_widget.setMinimumSize(800, 550)  # Much larger for better graph visibility
        
        scroll_area.setWidget(self.graph_display_widget)
        graph_layout.addWidget(scroll_area)
        
        layout.addWidget(graph_group)
        
        return panel
    
    def convert_nfa_to_dfa(self):
        """Handle NFA to DFA conversion."""
        try:
            # Get input values
            states_str = self.states_input.text().strip()
            alphabet_str = self.alphabet_input.text().strip()
            start_state = self.start_state_input.text().strip()
            final_states_str = self.final_states_input.text().strip()
            transitions_str = self.transitions_input.toPlainText().strip()
            
            # Validate inputs
            if not all([states_str, alphabet_str, start_state, transitions_str]):
                self.show_error("Please fill in all required fields.")
                return
            
            # Create NFA from input
            self.current_nfa = NFA.from_string_input(
                states_str, alphabet_str, start_state, final_states_str, transitions_str
            )
            
            # Disable convert button and start conversion
            self.convert_button.setEnabled(False)
            self.convert_button.setText("Converting...")
            
            # Start conversion in worker thread
            self.conversion_worker = ConversionWorker(self.current_nfa)
            self.conversion_worker.conversion_complete.connect(self.on_conversion_complete)
            self.conversion_worker.conversion_error.connect(self.on_conversion_error)
            self.conversion_worker.start()
            
        except ValueError as e:
            self.show_error(f"Invalid NFA specification: {str(e)}")
        except Exception as e:
            self.show_error(f"Unexpected error: {str(e)}")
    
    def on_conversion_complete(self, dfa):
        """Handle successful conversion completion."""
        self.current_dfa = dfa
        
        # Display results
        output_text = f"Conversion Successful!\n\n"
        output_text += f"Original NFA:\n{self.current_nfa}\n\n"
        output_text += f"Converted DFA:\n{self.current_dfa}\n"
        
        self.output_text.setPlainText(output_text)
        
        # Enable visualization buttons
        self.visualize_button.setEnabled(True)
        
        # Re-enable convert button
        self.convert_button.setEnabled(True)
        self.convert_button.setText("Convert NFA → DFA")
        
        self.show_info("NFA successfully converted to DFA!")
    
    def on_conversion_error(self, error_message):
        """Handle conversion error."""
        self.show_error(f"Conversion failed: {error_message}")
        
        # Re-enable convert button
        self.convert_button.setEnabled(True)
        self.convert_button.setText("Convert NFA → DFA")
    
    def visualize_dfa(self):
        """Visualize the converted DFA."""
        if not self.current_dfa:
            self.show_error("No DFA available for visualization.")
            return
        
        try:
            self.visualize_button.setText("Generating Graph...")
            self.visualize_button.setEnabled(False)
            
            # Generate graph visualization
            pixmap = self.graph_visualizer.create_dfa_graph(self.current_dfa)
            
            # Display in the graph widget
            self.graph_display_widget.setPixmap(pixmap)
            self.graph_display_widget.setScaledContents(True)
            
            # Enable save button
            self.save_button.setEnabled(True)
            
            self.visualize_button.setText("Visualize DFA")
            self.visualize_button.setEnabled(True)
            
        except Exception as e:
            self.show_error(f"Visualization failed: {str(e)}")
            self.visualize_button.setText("Visualize DFA")
            self.visualize_button.setEnabled(True)
    
    def save_graph(self):
        """Save the current graph visualization."""
        if not self.current_dfa:
            self.show_error("No graph available to save.")
            return
        
        try:
            filename = self.graph_visualizer.save_graph(self.current_dfa)
            self.show_info(f"Graph saved as: {filename}")
        except Exception as e:
            self.show_error(f"Failed to save graph: {str(e)}")
    
    def load_example(self):
        """Load an example NFA."""
        # Example: NFA that accepts strings ending with 'ab'
        self.states_input.setText("q0, q1, q2")
        self.alphabet_input.setText("a, b")
        self.start_state_input.setText("q0")
        self.final_states_input.setText("q2")
        self.transitions_input.setPlainText(
            "q0, a = q0, q1\n"
            "q0, b = q0\n"
            "q1, b = q2"
        )
    
    def clear_inputs(self):
        """Clear all input fields."""
        self.states_input.clear()
        self.alphabet_input.clear()
        self.start_state_input.clear()
        self.final_states_input.clear()
        self.transitions_input.clear()
        self.output_text.clear()
        
        # Reset graph display
        self.graph_display_widget.setText("Graph will appear here after conversion and visualization.")
        # Clear pixmap properly
        empty_pixmap = QPixmap()
        self.graph_display_widget.setPixmap(empty_pixmap)
        
        # Disable buttons
        self.visualize_button.setEnabled(False)
        self.save_button.setEnabled(False)
        
        # Clear current automata
        self.current_nfa = None
        self.current_dfa = None
    
    def show_error(self, message: str):
        """Show error message dialog."""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Critical)
        msg.setWindowTitle("Error")
        msg.setText(message)
        msg.setFont(QFont("Segoe UI", 12))  # Larger font for error messages
        msg.exec_()
    
    def show_info(self, message: str):
        """Show information message dialog."""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("Information")
        msg.setText(message)
        msg.setFont(QFont("Segoe UI", 12))  # Larger font for info messages
        msg.exec_()
