"""
Unit Tests for Automata Classes

This module contains unit tests for the NFA and DFA classes,
and the subset construction algorithm.
"""

import unittest
from src.automata.nfa import NFA
from src.automata.dfa import DFA, SubsetConstruction


class TestNFA(unittest.TestCase):
    """Test cases for the NFA class."""
    
    def test_nfa_creation_basic(self):
        """Test basic NFA creation."""
        states = {'q0', 'q1', 'q2'}
        alphabet = {'a', 'b'}
        start_state = 'q0'
        final_states = {'q2'}
        transitions = {
            ('q0', 'a'): {'q0', 'q1'},
            ('q0', 'b'): {'q0'},
            ('q1', 'b'): {'q2'}
        }
        
        nfa = NFA(states, alphabet, start_state, final_states, transitions)
        
        self.assertEqual(nfa.states, states)
        self.assertEqual(nfa.alphabet, alphabet)
        self.assertEqual(nfa.start_state, start_state)
        self.assertEqual(nfa.final_states, final_states)
        self.assertEqual(nfa.transitions, transitions)
    
    def test_nfa_from_string_input(self):
        """Test NFA creation from string input."""
        nfa = NFA.from_string_input(
            states_str="q0, q1, q2",
            alphabet_str="a, b",
            start_state="q0",
            final_states_str="q2",
            transitions_str="q0, a = q0, q1\\nq0, b = q0\\nq1, b = q2"
        )
        
        self.assertEqual(nfa.states, {'q0', 'q1', 'q2'})
        self.assertEqual(nfa.alphabet, {'a', 'b'})
        self.assertEqual(nfa.start_state, 'q0')
        self.assertEqual(nfa.final_states, {'q2'})
        self.assertEqual(len(nfa.transitions), 3)
    
    def test_nfa_validation_invalid_start_state(self):
        """Test NFA validation with invalid start state."""
        with self.assertRaises(ValueError) as context:
            NFA(
                states={'q0', 'q1'},
                alphabet={'a', 'b'},
                start_state='q2',  # Not in states
                final_states={'q1'},
                transitions={('q0', 'a'): {'q1'}}
            )
        self.assertIn("Start state", str(context.exception))
    
    def test_nfa_validation_invalid_final_state(self):
        """Test NFA validation with invalid final state."""
        with self.assertRaises(ValueError) as context:
            NFA(
                states={'q0', 'q1'},
                alphabet={'a', 'b'},
                start_state='q0',
                final_states={'q2'},  # Not in states
                transitions={('q0', 'a'): {'q1'}}
            )
        self.assertIn("Final states", str(context.exception))
    
    def test_get_transitions_from_state(self):
        """Test getting transitions from a specific state."""
        nfa = NFA(
            states={'q0', 'q1'},
            alphabet={'a', 'b'},
            start_state='q0',
            final_states={'q1'},
            transitions={('q0', 'a'): {'q1'}, ('q0', 'b'): {'q0'}}
        )
        
        self.assertEqual(nfa.get_transitions_from_state('q0', 'a'), {'q1'})
        self.assertEqual(nfa.get_transitions_from_state('q0', 'b'), {'q0'})
        self.assertEqual(nfa.get_transitions_from_state('q1', 'a'), set())


class TestSubsetConstruction(unittest.TestCase):
    """Test cases for the subset construction algorithm."""
    
    def test_simple_nfa_to_dfa_conversion(self):
        """Test conversion of a simple NFA to DFA."""
        # NFA that accepts strings ending with "ab"
        nfa = NFA(
            states={'q0', 'q1', 'q2'},
            alphabet={'a', 'b'},
            start_state='q0',
            final_states={'q2'},
            transitions={
                ('q0', 'a'): {'q0', 'q1'},
                ('q0', 'b'): {'q0'},
                ('q1', 'b'): {'q2'}
            }
        )
        
        dfa = SubsetConstruction.nfa_to_dfa(nfa)
        
        self.assertIsInstance(dfa, DFA)
        self.assertEqual(dfa.alphabet, nfa.alphabet)
        self.assertEqual(dfa.start_state, 'q0')
        self.assertTrue(len(dfa.states) >= 1)
        self.assertTrue(len(dfa.final_states) >= 1)
    
    def test_already_deterministic_nfa(self):
        """Test conversion of an NFA that's already deterministic."""
        nfa = NFA(
            states={'q0', 'q1'},
            alphabet={'a', 'b'},
            start_state='q0',
            final_states={'q1'},
            transitions={
                ('q0', 'a'): {'q1'},
                ('q0', 'b'): {'q0'},
                ('q1', 'a'): {'q1'},
                ('q1', 'b'): {'q0'}
            }
        )
        
        dfa = SubsetConstruction.nfa_to_dfa(nfa)
        
        self.assertEqual(len(dfa.states), 2)
        self.assertEqual(dfa.start_state, 'q0')
        self.assertEqual(dfa.final_states, {'q1'})


class TestDFA(unittest.TestCase):
    """Test cases for the DFA class."""
    
    def test_dfa_creation(self):
        """Test basic DFA creation."""
        states = {'q0', 'q1'}
        alphabet = {'a', 'b'}
        start_state = 'q0'
        final_states = {'q1'}
        transitions = {
            ('q0', 'a'): 'q1',
            ('q0', 'b'): 'q0',
            ('q1', 'a'): 'q1',
            ('q1', 'b'): 'q0'
        }
        
        dfa = DFA(states, alphabet, start_state, final_states, transitions)
        
        self.assertEqual(dfa.states, states)
        self.assertEqual(dfa.alphabet, alphabet)
        self.assertEqual(dfa.start_state, start_state)
        self.assertEqual(dfa.final_states, final_states)
        self.assertEqual(dfa.transitions, transitions)
    
    def test_dfa_accepts_string(self):
        """Test DFA string acceptance."""
        # DFA that accepts strings with odd number of 'a's
        dfa = DFA(
            states={'even', 'odd'},
            alphabet={'a', 'b'},
            start_state='even',
            final_states={'odd'},
            transitions={
                ('even', 'a'): 'odd',
                ('even', 'b'): 'even',
                ('odd', 'a'): 'even',
                ('odd', 'b'): 'odd'
            }
        )
        
        self.assertTrue(dfa.accepts('a'))
        self.assertTrue(dfa.accepts('aaa'))
        self.assertTrue(dfa.accepts('bab'))
        self.assertFalse(dfa.accepts(''))
        self.assertFalse(dfa.accepts('aa'))
        self.assertFalse(dfa.accepts('bb'))
    
    def test_get_transition(self):
        """Test getting transitions in DFA."""
        dfa = DFA(
            states={'q0', 'q1'},
            alphabet={'a'},
            start_state='q0',
            final_states={'q1'},
            transitions={('q0', 'a'): 'q1'}
        )
        
        self.assertEqual(dfa.get_transition('q0', 'a'), 'q1')
        self.assertIsNone(dfa.get_transition('q1', 'a'))


class TestConversionExamples(unittest.TestCase):
    """Test cases for specific NFA to DFA conversion examples."""
    
    def test_strings_ending_with_ab(self):
        """Test NFA to DFA conversion for strings ending with 'ab'."""
        nfa = NFA.from_string_input(
            "q0, q1, q2",
            "a, b", 
            "q0",
            "q2",
            "q0, a = q0, q1\\nq0, b = q0\\nq1, b = q2"
        )
        
        dfa = SubsetConstruction.nfa_to_dfa(nfa)
        
        # Test some strings
        self.assertTrue(dfa.accepts('ab'))
        self.assertTrue(dfa.accepts('aab'))
        self.assertTrue(dfa.accepts('bab'))
        self.assertFalse(dfa.accepts('a'))
        self.assertFalse(dfa.accepts('ba'))
        self.assertFalse(dfa.accepts(''))
    
    def test_simple_alternation(self):
        """Test conversion of (a|b)* NFA."""
        nfa = NFA.from_string_input(
            "q0",
            "a, b",
            "q0", 
            "q0",
            "q0, a = q0\\nq0, b = q0"
        )
        
        dfa = SubsetConstruction.nfa_to_dfa(nfa)
        
        # Should accept any string
        self.assertTrue(dfa.accepts(''))
        self.assertTrue(dfa.accepts('a'))
        self.assertTrue(dfa.accepts('b'))
        self.assertTrue(dfa.accepts('ab'))
        self.assertTrue(dfa.accepts('ba'))
        self.assertTrue(dfa.accepts('aabbab'))


if __name__ == '__main__':
    unittest.main()
