"""
NFA (Nondeterministic Finite Automaton) Implementation

This module contains the NFA class that represents a nondeterministic finite automaton
with methods for state management, transition handling, and validation.
"""

from typing import Set, Dict, List, Tuple
from collections import defaultdict


class NFA:
    """
    Represents a Nondeterministic Finite Automaton (NFA).
    
    An NFA is defined by the 5-tuple (Q, Σ, δ, q0, F) where:
    - Q is the finite set of states
    - Σ is the finite alphabet
    - δ: Q × Σ → P(Q) is the transition function
    - q0 is the start state
    - F is the set of final states
    """
    
    def __init__(self, states: Set[str], alphabet: Set[str], start_state: str, 
                 final_states: Set[str], transitions: Dict[Tuple[str, str], Set[str]]):
        """
        Initialize an NFA.
        
        Args:
            states: Set of state names
            alphabet: Set of alphabet symbols
            start_state: Name of the start state
            final_states: Set of final state names
            transitions: Dictionary mapping (state, symbol) to set of next states
            
        Raises:
            ValueError: If the NFA specification is invalid
        """
        self.states = states
        self.alphabet = alphabet
        self.start_state = start_state
        self.final_states = final_states
        self.transitions = transitions
        
        # Validate the NFA
        self._validate()
    
    def _validate(self) -> None:
        """
        Validate the NFA specification.
        
        Raises:
            ValueError: If any part of the NFA specification is invalid
        """
        # Check if start state is in states
        if self.start_state not in self.states:
            raise ValueError(f"Start state '{self.start_state}' not in states set")
        
        # Check if all final states are in states
        invalid_final = self.final_states - self.states
        if invalid_final:
            raise ValueError(f"Final states {invalid_final} not in states set")
        
        # Check transitions
        for (state, symbol), next_states in self.transitions.items():
            if state not in self.states:
                raise ValueError(f"Transition source state '{state}' not in states set")
            
            if symbol not in self.alphabet:
                raise ValueError(f"Transition symbol '{symbol}' not in alphabet")
            
            invalid_next = next_states - self.states
            if invalid_next:
                raise ValueError(f"Transition target states {invalid_next} not in states set")
    
    @classmethod
    def from_string_input(cls, states_str: str, alphabet_str: str, start_state: str,
                         final_states_str: str, transitions_str: str) -> 'NFA':
        """
        Create an NFA from string inputs (as would come from GUI).
        
        Args:
            states_str: Comma-separated state names
            alphabet_str: Comma-separated alphabet symbols
            start_state: Start state name
            final_states_str: Comma-separated final state names
            transitions_str: Multi-line transition specifications
            
        Returns:
            NFA instance
            
        Raises:
            ValueError: If input format is invalid
        """
        # Parse states
        states = {s.strip() for s in states_str.split(',') if s.strip()}
        if not states:
            raise ValueError("States cannot be empty")
        
        # Parse alphabet
        alphabet = {s.strip() for s in alphabet_str.split(',') if s.strip()}
        if not alphabet:
            raise ValueError("Alphabet cannot be empty")
        
        # Parse start state
        start_state = start_state.strip()
        if not start_state:
            raise ValueError("Start state cannot be empty")
        
        # Parse final states
        final_states = {s.strip() for s in final_states_str.split(',') if s.strip()}
        
        # Parse transitions
        transitions = {}
        for line in transitions_str.strip().split('\n'):
            line = line.strip()
            if not line:
                continue
                
            try:
                # Expected format: "q0, a = q1, q2"
                left, right = line.split('=', 1)
                left_parts = [p.strip() for p in left.split(',')]
                
                if len(left_parts) != 2:
                    raise ValueError(f"Invalid transition format: {line}")
                
                source_state, symbol = left_parts
                target_states = {s.strip() for s in right.split(',') if s.strip()}
                
                if not target_states:
                    raise ValueError(f"No target states specified in transition: {line}")
                
                transitions[(source_state, symbol)] = target_states
                
            except ValueError as e:
                if "split" in str(e):
                    raise ValueError(f"Invalid transition format: {line}")
                raise e
        
        return cls(states, alphabet, start_state, final_states, transitions)
    
    def get_transitions_from_state(self, state: str, symbol: str) -> Set[str]:
        """
        Get all states reachable from given state on given symbol.
        
        Args:
            state: Source state
            symbol: Input symbol
            
        Returns:
            Set of reachable states (empty set if no transitions)
        """
        return self.transitions.get((state, symbol), set())
    
    def is_valid_state(self, state: str) -> bool:
        """Check if a state is valid in this NFA."""
        return state in self.states
    
    def is_final_state(self, state: str) -> bool:
        """Check if a state is a final state."""
        return state in self.final_states
    
    def get_all_transitions(self) -> List[Tuple[str, str, Set[str]]]:
        """
        Get all transitions as a list of (source_state, symbol, target_states).
        
        Returns:
            List of transition tuples
        """
        return [(state, symbol, targets) 
                for (state, symbol), targets in self.transitions.items()]
    
    def __str__(self) -> str:
        """String representation of the NFA."""
        lines = [
            f"States: {{{', '.join(sorted(self.states))}}}",
            f"Alphabet: {{{', '.join(sorted(self.alphabet))}}}",
            f"Start state: {self.start_state}",
            f"Final states: {{{', '.join(sorted(self.final_states))}}}",
            "Transitions:"
        ]
        
        for (state, symbol), targets in sorted(self.transitions.items()):
            targets_str = ', '.join(sorted(targets))
            lines.append(f"  δ({state}, {symbol}) = {{{targets_str}}}")
        
        return '\n'.join(lines)
    
    def __repr__(self) -> str:
        """Machine-readable representation of the NFA."""
        return (f"NFA(states={self.states}, alphabet={self.alphabet}, "
                f"start_state='{self.start_state}', final_states={self.final_states}, "
                f"transitions={self.transitions})")
