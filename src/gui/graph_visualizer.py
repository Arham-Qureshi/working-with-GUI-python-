"""
Graph Visualizer Component

This module contains the GraphVisualizer class that creates visual representations
of DFAs using NetworkX and Matplotlib.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import QBuffer, QIODevice
import io

from ..automata.dfa import DFA


class GraphVisualizer:
    """
    Handles visualization of DFA graphs using NetworkX and Matplotlib.
    """
    
    def __init__(self):
        """Initialize the visualizer with default settings."""
        self.figure_size = (18, 14)  # Even larger figure size
        self.node_size = 3500  # Much larger nodes
        self.font_size = 18  # Much larger node label font
        self.edge_font_size = 16  # Much larger edge label font
        self.colors = {
            'start': '#27ae60',      # Green (updated colors)
            'final': '#e74c3c',      # Red
            'start_final': '#8e44ad', # Purple
            'normal': '#3498db'      # Blue
        }
        self.last_saved_filename = None
    
    def create_dfa_graph(self, dfa: DFA) -> QPixmap:
        """
        Create a visual representation of the DFA.
        
        Args:
            dfa: The DFA to visualize
            
        Returns:
            QPixmap containing the graph image
        """
        # Create NetworkX graph
        G = nx.MultiDiGraph()
        
        # Add nodes
        for state in dfa.states:
            G.add_node(state)
        
        # Add edges with labels
        edge_labels = {}
        for (source, symbol), target in dfa.transitions.items():
            # Check if edge already exists, if so combine labels
            if G.has_edge(source, target):
                # Find existing edge data
                for key in G[source][target]:
                    existing_label = G[source][target][key].get('label', '')
                    new_label = f"{existing_label}, {symbol}" if existing_label else symbol
                    G[source][target][key]['label'] = new_label
                    edge_labels[(source, target)] = new_label
                    break
            else:
                G.add_edge(source, target, label=symbol)
                edge_labels[(source, target)] = symbol
        
        # Create the plot
        plt.figure(figsize=self.figure_size)
        plt.clf()
        
        # Use spring layout for better visualization
        pos = nx.spring_layout(G, k=3, iterations=50, seed=42)
        
        # Adjust layout to prevent overlapping
        pos = self._adjust_layout(pos, dfa.states)
        
        # Draw nodes with different colors based on type
        node_colors = []
        for state in dfa.states:
            if state == dfa.start_state and state in dfa.final_states:
                node_colors.append(self.colors['start_final'])
            elif state == dfa.start_state:
                node_colors.append(self.colors['start'])
            elif state in dfa.final_states:
                node_colors.append(self.colors['final'])
            else:
                node_colors.append(self.colors['normal'])
        
        # Draw nodes with thick borders
        nx.draw_networkx_nodes(
            G, pos, node_color=node_colors, node_size=self.node_size,
            alpha=0.95, linewidths=5, edgecolors='black'  # Much thicker borders
        )
        
        # Draw edges with much more visible arrows
        nx.draw_networkx_edges(
            G, pos, edge_color='#1a252f', arrows=True, arrowsize=50,  # Even larger arrows
            arrowstyle='-|>', width=6, alpha=1.0, connectionstyle="arc3,rad=0.2",  # Different arrow style, thicker lines
            node_size=self.node_size, node_shape='o'  # Consider node size for better arrow placement
        )
        
        # Draw node labels
        nx.draw_networkx_labels(
            G, pos, font_size=self.font_size, font_weight='bold', font_color='white',
            font_family='Segoe UI'  # Better font
        )
        
        # Draw edge labels
        edge_label_pos = {}
        for edge, label in edge_labels.items():
            source, target = edge
            if source != target:  # Not a self-loop
                x1, y1 = pos[source]
                x2, y2 = pos[target]
                edge_label_pos[edge] = ((x1 + x2) / 2, (y1 + y2) / 2 + 0.1)
            else:  # Self-loop
                x, y = pos[source]
                edge_label_pos[edge] = (x, y + 0.3)
        
        # Add edge labels manually for better control
        for edge, label_pos in edge_label_pos.items():
            plt.text(label_pos[0], label_pos[1], edge_labels[edge], 
                    fontsize=self.edge_font_size, ha='center', va='center',
                    fontweight='bold', fontfamily='Segoe UI', color='#2c3e50',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='white', 
                             alpha=0.95, edgecolor='#34495e', linewidth=2))
        
        # Add legend
        self._add_legend()
        
        # Set title
        plt.title('Deterministic Finite Automaton (DFA)', fontsize=24, fontweight='bold',
                 fontfamily='Segoe UI', color='#2c3e50', pad=30)
        
        # Remove axes
        plt.axis('off')
        
        # Adjust layout to prevent clipping
        plt.tight_layout()
        
        # Convert to QPixmap
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=200, bbox_inches='tight',  # Higher DPI
                   facecolor='white', edgecolor='none', pad_inches=0.2)
        buffer.seek(0)
        
        pixmap = QPixmap()
        pixmap.loadFromData(buffer.getvalue())
        buffer.close()
        
        plt.close()  # Close the figure to free memory
        
        return pixmap
    
    def save_graph(self, dfa: DFA, filename: str = None) -> str:
        """
        Save the DFA graph as an image file.
        
        Args:
            dfa: The DFA to save
            filename: Optional filename, auto-generated if not provided
            
        Returns:
            The filename of the saved image
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"dfa_graph_{timestamp}.png"
        
        # Ensure assets directory exists
        assets_dir = os.path.join(os.getcwd(), 'assets')
        if not os.path.exists(assets_dir):
            os.makedirs(assets_dir)
        
        full_path = os.path.join(assets_dir, filename)
        
        # Create the graph (similar to create_dfa_graph but save directly)
        G = nx.MultiDiGraph()
        
        # Add nodes
        for state in dfa.states:
            G.add_node(state)
        
        # Add edges with labels
        edge_labels = {}
        for (source, symbol), target in dfa.transitions.items():
            if G.has_edge(source, target):
                for key in G[source][target]:
                    existing_label = G[source][target][key].get('label', '')
                    new_label = f"{existing_label}, {symbol}" if existing_label else symbol
                    G[source][target][key]['label'] = new_label
                    edge_labels[(source, target)] = new_label
                    break
            else:
                G.add_edge(source, target, label=symbol)
                edge_labels[(source, target)] = symbol
        
        # Create the plot
        plt.figure(figsize=self.figure_size)
        plt.clf()
        
        # Layout
        pos = nx.spring_layout(G, k=3, iterations=50, seed=42)
        pos = self._adjust_layout(pos, dfa.states)
        
        # Node colors
        node_colors = []
        for state in dfa.states:
            if state == dfa.start_state and state in dfa.final_states:
                node_colors.append(self.colors['start_final'])
            elif state == dfa.start_state:
                node_colors.append(self.colors['start'])
            elif state in dfa.final_states:
                node_colors.append(self.colors['final'])
            else:
                node_colors.append(self.colors['normal'])
        
        # Draw the graph
        nx.draw_networkx_nodes(
            G, pos, node_color=node_colors, node_size=self.node_size,
            alpha=0.95, linewidths=5, edgecolors='black'  # Much thicker borders
        )
        
        nx.draw_networkx_edges(
            G, pos, edge_color='#1a252f', arrows=True, arrowsize=50,  # Even larger arrows
            arrowstyle='-|>', width=6, alpha=1.0, connectionstyle="arc3,rad=0.2",  # Different arrow style, thicker lines
            node_size=self.node_size, node_shape='o'  # Consider node size for better arrow placement
        )
        
        nx.draw_networkx_labels(
            G, pos, font_size=self.font_size, font_weight='bold', font_color='white',
            font_family='Segoe UI'
        )
        
        # Edge labels
        edge_label_pos = {}
        for edge, label in edge_labels.items():
            source, target = edge
            if source != target:
                x1, y1 = pos[source]
                x2, y2 = pos[target]
                edge_label_pos[edge] = ((x1 + x2) / 2, (y1 + y2) / 2 + 0.1)
            else:
                x, y = pos[source]
                edge_label_pos[edge] = (x, y + 0.3)
        
        for edge, label_pos in edge_label_pos.items():
            plt.text(label_pos[0], label_pos[1], edge_labels[edge], 
                    fontsize=self.edge_font_size, ha='center', va='center',
                    fontweight='bold', fontfamily='Segoe UI', color='#2c3e50',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='white', 
                             alpha=0.95, edgecolor='#34495e', linewidth=2))
        
        self._add_legend()
        plt.title('Deterministic Finite Automaton (DFA)', fontsize=24, fontweight='bold',
                 fontfamily='Segoe UI', color='#2c3e50', pad=30)
        plt.axis('off')
        plt.tight_layout()
        
        # Save the file
        plt.savefig(full_path, format='png', dpi=300, bbox_inches='tight',
                   facecolor='white', edgecolor='none', pad_inches=0.2)
        plt.close()
        
        self.last_saved_filename = full_path
        return full_path
    
    def _adjust_layout(self, pos: Dict[str, Tuple[float, float]], 
                      states: set) -> Dict[str, Tuple[float, float]]:
        """
        Adjust node positions to prevent overlapping and improve readability.
        
        Args:
            pos: Original positions from NetworkX layout
            states: Set of state names
            
        Returns:
            Adjusted positions
        """
        adjusted_pos = pos.copy()
        
        # If there are few nodes, spread them out more
        if len(states) <= 5:
            scale_factor = 1.5
            for state in states:
                x, y = adjusted_pos[state]
                adjusted_pos[state] = (x * scale_factor, y * scale_factor)
        
        # Ensure minimum distance between nodes
        min_distance = 0.3
        states_list = list(states)
        
        for i, state1 in enumerate(states_list):
            for state2 in states_list[i+1:]:
                x1, y1 = adjusted_pos[state1]
                x2, y2 = adjusted_pos[state2]
                
                distance = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
                
                if distance < min_distance:
                    # Move nodes apart
                    angle = np.arctan2(y2 - y1, x2 - x1)
                    move_distance = (min_distance - distance) / 2
                    
                    x1 -= move_distance * np.cos(angle)
                    y1 -= move_distance * np.sin(angle)
                    x2 += move_distance * np.cos(angle)
                    y2 += move_distance * np.sin(angle)
                    
                    adjusted_pos[state1] = (x1, y1)
                    adjusted_pos[state2] = (x2, y2)
        
        return adjusted_pos
    
    def _add_legend(self):
        """
        Add a legend to explain the node colors.
        """
        legend_elements = [
            mpatches.Patch(color=self.colors['start'], label='Start State'),
            mpatches.Patch(color=self.colors['final'], label='Final State'),
            mpatches.Patch(color=self.colors['start_final'], label='Start & Final State'),
            mpatches.Patch(color=self.colors['normal'], label='Normal State')
        ]
        
        plt.legend(handles=legend_elements, loc='upper right', 
                  bbox_to_anchor=(1, 1), framealpha=0.95, fontsize=16,
                  title='Node Types', title_fontsize=18, 
                  fancybox=True, shadow=True, borderpad=1.5)
    
    def get_last_saved_filename(self) -> str:
        """
        Get the filename of the last saved graph.
        
        Returns:
            Filename of the last saved graph, or None if no graph was saved
        """
        return self.last_saved_filename
    
    def set_style_preferences(self, node_size: int = None, font_size: int = None,
                            figure_size: Tuple[int, int] = None):
        """
        Update visualization style preferences.
        
        Args:
            node_size: Size of the nodes
            font_size: Size of the font for node labels
            figure_size: Size of the figure (width, height)
        """
        if node_size is not None:
            self.node_size = node_size
        if font_size is not None:
            self.font_size = font_size
        if figure_size is not None:
            self.figure_size = figure_size
