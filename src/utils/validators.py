"""
Input Validation Utilities

This module contains utility functions for validating user input
and providing user-friendly error messages.
"""

import re
from typing import List, Tuple, Set


def validate_state_name(state: str) -> Tuple[bool, str]:
    """
    Validate a state name.
    
    Args:
        state: State name to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not state.strip():
        return False, "State name cannot be empty"
    
    # Check for valid characters (alphanumeric, underscore, hyphen)
    if not re.match(r'^[a-zA-Z0-9_-]+$', state.strip()):
        return False, f"State name '{state}' contains invalid characters. Use only letters, numbers, underscore, or hyphen."
    
    return True, ""


def validate_symbol(symbol: str) -> Tuple[bool, str]:
    """
    Validate an alphabet symbol.
    
    Args:
        symbol: Symbol to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not symbol.strip():
        return False, "Symbol cannot be empty"
    
    # Check length (should be single character or short string)
    if len(symbol.strip()) > 3:
        return False, f"Symbol '{symbol}' is too long. Use symbols of 3 characters or less."
    
    # Check for problematic characters
    if ',' in symbol or '=' in symbol:
        return False, f"Symbol '{symbol}' contains reserved characters (comma or equals sign)"
    
    return True, ""


def validate_transition_line(line: str) -> Tuple[bool, str]:
    """
    Validate a single transition line.
    
    Args:
        line: Transition line to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    line = line.strip()
    if not line:
        return True, ""  # Empty lines are okay
    
    # Check if line contains '='
    if '=' not in line:
        return False, f"Transition '{line}' missing '=' separator"
    
    # Split on '='
    parts = line.split('=')
    if len(parts) != 2:
        return False, f"Transition '{line}' has incorrect format (too many '=' signs)"
    
    left, right = parts
    
    # Validate left side (should have exactly 2 parts: state, symbol)
    left_parts = [p.strip() for p in left.split(',')]
    if len(left_parts) != 2:
        return False, f"Transition '{line}': left side should have exactly 2 parts (state, symbol)"
    
    state, symbol = left_parts
    
    # Validate state and symbol
    state_valid, state_error = validate_state_name(state)
    if not state_valid:
        return False, f"Transition '{line}': source {state_error}"
    
    symbol_valid, symbol_error = validate_symbol(symbol)
    if not symbol_valid:
        return False, f"Transition '{line}': {symbol_error}"
    
    # Validate right side (target states)
    right_parts = [p.strip() for p in right.split(',') if p.strip()]
    if not right_parts:
        return False, f"Transition '{line}': no target states specified"
    
    for target in right_parts:
        target_valid, target_error = validate_state_name(target)
        if not target_valid:
            return False, f"Transition '{line}': target {target_error}"
    
    return True, ""


def validate_comma_separated_list(input_string: str, item_validator, item_name: str) -> Tuple[bool, str]:
    """
    Validate a comma-separated list of items.
    
    Args:
        input_string: Input string to validate
        item_validator: Function to validate individual items
        item_name: Name of item type for error messages
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    items = [item.strip() for item in input_string.split(',') if item.strip()]
    
    if not items:
        return False, f"{item_name} list cannot be empty"
    
    # Check for duplicates
    if len(items) != len(set(items)):
        duplicates = [item for item in items if items.count(item) > 1]
        return False, f"Duplicate {item_name.lower()}s found: {', '.join(set(duplicates))}"
    
    # Validate each item
    for item in items:
        is_valid, error = item_validator(item)
        if not is_valid:
            return False, error
    
    return True, ""


def get_user_friendly_error(error: Exception) -> str:
    """
    Convert technical errors into user-friendly messages.
    
    Args:
        error: Exception to convert
        
    Returns:
        User-friendly error message
    """
    error_str = str(error).lower()
    
    if "start state" in error_str:
        return "Please check that your start state is included in your list of states."
    
    if "final states" in error_str:
        return "Please check that all final states are included in your list of states."
    
    if "transition" in error_str and "not in states" in error_str:
        return "Please check that all states mentioned in transitions are included in your list of states."
    
    if "not in alphabet" in error_str:
        return "Please check that all symbols used in transitions are included in your alphabet."
    
    if "invalid transition format" in error_str:
        return "Please check the format of your transitions. Use: 'state, symbol = target_states'"
    
    if "empty" in error_str:
        return "Please fill in all required fields."
    
    # Default to original error message if no specific handling
    return str(error)


def suggest_corrections(error: Exception, user_input: dict) -> List[str]:
    """
    Suggest possible corrections for common errors.
    
    Args:
        error: Exception that occurred
        user_input: Dictionary with user input data
        
    Returns:
        List of suggestion strings
    """
    suggestions = []
    error_str = str(error).lower()
    
    if "start state" in error_str and "not in states" in error_str:
        suggestions.append("Make sure your start state is spelled exactly as it appears in your states list.")
        suggestions.append("Check for extra spaces or typos in the start state field.")
    
    if "final states" in error_str and "not in states" in error_str:
        suggestions.append("Make sure all final states are spelled exactly as they appear in your states list.")
        suggestions.append("Check for extra spaces or typos in final states.")
    
    if "transition" in error_str:
        suggestions.append("Double-check the format: 'source_state, symbol = target_state1, target_state2'")
        suggestions.append("Make sure there are no extra spaces around commas and equals signs.")
        suggestions.append("Verify that all states and symbols in transitions are defined in your lists.")
    
    if "invalid transition format" in error_str:
        suggestions.append("Each transition should be on a separate line.")
        suggestions.append("Use the format: 'state, symbol = next_states'")
        suggestions.append("Example: 'q0, a = q1, q2'")
    
    return suggestions
