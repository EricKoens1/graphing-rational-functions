#!/usr/bin/env python3
"""
Rational Functions Analyzer - Python Implementation
Author: EricKoens1
Purpose: Educational tool for analyzing rational functions - homework helper!

This program helps with graphing rational functions by finding:
- Domain (with interval notation)
- Vertical asymptotes
- Horizontal asymptotes
- Intercepts
- And eventually, graphing the function

A rational function has the form: f(x) = p(x) / q(x)
where p(x) and q(x) are polynomial functions, and q(x) ≠ 0.
"""

import re
from fractions import Fraction
from math import gcd
from functools import reduce


def parse_polynomial(poly_str):
    """
    Parse a polynomial string into a list of coefficients.

    Similar to the rational_zeros.py parser, but simplified for this use case.

    Args:
        poly_str: String like "x^2 - 5x + 6" or "(x-1)(x+6)"

    Returns:
        List of coefficients in descending order of degree

    Note: This version handles expanded polynomials.
    For factored forms like (x-1)(x+6), we'll need to expand them.
    """
    # Remove spaces
    poly_str = poly_str.replace(" ", "")

    # For now, return the original string for factored form parsing
    return poly_str


def parse_factored_form(factor_str):
    """
    Parse factored form like "(x-1)(x+6)" to find the zeros.

    The zeros of the denominator are the excluded values for the domain.

    Args:
        factor_str: String like "(x-1)(x+6)" or "(x+6)(x-1)"

    Returns:
        List of zeros (values that make the expression equal to 0)

    Algorithm:
    For each factor (x - a), the zero is at x = a
    For factor (x + b), the zero is at x = -b
    """
    zeros = []

    # Find all factors in the form (x ± number) or (number ± x)
    # Pattern matches: (x-1), (x+6), (x-3), etc.
    pattern = r'\(x\s*([-+])\s*(\d+(?:\.\d+)?)\)'
    matches = re.findall(pattern, factor_str)

    for sign, number in matches:
        value = float(number)
        if sign == '-':
            # (x - a) means zero at x = a
            zeros.append(value)
        else:
            # (x + b) means zero at x = -b
            zeros.append(-value)

    # Also check for factors in reverse order: (number ± x)
    pattern2 = r'\((\d+(?:\.\d+)?)\s*([-+])\s*x\)'
    matches2 = re.findall(pattern2, factor_str)

    for number, sign in matches2:
        value = float(number)
        if sign == '+':
            # (a + x) means zero at x = -a
            zeros.append(-value)
        else:
            # (a - x) means zero at x = a (but this would be -(x-a))
            zeros.append(value)

    # Sort zeros for consistent output
    zeros.sort()

    return zeros


def find_domain_exclusions(denominator_str):
    """
    Find the values excluded from the domain.

    The domain of a rational function excludes all values that make
    the denominator equal to zero.

    Args:
        denominator_str: The denominator expression as a string

    Returns:
        Sorted list of excluded x-values

    Example:
        denominator: "(x-1)(x+6)"
        Returns: [-6, 1]  (sorted)
    """
    return parse_factored_form(denominator_str)


def format_interval_notation(excluded_values):
    """
    Convert excluded values into interval notation for the domain.

    Args:
        excluded_values: Sorted list of x-values to exclude

    Returns:
        String in interval notation using Unicode symbols

    Algorithm:
    1. Sort the excluded values
    2. Create intervals between -∞, excluded values, and +∞
    3. Join with union symbol ∪

    Example:
        excluded: [-6, 1]
        Returns: "(-∞, -6) ∪ (-6, 1) ∪ (1, ∞)"
    """
    # Unicode symbols for mathematical notation
    infinity = "∞"
    union = " ∪ "

    if not excluded_values:
        # No exclusions means domain is all real numbers
        return f"(-{infinity}, {infinity})"

    # Sort to ensure correct order
    excluded = sorted(excluded_values)

    # Build intervals
    intervals = []

    # First interval: (-∞, first_excluded)
    intervals.append(f"(-{infinity}, {format_number(excluded[0])})")

    # Middle intervals: between consecutive excluded values
    for i in range(len(excluded) - 1):
        intervals.append(f"({format_number(excluded[i])}, {format_number(excluded[i+1])})")

    # Last interval: (last_excluded, ∞)
    intervals.append(f"({format_number(excluded[-1])}, {infinity})")

    # Join with union symbol
    return union.join(intervals)


def format_number(num):
    """
    Format a number for display (remove unnecessary decimals).

    Args:
        num: Number to format

    Returns:
        String representation without .0 for integers

    Example:
        1.0 → "1"
        -6.0 → "-6"
        2.5 → "2.5"
    """
    if isinstance(num, float) and num.is_integer():
        return str(int(num))
    return str(num)


def format_set_builder_notation(excluded_values):
    """
    Format the domain in set-builder notation.

    Args:
        excluded_values: List of excluded x-values

    Returns:
        String in set-builder notation

    Example:
        excluded: [-6, 1]
        Returns: "{x | x ≠ -6, 1}"
    """
    not_equal = "≠"

    if not excluded_values:
        return "{x | x ∈ ℝ}"

    excluded_str = ", ".join(format_number(x) for x in sorted(excluded_values))
    return f"{{x | x {not_equal} {excluded_str}}}"


def analyze_rational_function(numerator_str, denominator_str, verbose=True):
    """
    Analyze a rational function and find its domain.

    Args:
        numerator_str: Numerator expression (e.g., "-4x^2" or "-4*x**2")
        denominator_str: Denominator expression (e.g., "(x-1)(x+6)")
        verbose: If True, show step-by-step explanation

    Returns:
        Dictionary with analysis results
    """
    results = {
        'numerator': numerator_str,
        'denominator': denominator_str,
        'excluded_values': [],
        'domain_interval': '',
        'domain_set_builder': ''
    }

    if verbose:
        print("=" * 60)
        print("RATIONAL FUNCTION ANALYSIS")
        print("=" * 60)
        print()
        print(f"Function: g(x) = {numerator_str} / {denominator_str}")
        print()
        print("-" * 60)
        print("STEP 1: FIND DOMAIN RESTRICTIONS")
        print("-" * 60)
        print()
        print("A rational function is undefined where its denominator equals zero.")
        print(f"Denominator: {denominator_str}")
        print()

    # Find excluded values
    excluded = find_domain_exclusions(denominator_str)
    results['excluded_values'] = excluded

    if verbose:
        print("Setting denominator equal to zero:")
        print(f"{denominator_str} = 0")
        print()
        print("Using the zero-product principle, each factor must equal zero:")

        # Show individual equations
        factors = re.findall(r'\([^)]+\)', denominator_str)
        for factor in factors:
            print(f"  {factor} = 0")
        print()

        print("Solving for x:")
        for x_val in excluded:
            print(f"  x = {format_number(x_val)}")
        print()

        print(f"These values make the denominator zero, so they are EXCLUDED from the domain.")
        print()

    # Format domain in both notations
    interval_notation = format_interval_notation(excluded)
    set_builder = format_set_builder_notation(excluded)

    results['domain_interval'] = interval_notation
    results['domain_set_builder'] = set_builder

    if verbose:
        print("-" * 60)
        print("DOMAIN OF g(x)")
        print("-" * 60)
        print()
        print("Set-Builder Notation:")
        print(f"  {set_builder}")
        print()
        print("Interval Notation:")
        print(f"  {interval_notation}")
        print()
        print("=" * 60)

    return results


def get_user_input():
    """
    Get rational function input from the user.

    Returns:
        Tuple of (numerator_str, denominator_str)
    """
    print("Enter your rational function g(x) = numerator / denominator")
    print()
    print("Examples:")
    print("  Numerator: -4x^2  or  -4*x**2  or  -4x²")
    print("  Denominator: (x-1)(x+6)")
    print()

    numerator = input("Enter the numerator: ").strip()
    denominator = input("Enter the denominator: ").strip()

    return numerator, denominator


def main():
    """
    Main function - runs the Rational Functions Analyzer.
    """
    print("=" * 60)
    print("Rational Functions Analyzer")
    print("=" * 60)
    print()
    print("This tool analyzes rational functions of the form:")
    print("  g(x) = p(x) / q(x)")
    print()
    print("where p(x) and q(x) are polynomials.")
    print()

    while True:
        print("-" * 60)

        # Get input from user
        numerator, denominator = get_user_input()

        print()

        # Analyze the function
        try:
            analyze_rational_function(numerator, denominator, verbose=True)
        except Exception as e:
            print(f"Error analyzing function: {e}")
            print("Please check your input format and try again.")

        print()

        # Ask if user wants to continue
        another = input("Analyze another function? (y/n): ").strip().lower()
        if another != 'y' and another != 'yes':
            break

        print()

    print()
    print("Thank you for using Rational Functions Analyzer!")
    print()


if __name__ == "__main__":
    main()
