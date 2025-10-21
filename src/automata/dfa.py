"""
DFA (Deterministic Finite Automaton) Implementation

This module contains the DFA class and the subset construction algorithm
to convert NFAs to DFAs.
"""

from typing import Set, Dict, List, Tuple, FrozenSet
from collections import deque
from .nfa import NFA


class DFA:
    """
    Represents a Deterministic Finite Automaton (DFA).
    
    A DFA is defined by the 5-tuple (Q, Σ, δ, q0, F) where:
    - Q is the finite set of states
    - Σ is the finite alphabet
    - δ: Q × Σ → Q is the transition function
    - q0 is the start state
    - F is the set of final states
    """
    
    def __init__(self, states: Set[str], alphabet: Set[str], start_state: str,
                 final_states: Set[str], transitions: Dict[Tuple[str, str], str]):
        """
        Initialize a DFA.
        
        Args:
            states: Set of state names
            alphabet: Set of alphabet symbols
            start_state: Name of the start state
            final_states: Set of final state names
            transitions: Dictionary mapping (state, symbol) to next state
        """
        self.states = states
        self.alphabet = alphabet
        self.start_state = start_state
        self.final_states = final_states
        self.transitions = transitions
    
    def get_transition(self, state: str, symbol: str) -> str:
        """
        Get the next state from given state on given symbol.
        
        Args:
            state: Source state
            symbol: Input symbol
            
        Returns:
            Next state, or None if no transition exists
        """
        return self.transitions.get((state, symbol))
    
    def is_final_state(self, state: str) -> bool:
        """Check if a state is a final state."""
        return state in self.final_states
    
    def get_all_transitions(self) -> List[Tuple[str, str, str]]:
        """
        Get all transitions as a list of (source_state, symbol, target_state).
        
        Returns:
            List of transition tuples
        """
        return [(state, symbol, target) 
                for (state, symbol), target in self.transitions.items()]
    
    def accepts(self, input_string: str) -> bool:
        """
        Check if the DFA accepts the given input string.
        
        Args:
            input_string: String to test
            
        Returns:
            True if the string is accepted, False otherwise
        """
        current_state = self.start_state
        
        for symbol in input_string:
            if symbol not in self.alphabet:
                return False
            
            next_state = self.get_transition(current_state, symbol)
            if next_state is None:
                return False
            
            current_state = next_state
        
        return self.is_final_state(current_state)
    
    def __str__(self) -> str:
        """String representation of the DFA."""
        lines = [
            f"States: {{{', '.join(sorted(self.states))}}}",
            f"Alphabet: {{{', '.join(sorted(self.alphabet))}}}",
            f"Start state: {self.start_state}",
            f"Final states: {{{', '.join(sorted(self.final_states))}}}",
            "Transitions:"
        ]
        
        for (state, symbol), target in sorted(self.transitions.items()):
            lines.append(f"  δ({state}, {symbol}) = {target}")
        
        return '\n'.join(lines)
    
    def __repr__(self) -> str:
        """Machine-readable representation of the DFA."""
        return (f"DFA(states={self.states}, alphabet={self.alphabet}, "
                f"start_state='{self.start_state}', final_states={self.final_states}, "
                f"transitions={self.transitions})")


class SubsetConstruction:
    """
    Implements the subset construction algorithm to convert NFA to DFA.
    """
    
    @staticmethod
    def nfa_to_dfa(nfa: NFA) -> DFA:
        """
        Convert an NFA to a DFA using the subset construction algorithm.
        
        Args:
            nfa: The NFA to convert
            
        Returns:
            Equivalent DFA
        """
        # Each DFA state represents a set of NFA states
        # We'll use frozenset to make them hashable
        dfa_states: Set[FrozenSet[str]] = set()
        dfa_transitions: Dict[Tuple[FrozenSet[str], str], FrozenSet[str]] = {}
        dfa_start_state: FrozenSet[str] = frozenset({nfa.start_state})
        dfa_final_states: Set[FrozenSet[str]] = set()
        
        # Queue for BFS through state combinations
        queue = deque([dfa_start_state])
        dfa_states.add(dfa_start_state)
        
        while queue:
            current_state_set = queue.popleft()
            
            # Check if this is a final state (contains any NFA final state)
            if any(state in nfa.final_states for state in current_state_set):
                dfa_final_states.add(current_state_set)
            
            # For each symbol in the alphabet
            for symbol in nfa.alphabet:
                # Compute the set of states reachable on this symbol
                next_state_set = set()
                
                for nfa_state in current_state_set:
                    next_states = nfa.get_transitions_from_state(nfa_state, symbol)
                    next_state_set.update(next_states)
                
                if next_state_set:  # Only create transition if there are target states
                    next_state_set_frozen = frozenset(next_state_set)
                    
                    # Add transition
                    dfa_transitions[(current_state_set, symbol)] = next_state_set_frozen
                    
                    # If this is a new state, add it to the queue
                    if next_state_set_frozen not in dfa_states:
                        dfa_states.add(next_state_set_frozen)
                        queue.append(next_state_set_frozen)
        
        # Convert frozensets to readable state names
        state_name_map = SubsetConstruction._create_state_names(dfa_states)
        
        # Convert to DFA format
        dfa_states_named = set(state_name_map.values())
        dfa_start_state_named = state_name_map[dfa_start_state]
        dfa_final_states_named = {state_name_map[state] for state in dfa_final_states}
        
        dfa_transitions_named = {}
        for (state_set, symbol), next_state_set in dfa_transitions.items():
            source_name = state_name_map[state_set]
            target_name = state_name_map[next_state_set]
            dfa_transitions_named[(source_name, symbol)] = target_name
        
        return DFA(
            states=dfa_states_named,
            alphabet=nfa.alphabet,
            start_state=dfa_start_state_named,
            final_states=dfa_final_states_named,
            transitions=dfa_transitions_named
        )
    
    @staticmethod
    def _create_state_names(state_sets: Set[FrozenSet[str]]) -> Dict[FrozenSet[str], str]:
        """
        Create readable names for DFA states from NFA state sets.
        
        Args:
            state_sets: Set of frozensets representing DFA states
            
        Returns:
            Dictionary mapping frozensets to readable names
        """
        state_name_map = {}
        
        for state_set in state_sets:
            if len(state_set) == 1:
                # Single state - use the original name
                state_name_map[state_set] = next(iter(state_set))
            else:
                # Multiple states - create compound name
                sorted_states = sorted(list(state_set))
                state_name_map[state_set] = '{' + ','.join(sorted_states) + '}'
        
        return state_name_map
    
    @staticmethod
    def get_conversion_details(nfa: NFA) -> Dict[str, any]:
        """
        Get detailed information about the NFA to DFA conversion process.
        
        Args:
            nfa: The NFA to analyze
            
        Returns:
            Dictionary with conversion details including state mapping
        """
        # This is useful for debugging or educational purposes
        dfa = SubsetConstruction.nfa_to_dfa(nfa)
        
        # Count the reduction in states (if any)
        nfa_state_count = len(nfa.states)
        dfa_state_count = len(dfa.states)
        
        return {
            'original_nfa': nfa,
            'converted_dfa': dfa,
            'nfa_state_count': nfa_state_count,
            'dfa_state_count': dfa_state_count,
            'state_reduction': nfa_state_count - dfa_state_count,
            'conversion_successful': True
        }
