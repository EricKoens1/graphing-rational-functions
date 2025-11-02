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
from math import gcd, sqrt
from functools import reduce
import numpy as np
import matplotlib.pyplot as plt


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
    Parse factored form like "(x-1)(x+6)" or "x(x+4)" to find the zeros.

    The zeros of the denominator are the excluded values for the domain.

    Args:
        factor_str: String like "(x-1)(x+6)" or "x(x+4)"

    Returns:
        List of zeros (values that make the expression equal to 0)

    Algorithm:
    For each factor (x - a), the zero is at x = a
    For factor (x + b), the zero is at x = -b
    For factor x (by itself), the zero is at x = 0
    """
    zeros = []

    # Check for standalone x (not in parentheses, not x^2)
    # This handles cases like "x(x+4)" where the first x means x=0
    # Match x at the beginning or after operators, but not x^2 or part of a number
    standalone_x_pattern = r'(?:^|[^\w])x(?![a-z]|\^)'
    if re.search(standalone_x_pattern, factor_str):
        # Check it's not part of x^2 or x^3, etc.
        if not re.search(r'x\^', factor_str.split('(')[0]):
            zeros.append(0.0)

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

    # Also check for factors like (x) - just x in parentheses
    if re.search(r'\(x\)', factor_str):
        if 0.0 not in zeros:
            zeros.append(0.0)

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


def parse_quadratic(quad_str):
    """
    Parse a quadratic expression like "x^2 + 9" or "x^2 - 5x + 6".

    Args:
        quad_str: String representing a quadratic (e.g., "x^2 + 9", "x^2-5x+6")

    Returns:
        Tuple of (a, b, c) coefficients for ax^2 + bx + c
        or None if not a valid quadratic
    """
    # Remove spaces
    s = quad_str.replace(" ", "").replace("**", "^")

    # Initialize coefficients
    a, b, c = 0, 0, 0

    # Pattern for x^2 term: coefficient (optional) * x^2
    x2_pattern = r'([+-]?\d*\.?\d*)x\^?2'
    x2_match = re.search(x2_pattern, s)
    if x2_match:
        coef = x2_match.group(1)
        if coef == '' or coef == '+':
            a = 1
        elif coef == '-':
            a = -1
        else:
            a = float(coef)

    # Pattern for x term: coefficient * x (but not x^2)
    # Look for x not followed by ^2
    x_pattern = r'([+-]?\d*\.?\d*)x(?!\^?2)'
    x_match = re.search(x_pattern, s)
    if x_match:
        coef = x_match.group(1)
        if coef == '' or coef == '+':
            b = 1
        elif coef == '-':
            b = -1
        else:
            b = float(coef)

    # Pattern for constant term: standalone number at the end
    # First, remove the x^2 and x terms from consideration
    temp_s = re.sub(r'[+-]?\d*\.?\d*x\^?2?', '', s)

    # Now look for remaining numbers
    const_pattern = r'([+-]?\d+\.?\d*)'
    const_matches = re.findall(const_pattern, temp_s)
    if const_matches:
        # Take the last number found (the constant term)
        c = float(const_matches[-1]) if const_matches else 0

    return (a, b, c)


def find_real_zeros_quadratic(a, b, c):
    """
    Find real zeros of a quadratic ax^2 + bx + c using the quadratic formula.

    Args:
        a, b, c: Coefficients of the quadratic

    Returns:
        List of real zeros, or empty list if no real zeros
    """
    # Calculate discriminant
    discriminant = b**2 - 4*a*c

    if discriminant < 0:
        # No real zeros (complex zeros only)
        return []
    elif discriminant == 0:
        # One repeated real zero
        zero = -b / (2*a)
        return [zero]
    else:
        # Two distinct real zeros
        import math
        sqrt_disc = math.sqrt(discriminant)
        zero1 = (-b + sqrt_disc) / (2*a)
        zero2 = (-b - sqrt_disc) / (2*a)
        return sorted([zero1, zero2])


def is_factored_form(expr_str):
    """
    Determine if an expression is in factored form.

    Args:
        expr_str: Expression string

    Returns:
        True if in factored form like (x-1)(x+6) or x(x+4), False otherwise
    """
    # Check if it contains parentheses with factors like (x-1)(x+6)
    if re.search(r'\([^)]*x[^)]*\)\s*\([^)]*x[^)]*\)', expr_str):
        return True

    # Also check for patterns like x(x+4) or (x)(...)
    # where x is standalone followed by parentheses
    if re.search(r'(?:^|[^\w])x\s*\([^)]*x[^)]*\)', expr_str):
        return True

    # Check for (x) followed by other factors
    if re.search(r'\(x\)\s*\(', expr_str):
        return True

    return False


def is_quadratic_form(expr_str):
    """
    Determine if an expression is in quadratic form.

    Args:
        expr_str: Expression string

    Returns:
        True if looks like a quadratic (has x^2), False otherwise
    """
    return bool(re.search(r'x\^?2', expr_str))


def is_linear_form(expr_str):
    """
    Determine if an expression is a simple linear form like "x - 7" or "2x + 3".

    Args:
        expr_str: Expression string

    Returns:
        True if looks like a linear expression (has x but no x^2), False otherwise
    """
    has_x = bool(re.search(r'x', expr_str))
    has_x_squared = bool(re.search(r'x\^?2', expr_str))
    has_parentheses = '(' in expr_str

    # Linear if it has x, no x^2, and no parentheses (not factored form)
    return has_x and not has_x_squared and not has_parentheses


def is_constant(expr_str):
    """
    Determine if an expression is just a constant (no x).

    Args:
        expr_str: Expression string

    Returns:
        True if constant (no x), False otherwise
    """
    return not bool(re.search(r'x', expr_str))


def is_higher_degree(expr_str):
    """
    Determine if an expression is degree 3 or higher.

    Args:
        expr_str: Expression string

    Returns:
        True if has x^3 or higher, False otherwise
    """
    # Check for x^3, x^4, x^5, etc. (matches x^3, x^4, ... x^99, etc.)
    return bool(re.search(r'x\^([3-9]|[1-9]\d+)', expr_str))


def find_factors(n):
    """
    Find all positive factors of n using optimized square root method.
    (Borrowed from factor-finder project)
    """
    if n == 0:
        return [1]

    n = abs(int(n))
    factors = []
    limit = int(sqrt(n)) + 1

    for i in range(1, limit):
        if n % i == 0:
            factors.append(i)
            paired = n // i
            if paired != i:
                factors.append(paired)

    return sorted(factors)


def synthetic_division(coefficients, zero):
    """
    Perform synthetic division.
    (Borrowed from rational-zeros project)

    Args:
        coefficients: List of polynomial coefficients
        zero: The value to test

    Returns:
        Tuple of (quotient_coefficients, remainder)
    """
    quotient = []
    current = 0

    for coef in coefficients:
        current = coef + current * zero
        quotient.append(current)

    remainder = quotient.pop()
    return quotient, remainder


def find_rational_zeros(poly_str, verbose=False):
    """
    Find rational zeros of a polynomial using Rational Zero Theorem.
    Simplified version from rational-zeros project.

    Args:
        poly_str: Polynomial string

    Returns:
        List of rational zeros found
    """
    # For now, return empty list - this would need full polynomial parsing
    # from the rational-zeros project. For homework, we can document this
    # as a limitation or implement later.
    if verbose:
        print("Note: For polynomials of degree 3 or higher,")
        print("manual factoring or using the full rational-zeros tool is recommended.")
        print()
    return []


def parse_linear(linear_str):
    """
    Parse a linear expression like "x - 7" or "2x + 3" to find its zero.

    Args:
        linear_str: String representing a linear expression

    Returns:
        The zero of the linear expression

    Algorithm:
        For ax + b = 0, zero is at x = -b/a
    """
    # Remove spaces
    s = linear_str.replace(" ", "")

    # Initialize coefficients
    a, b = 0, 0

    # Pattern for x term: coefficient (optional) * x
    x_pattern = r'([+-]?\d*\.?\d*)x'
    x_match = re.search(x_pattern, s)
    if x_match:
        coef = x_match.group(1)
        if coef == '' or coef == '+':
            a = 1
        elif coef == '-':
            a = -1
        else:
            a = float(coef)

    # Pattern for constant term: number not attached to x
    # Remove the x term first, then find remaining number
    temp_s = re.sub(r'[+-]?\d*\.?\d*x', '', s)
    const_pattern = r'([+-]?\d+\.?\d*)'
    const_matches = re.findall(const_pattern, temp_s)
    if const_matches:
        b = float(const_matches[0])

    # Solve ax + b = 0 -> x = -b/a
    if a != 0:
        zero = -b / a
        return zero
    else:
        return None


def find_domain_exclusions(denominator_str, verbose=True):
    """
    Find the values excluded from the domain.

    The domain of a rational function excludes all values that make
    the denominator equal to zero.

    Args:
        denominator_str: The denominator expression as a string
        verbose: If True, show the factoring/solving process

    Returns:
        Sorted list of excluded x-values

    Example:
        denominator: "(x-1)(x+6)"
        Returns: [-6, 1]  (sorted)

        denominator: "x^2 + 9"
        Returns: []  (no real zeros)

        denominator: "7"
        Returns: []  (constant, never zero)
    """
    # Check if it's just a constant (no x)
    if is_constant(denominator_str):
        if verbose:
            print("Denominator is a constant (no variable x).")
            print("A constant is never zero, so there are NO domain restrictions.")
            print()
        return []

    # Check if already in factored form
    elif is_factored_form(denominator_str):
        if verbose:
            print("Denominator is already in factored form.")
            print()
        return parse_factored_form(denominator_str)

    # Check if it's a higher-degree polynomial (degree 3+) BEFORE checking linear
    elif is_higher_degree(denominator_str):
        if verbose:
            print("Denominator is a polynomial of degree 3 or higher.")
            print()
            print("To find the domain restrictions, you need to find the zeros")
            print("of this polynomial. Options:")
            print("  1. Factor the polynomial manually")
            print("  2. Use the Rational Zero Theorem tool from the rational-zeros project")
            print("  3. Use graphing or numerical methods")
            print()
            print("For now, this tool will attempt basic factoring...")
            print()

        # Try to find rational zeros
        zeros = find_rational_zeros(denominator_str, verbose=verbose)
        return zeros

    # Check if it's a simple linear expression
    elif is_linear_form(denominator_str):
        if verbose:
            print("Denominator is a linear expression.")
            print("Setting equal to zero to find exclusion...")
            print()

        # Parse and find the zero
        zero = parse_linear(denominator_str)

        if zero is not None:
            if verbose:
                print(f"{denominator_str} = 0")
                print(f"Solving for x: x = {format_number(zero)}")
                print()
                print(f"This value makes the denominator zero, so it is EXCLUDED from the domain.")
                print()
            return [zero]
        else:
            return []

    # Check if it's a quadratic that needs factoring
    elif is_quadratic_form(denominator_str):
        if verbose:
            print("Denominator is a quadratic expression.")
            print("Attempting to find zeros using the quadratic formula...")
            print()

        # Parse the quadratic
        a, b, c = parse_quadratic(denominator_str)

        if verbose:
            # Display in standard form
            print(f"Standard form: {format_number(a)}x² ", end="")
            if b >= 0:
                print(f"+ {format_number(b)}x ", end="")
            else:
                print(f"- {format_number(abs(b))}x ", end="")
            if c >= 0:
                print(f"+ {format_number(c)}")
            else:
                print(f"- {format_number(abs(c))}")
            print()

            # Show discriminant
            discriminant = b**2 - 4*a*c
            print(f"Using quadratic formula: x = (-b ± √(b² - 4ac)) / (2a)")
            print(f"Discriminant = b² - 4ac = {format_number(b)}² - 4({format_number(a)})({format_number(c)})")
            print(f"Discriminant = {format_number(discriminant)}")
            print()

        # Find zeros
        zeros = find_real_zeros_quadratic(a, b, c)

        if verbose:
            if not zeros:
                print("Discriminant < 0: No real zeros exist!")
                print("The denominator is never zero for any real number.")
                print("Therefore, there are NO domain restrictions.")
            elif len(zeros) == 1:
                print(f"Discriminant = 0: One repeated zero at x = {format_number(zeros[0])}")
            else:
                print(f"Discriminant > 0: Two real zeros found:")
                for z in zeros:
                    print(f"  x = {format_number(z)}")
            print()

        return zeros

    else:
        # Unknown format - try to parse as factored form anyway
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


def format_intercept(num):
    """
    Format an intercept value for display with fraction and decimal.

    Args:
        num: Number to format

    Returns:
        String representation with fraction (if applicable) and decimal

    Example:
        1.0 → "1"
        0.333333 → "1/3 ≈ 0.3333"
        2.5 → "5/2 = 2.5"
    """
    from fractions import Fraction

    if isinstance(num, (int, float)):
        # If it's an integer, just return it
        if num == int(num):
            return str(int(num))

        # Convert to fraction
        frac = Fraction(num).limit_denominator(10000)
        decimal_str = f"{num:.4f}".rstrip('0').rstrip('.')

        # If the fraction equals the decimal exactly, use =, otherwise use ≈
        if abs(float(frac) - num) < 0.0001:
            return f"{frac} = {decimal_str}"
        else:
            return f"{frac} ≈ {decimal_str}"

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


def get_degree_and_leading_coefficient(expr_str):
    """
    Get the degree and leading coefficient of a polynomial expression.

    Args:
        expr_str: Polynomial expression string

    Returns:
        Tuple of (degree, leading_coefficient)
    """
    expr_str = expr_str.replace(" ", "").replace("**", "^")

    # Find the highest degree term
    max_degree = 0
    leading_coef = 0

    # Check for x^n terms
    pattern = r'([+-]?\d*\.?\d*)x\^(\d+)'
    matches = re.findall(pattern, expr_str)

    for coef_str, degree_str in matches:
        degree = int(degree_str)
        if degree > max_degree:
            max_degree = degree
            if coef_str == '' or coef_str == '+':
                leading_coef = 1
            elif coef_str == '-':
                leading_coef = -1
            else:
                leading_coef = float(coef_str)

    # Check for x^2 (might be written as x2 or x^2)
    if re.search(r'x\^?2', expr_str) and max_degree < 2:
        pattern2 = r'([+-]?\d*\.?\d*)x\^?2'
        match = re.search(pattern2, expr_str)
        if match:
            max_degree = 2
            coef_str = match.group(1)
            if coef_str == '' or coef_str == '+':
                leading_coef = 1
            elif coef_str == '-':
                leading_coef = -1
            else:
                leading_coef = float(coef_str)

    # Check for x^1 (just x)
    if re.search(r'x(?!\^)', expr_str) and max_degree < 1:
        pattern3 = r'([+-]?\d*\.?\d*)x(?!\^)'
        match = re.search(pattern3, expr_str)
        if match:
            max_degree = 1
            coef_str = match.group(1)
            if coef_str == '' or coef_str == '+':
                leading_coef = 1
            elif coef_str == '-':
                leading_coef = -1
            else:
                leading_coef = float(coef_str)

    # Check for x^0 (constant only) - if no x found at all
    if max_degree == 0 and not re.search(r'x', expr_str):
        # It's just a constant
        const_match = re.search(r'([+-]?\d+\.?\d*)', expr_str)
        if const_match:
            leading_coef = float(const_match.group(1))

    return max_degree, leading_coef


def find_horizontal_asymptote(numerator_str, denominator_str, verbose=True, graphing_mode=False):
    """
    Find the horizontal asymptote of a rational function.

    Rules:
    - If degree(numerator) < degree(denominator): y = 0
    - If degree(numerator) = degree(denominator): y = leading_coef_num / leading_coef_den
    - If degree(numerator) > degree(denominator): no horizontal asymptote

    Args:
        numerator_str: Numerator expression
        denominator_str: Denominator expression
        verbose: Show step-by-step work

    Returns:
        String describing the horizontal asymptote or None
    """
    if verbose:
        print("-" * 60)
        if graphing_mode:
            print("STEP 5: FIND HORIZONTAL ASYMPTOTE")
        else:
            print("STEP 3: FIND HORIZONTAL ASYMPTOTE")
        print("-" * 60)
        print()
        print("Rule: Compare degrees of numerator and denominator")
        print("  • If degree(p) < degree(q): y = 0")
        print("  • If degree(p) = degree(q): y = (leading coef of p) / (leading coef of q)")
        print("  • If degree(p) > degree(q): No horizontal asymptote")
        print()

    # Get degrees and leading coefficients
    deg_num, leading_num = get_degree_and_leading_coefficient(numerator_str)
    deg_den, leading_den = get_degree_and_leading_coefficient(denominator_str)

    if verbose:
        print(f"Numerator p(x) = {numerator_str}")
        print(f"  Degree: {deg_num}")
        print(f"  Leading coefficient: {format_number(leading_num)}")
        print()
        print(f"Denominator q(x) = {denominator_str}")
        print(f"  Degree: {deg_den}")
        print(f"  Leading coefficient: {format_number(leading_den)}")
        print()

    # Determine horizontal asymptote
    if deg_num < deg_den:
        result = "y = 0"
        if verbose:
            print(f"Since degree of numerator ({deg_num}) < degree of denominator ({deg_den}):")
            print(f"Horizontal Asymptote: {result}")
    elif deg_num == deg_den:
        if leading_den != 0:
            ratio = leading_num / leading_den
            result = f"y = {format_number(ratio)}"
            if verbose:
                print(f"Since degree of numerator ({deg_num}) = degree of denominator ({deg_den}):")
                print(f"Horizontal Asymptote: y = {format_number(leading_num)} / {format_number(leading_den)} = {format_number(ratio)}")
        else:
            result = None
            if verbose:
                print("Error: Leading coefficient of denominator is zero")
    else:  # deg_num > deg_den
        result = None
        if verbose:
            print(f"Since degree of numerator ({deg_num}) > degree of denominator ({deg_den}):")
            print("Horizontal Asymptote: None")
            print("(The function has an oblique/slant asymptote instead)")

    if verbose:
        print()

    return result


def find_slant_asymptote(numerator_str, denominator_str, verbose=True, graphing_mode=False):
    """
    Find the slant (oblique) asymptote if it exists.

    A slant asymptote exists when degree(numerator) = degree(denominator) + 1
    We find it by performing polynomial long division.

    Args:
        numerator_str: Numerator polynomial
        denominator_str: Denominator polynomial
        verbose: Show work
        graphing_mode: Whether in graphing mode

    Returns:
        String like "y = 2x + 3" or None if no slant asymptote
    """
    deg_num, leading_num = get_degree_and_leading_coefficient(numerator_str)
    deg_den, leading_den = get_degree_and_leading_coefficient(denominator_str)

    if verbose and graphing_mode:
        print("-" * 60)
        print("STEP 5B: FIND SLANT ASYMPTOTE")
        print("-" * 60)
        print()
        print("Rule: Slant asymptote exists when degree(p) = degree(q) + 1")
        print("Found by polynomial long division")
        print()

    # Slant asymptote only exists when deg(num) = deg(den) + 1
    if deg_num != deg_den + 1:
        if verbose and graphing_mode:
            print(f"Degree of numerator ({deg_num}) ≠ degree of denominator ({deg_den}) + 1")
            print("Slant Asymptote: None")
            print()
        return None

    # For simple cases, we can approximate the slant asymptote
    # by evaluating at large x values
    # The slant asymptote is y = mx + b where we find m and b

    if verbose and graphing_mode:
        print(f"Degree of numerator ({deg_num}) = degree of denominator ({deg_den}) + 1")
        print("Slant asymptote exists!")
        print()

    # Perform polynomial division to get exact answer
    # For degree 2/degree 1, we can do simple division
    try:
        # Parse the coefficients from numerator and denominator
        # This is a simplified approach for common cases

        # For the slant asymptote, we just need the quotient (ignore remainder)
        # The quotient will be a linear function: y = mx + b

        # Get leading coefficients to find slope
        m = leading_num / leading_den

        # For the constant term, we need to do a bit more work
        # For now, use a hybrid approach: get slope exactly, then find intercept numerically

        # Evaluate at a large x to find the intercept
        x_large = 1000
        y_large = evaluate_function(numerator_str, denominator_str, x_large)

        if y_large is None:
            return None

        # At large x, f(x) ≈ mx + b, so b ≈ f(x) - mx
        b = y_large - m * x_large

        # Round to integers or simple fractions if very close
        # For slope m
        if abs(m - round(m)) < 0.01:
            m = round(m)

        # For intercept b - be more aggressive with rounding since numerical errors accumulate
        if abs(b) < 0.5:  # If intercept is close to 0, treat it as 0
            b = 0
        elif abs(b - round(b)) < 0.5:  # Otherwise round to nearest integer if close
            b = round(b)

        # Format the equation
        if abs(b) < 0.0001:
            result = f"y = {format_number(m)}x"
        elif b > 0:
            result = f"y = {format_number(m)}x + {format_number(b)}"
        else:
            result = f"y = {format_number(m)}x - {format_number(abs(b))}"

        if verbose and graphing_mode:
            print(f"Slant Asymptote: {result}")
            print()

        return result
    except:
        return None


def find_symmetry(numerator_str, denominator_str, verbose=True):
    """
    Determine if the function has y-axis symmetry, origin symmetry, or neither.

    Rules:
    - Y-axis symmetry (even function): f(-x) = f(x)
    - Origin symmetry (odd function): f(-x) = -f(x)
    - Neither: f(-x) ≠ f(x) and f(-x) ≠ -f(x)

    Args:
        numerator_str: Numerator expression
        denominator_str: Denominator expression
        verbose: Show work

    Returns:
        String: "y-axis", "origin", or "neither"
    """
    if verbose:
        print("-" * 60)
        print("STEP 1: DETERMINE SYMMETRY")
        print("-" * 60)
        print()
        print("Test: Replace x with -x and compare to original")
        print("  • If f(-x) = f(x): y-axis symmetry (even function)")
        print("  • If f(-x) = -f(x): origin symmetry (odd function)")
        print("  • Otherwise: no symmetry")
        print()

    # Test by evaluating f(x) and f(-x) at several points and comparing
    test_values = [1, 2, 3, 5]

    try:
        f_x_values = []
        f_neg_x_values = []

        for x in test_values:
            # Evaluate f(x)
            f_x = evaluate_function(numerator_str, denominator_str, x)
            if f_x is None:
                continue
            f_x_values.append(f_x)

            # Evaluate f(-x)
            f_neg_x = evaluate_function(numerator_str, denominator_str, -x)
            if f_neg_x is None:
                continue
            f_neg_x_values.append(f_neg_x)

        if len(f_x_values) < 2:
            # Not enough points to determine
            symmetry = "neither"
        else:
            # Check for y-axis symmetry: f(-x) = f(x)
            y_axis_sym = True
            for i in range(len(f_x_values)):
                if abs(f_neg_x_values[i] - f_x_values[i]) > 0.0001:
                    y_axis_sym = False
                    break

            # Check for origin symmetry: f(-x) = -f(x)
            origin_sym = True
            for i in range(len(f_x_values)):
                if abs(f_neg_x_values[i] - (-f_x_values[i])) > 0.0001:
                    origin_sym = False
                    break

            if y_axis_sym:
                symmetry = "y-axis (even function)"
            elif origin_sym:
                symmetry = "origin (odd function)"
            else:
                symmetry = "neither"
    except:
        symmetry = "neither"

    if verbose:
        print(f"f(x) = {numerator_str} / {denominator_str}")
        print()
        print(f"Testing symmetry by evaluating at multiple points...")
        print(f"Result: {symmetry}")
        print()

    return symmetry


def find_y_intercept(numerator_str, denominator_str, verbose=True):
    """
    Find the y-intercept by evaluating f(0).

    Args:
        numerator_str: Numerator expression
        denominator_str: Denominator expression
        verbose: Show work

    Returns:
        Float value of y-intercept or None if undefined at x=0
    """
    if verbose:
        print("-" * 60)
        print("STEP 2: FIND Y-INTERCEPT")
        print("-" * 60)
        print()
        print("Y-intercept: Evaluate f(0)")
        print()

    # Use evaluate_function to properly evaluate at x=0
    try:
        y_int = evaluate_function(numerator_str, denominator_str, 0)

        if y_int is None:
            if verbose:
                print("f(0) is undefined (denominator = 0 at x = 0)")
                print("Y-intercept: None")
                print()
            return None

        if verbose:
            print(f"f(0) = {format_number(y_int)}")
            print(f"Y-intercept: {format_number(y_int)}")
            if abs(y_int) < 0.0001:
                print("The graph passes through the origin.")
            print()

        return y_int
    except:
        if verbose:
            print("Y-intercept: Unable to determine")
            print()
        return None


def find_x_intercepts(numerator_str, verbose=True):
    """
    Find x-intercept(s) by solving p(x) = 0.

    Args:
        numerator_str: Numerator expression
        verbose: Show work

    Returns:
        List of x-intercepts
    """
    if verbose:
        print("-" * 60)
        print("STEP 3: FIND X-INTERCEPT(S)")
        print("-" * 60)
        print()
        print("X-intercepts: Solve p(x) = 0 (numerator = 0)")
        print()

    # Find zeros of numerator
    x_intercepts = find_zeros_of_expression(numerator_str, verbose=False)

    if verbose:
        if x_intercepts:
            print(f"Setting numerator = 0:")
            print(f"{numerator_str} = 0")
            print()
            print("Solutions:")
            for x in x_intercepts:
                print(f"  x = {format_number(x)}")
            if 0 in x_intercepts or 0.0 in x_intercepts:
                print("The graph passes through the origin.")
        else:
            print("No x-intercepts (numerator has no real zeros)")
        print()

    return x_intercepts


def evaluate_function(numerator_str, denominator_str, x_value):
    """
    Evaluate f(x) = numerator/denominator at a specific x value.

    This is a simplified evaluation - for complex expressions,
    would need proper expression parser.

    Args:
        numerator_str: Numerator expression
        denominator_str: Denominator expression
        x_value: The x value to evaluate at

    Returns:
        The function value or None if undefined
    """
    try:
        # Prepare expressions for evaluation
        num_expr = numerator_str
        den_expr = denominator_str

        # Add multiplication signs where needed (e.g., "7x" -> "7*x", "x(" -> "x*(")
        import re
        num_expr = re.sub(r'(\d)([x])', r'\1*\2', num_expr)  # 7x -> 7*x
        num_expr = re.sub(r'([x])([\(])', r'\1*\2', num_expr)  # x( -> x*(
        num_expr = re.sub(r'([\)])([x])', r'\1*\2', num_expr)  # )x -> )*x

        den_expr = re.sub(r'(\d)([x])', r'\1*\2', den_expr)  # 7x -> 7*x
        den_expr = re.sub(r'([x])([\(])', r'\1*\2', den_expr)  # x( -> x*(
        den_expr = re.sub(r'([\)])([x])', r'\1*\2', den_expr)  # )x -> )*x

        # Replace x with the value
        num_expr = num_expr.replace('x', f'({x_value})')
        den_expr = den_expr.replace('x', f'({x_value})')

        # Replace ^ with ** for exponentiation
        num_expr = num_expr.replace('^', '**')
        den_expr = den_expr.replace('^', '**')

        # Evaluate
        num_val = eval(num_expr)
        den_val = eval(den_expr)

        if den_val == 0:
            return None  # Undefined

        return num_val / den_val
    except Exception as e:
        return None


def generate_plot_points(x_intercepts, vertical_asymptotes, num_points=2):
    """
    Generate x-values for plotting the function.

    Strategy:
    - Evaluate at all integer points from -10 to 10
    - Skip points that are exactly on vertical asymptotes or holes

    Args:
        x_intercepts: List of x-intercepts
        vertical_asymptotes: List of vertical asymptotes
        num_points: Number of points to suggest per region (unused, kept for compatibility)

    Returns:
        Sorted list of x-values to evaluate
    """
    plot_points = []

    # Generate all integer points from -10 to 10
    for x in range(-10, 11):
        plot_points.append(x)

    return sorted(plot_points)


def find_plot_points(numerator_str, denominator_str, x_intercepts, vertical_asymptotes, verbose=True):
    """
    Generate and evaluate plot points for graphing.

    Args:
        numerator_str: Numerator expression
        denominator_str: Denominator expression
        x_intercepts: List of x-intercepts
        vertical_asymptotes: List of vertical asymptotes
        verbose: Show work

    Returns:
        Dictionary mapping x-values to f(x) values
    """
    if verbose:
        print("-" * 60)
        print("STEP 6: PLOT POINTS")
        print("-" * 60)
        print()
        print("Evaluate the function at strategic x-values:")
        print("  • Between intercepts and asymptotes")
        print("  • Beyond the extremes on both sides")
        print()

    # Generate plot points
    x_values = generate_plot_points(x_intercepts, vertical_asymptotes)

    # Evaluate at each point
    plot_data = {}

    if verbose:
        print("x-values to evaluate:", ', '.join(str(x) for x in x_values))
        print()
        print("Evaluating f(x):")
        print()

    for x in x_values:
        f_x = evaluate_function(numerator_str, denominator_str, x)
        plot_data[x] = f_x

        if verbose:
            if f_x is not None:
                print(f"  f({format_number(x)}) = {format_number(f_x)}")
            else:
                print(f"  f({format_number(x)}) = undefined")

    if verbose:
        print()

    return plot_data


def find_zeros_of_expression(expr_str, verbose=False):
    """
    Find zeros of any expression (used for numerator zeros).

    Args:
        expr_str: Expression string
        verbose: Show work

    Returns:
        List of zeros
    """
    # Reuse the same logic as find_domain_exclusions
    return find_domain_exclusions(expr_str, verbose=verbose)


def find_vertical_asymptotes_and_holes(numerator_str, denominator_str, verbose=True):
    """
    Find vertical asymptotes and holes for a rational function.

    Key concepts:
    - If x=a makes denominator zero but NOT numerator zero → VERTICAL ASYMPTOTE
    - If x=a makes BOTH numerator AND denominator zero → HOLE (removable discontinuity)

    Args:
        numerator_str: Numerator expression
        denominator_str: Denominator expression
        verbose: Show step-by-step work

    Returns:
        Tuple of (vertical_asymptotes_list, holes_list)
    """
    if verbose:
        print("-" * 60)
        print("STEP 2: FIND VERTICAL ASYMPTOTES AND HOLES")
        print("-" * 60)
        print()
        print("Key Rule:")
        print("  • If x=a makes q(x)=0 but p(x)≠0 → VERTICAL ASYMPTOTE at x=a")
        print("  • If x=a makes BOTH p(x)=0 AND q(x)=0 → HOLE at x=a")
        print()

    # Find zeros of denominator (these are candidates)
    if verbose:
        print("Finding zeros of denominator q(x):")
        print(f"q(x) = {denominator_str}")
        print()

    denominator_zeros = find_domain_exclusions(denominator_str, verbose=False)

    if verbose and denominator_zeros:
        print(f"Zeros of denominator: {', '.join(format_number(z) for z in denominator_zeros)}")
        print()
    elif verbose:
        print("Denominator has no real zeros.")
        print("Therefore, NO vertical asymptotes and NO holes.")
        print()
        return [], []

    # Find zeros of numerator
    if verbose:
        print("Finding zeros of numerator p(x):")
        print(f"p(x) = {numerator_str}")
        print()

    numerator_zeros = find_zeros_of_expression(numerator_str, verbose=False)

    if verbose and numerator_zeros:
        print(f"Zeros of numerator: {', '.join(format_number(z) for z in numerator_zeros)}")
        print()
    elif verbose:
        print("Numerator has no real zeros.")
        print()

    # Classify each denominator zero
    vertical_asymptotes = []
    holes = []

    if verbose:
        print("Analyzing each zero of the denominator:")
        print()

    for zero in denominator_zeros:
        # Check if this zero also makes the numerator zero
        is_also_numerator_zero = any(abs(zero - nz) < 0.0001 for nz in numerator_zeros)

        if is_also_numerator_zero:
            holes.append(zero)
            if verbose:
                print(f"  x = {format_number(zero)}: Makes BOTH p(x)=0 and q(x)=0 → HOLE")
        else:
            vertical_asymptotes.append(zero)
            if verbose:
                print(f"  x = {format_number(zero)}: Makes q(x)=0 but p(x)≠0 → VERTICAL ASYMPTOTE")

    if verbose:
        print()
        print("-" * 60)
        print("RESULTS:")
        print("-" * 60)
        print()

        if vertical_asymptotes:
            print("Vertical Asymptote(s):")
            for va in vertical_asymptotes:
                print(f"  x = {format_number(va)}")
        else:
            print("Vertical Asymptote(s): None")

        print()

        if holes:
            print("Hole(s):")
            for hole in holes:
                print(f"  x = {format_number(hole)}")
        else:
            print("Hole(s): None")

        print()

    return vertical_asymptotes, holes


def analyze_rational_function(numerator_str, denominator_str, verbose=True, graphing_mode=False):
    """
    Analyze a rational function and find its domain, vertical asymptotes, and holes.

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
        'domain_set_builder': '',
        'vertical_asymptotes': [],
        'holes': [],
        'horizontal_asymptote': None,
        'symmetry': None,
        'y_intercept': None,
        'x_intercepts': []
    }

    if verbose:
        print("=" * 60)
        if graphing_mode:
            print("7-STEP GRAPHING STRATEGY")
        else:
            print("RATIONAL FUNCTION ANALYSIS")
        print("=" * 60)
        print()
        print(f"Function: g(x) = {numerator_str} / {denominator_str}")
        print()

    # Always calculate symmetry, y-intercept, and x-intercepts
    # But only show detailed steps in graphing mode
    symmetry = find_symmetry(numerator_str, denominator_str, verbose=(verbose and graphing_mode))
    results['symmetry'] = symmetry

    y_int = find_y_intercept(numerator_str, denominator_str, verbose=(verbose and graphing_mode))
    results['y_intercept'] = y_int

    x_ints = find_x_intercepts(numerator_str, verbose=(verbose and graphing_mode))
    results['x_intercepts'] = x_ints

    if verbose:
        if not graphing_mode:
            print("-" * 60)
            print("STEP 1: FIND DOMAIN RESTRICTIONS")
            print("-" * 60)
        else:
            print("-" * 60)
            print("STEP 4: FIND VERTICAL ASYMPTOTES & DOMAIN")
            print("-" * 60)
        print()
        print("A rational function is undefined where its denominator equals zero.")
        print(f"Denominator: {denominator_str}")
        print()

    # Find excluded values
    excluded = find_domain_exclusions(denominator_str, verbose=verbose)
    results['excluded_values'] = excluded

    if verbose and excluded:
        # Only show this section if there are excluded values from factored form
        if is_factored_form(denominator_str):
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

    # Find vertical asymptotes and holes
    vertical_asymptotes, holes = find_vertical_asymptotes_and_holes(
        numerator_str, denominator_str, verbose=verbose
    )
    results['vertical_asymptotes'] = vertical_asymptotes
    results['holes'] = holes

    # IMPORTANT: Remove holes from x-intercepts
    # If a point is a hole, it's NOT an x-intercept (the function is undefined there)
    if holes and x_ints:
        original_x_ints = x_ints.copy()
        x_ints = [x for x in x_ints if not any(abs(x - h) < 0.0001 for h in holes)]
        results['x_intercepts'] = x_ints

        # If we removed any, show a note
        if verbose and len(x_ints) < len(original_x_ints):
            removed = [x for x in original_x_ints if x not in x_ints]
            print(f"Note: x = {', '.join(format_number(r) for r in removed)} removed from x-intercepts")
            print(f"      (These are holes, where the function is undefined)")
            print()

    # Find horizontal asymptote
    horizontal_asymptote = find_horizontal_asymptote(
        numerator_str, denominator_str, verbose=verbose, graphing_mode=graphing_mode
    )
    results['horizontal_asymptote'] = horizontal_asymptote

    # Find slant asymptote (if no horizontal asymptote)
    slant_asymptote = find_slant_asymptote(
        numerator_str, denominator_str, verbose=verbose, graphing_mode=graphing_mode
    )
    results['slant_asymptote'] = slant_asymptote

    # Display summary BEFORE asking for plot points
    if verbose:
        # Display comprehensive summary
        print("=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print()
        print(f"Function: f(x) = {numerator_str} / {denominator_str}")
        print()

        # Symmetry - always show
        print(f"Symmetry: {results['symmetry']}")

        # Y-intercept - always show
        if results['y_intercept'] is not None:
            print(f"Y-intercept: {format_intercept(results['y_intercept'])}")
        else:
            print("Y-intercept: None (undefined at x=0)")

        # X-intercepts - always show
        if results['x_intercepts']:
            x_int_str = ', '.join(format_intercept(x) for x in results['x_intercepts'])
            print(f"X-intercept(s): {x_int_str}")
        else:
            print("X-intercept(s): None")
        print()

        # Domain
        if excluded:
            print(f"Domain: All real numbers except x = {', '.join(format_number(x) for x in excluded)}")
        else:
            print("Domain: All real numbers")
        print(f"  Interval notation: {interval_notation}")
        print()

        # Vertical Asymptotes
        if vertical_asymptotes:
            va_str = ', '.join(f"x = {format_number(va)}" for va in vertical_asymptotes)
            print(f"Vertical asymptote(s): {va_str}")
        else:
            print("Vertical asymptote(s): None")

        # Holes
        if holes:
            hole_str = ', '.join(f"x = {format_number(h)}" for h in holes)
            print(f"Hole(s): {hole_str}")
        else:
            print("Hole(s): None")

        # Horizontal Asymptote
        if horizontal_asymptote:
            print(f"Horizontal asymptote: {horizontal_asymptote}")
        else:
            print("Horizontal asymptote: None")

        # Slant Asymptote
        if slant_asymptote:
            print(f"Slant asymptote: {slant_asymptote}")
        else:
            print("Slant asymptote: None")

        print()
        print("=" * 60)
        print()

    # Ask user for plot points (Step 6 in graphing mode)
    if graphing_mode:
        print("-" * 60)
        print("STEP 6: PLOT POINTS")
        print("-" * 60)
        print()
        print("Enter 6 x-values to evaluate (you can use fractions like -1/2 or decimals):")
        print()

        x_values = []
        for i in range(6):
            while True:
                try:
                    x_input = input(f"  x{i+1} = ").strip()

                    # Parse the input - could be integer, decimal, or fraction
                    if '/' in x_input:
                        # Fraction like -1/2
                        parts = x_input.split('/')
                        x_val = float(parts[0]) / float(parts[1])
                    else:
                        x_val = float(x_input)

                    x_values.append(x_val)
                    break
                except:
                    print("    Invalid input. Please enter a number or fraction (e.g., -1/2, 3.5, 7)")

        print()
        print("Evaluating f(x) at the specified points:")
        print()

        plot_data = {}
        for x in x_values:
            f_x = evaluate_function(numerator_str, denominator_str, x)
            plot_data[x] = f_x

            if f_x is None:
                print(f"  f({format_number(x)}) = undefined")
            else:
                # Display both fraction and decimal forms
                if isinstance(f_x, (int, float)):
                    if f_x == int(f_x):
                        print(f"  f({format_number(x)}) = {int(f_x)}")
                    else:
                        frac = Fraction(f_x).limit_denominator(10000)
                        decimal_str = f"{f_x:.4f}".rstrip('0').rstrip('.')
                        print(f"  f({format_number(x)}) = {frac} ≈ {decimal_str}")

        print()
        results['plot_points'] = plot_data

        # Generate many additional points for smooth graphing (behind the scenes)
        # Determine the range based on user's points
        if x_values:
            x_min = min(x_values)
            x_max = max(x_values)
            # Extend the range a bit
            x_range_start = x_min - 5
            x_range_end = x_max + 5
        else:
            x_range_start = -10
            x_range_end = 10

        # Generate 100 evenly spaced points for smooth graph
        import numpy as np
        graph_x_values = np.linspace(x_range_start, x_range_end, 100)

        # Evaluate at all these points for graphing
        graph_plot_data = {}
        for x in graph_x_values:
            f_x = evaluate_function(numerator_str, denominator_str, x)
            graph_plot_data[x] = f_x

        # Store both: user's points (for display) and graph points (for plotting)
        results['graph_points'] = graph_plot_data
    else:
        results['plot_points'] = {}
        results['graph_points'] = {}

    # STEP 7: Display matplotlib graph (if in graphing mode and we have plot points)
    if verbose and graphing_mode and 'plot_points' in results and len(results['plot_points']) > 0:
        # Use graph_points for smooth plotting, not just the 6 user points
        plot_matplotlib_graph(
            numerator_str,
            denominator_str,
            results['graph_points'],  # Use the 100 points for smooth graph
            vertical_asymptotes,
            horizontal_asymptote,
            results['x_intercepts']
        )

    if verbose:
        print()
        print("=" * 60)

    return results


def plot_matplotlib_graph(numerator_str, denominator_str, plot_points_dict, vertical_asymptotes, horizontal_asymptote, x_intercepts):
    """
    Create a beautiful matplotlib graph of the rational function.

    Args:
        numerator_str: Numerator expression
        denominator_str: Denominator expression
        plot_points_dict: Dictionary of {x: f(x)} values
        vertical_asymptotes: List of vertical asymptotes
        horizontal_asymptote: Horizontal asymptote string (e.g., "y = 2")
        x_intercepts: List of x-intercepts
    """
    print()
    print("=" * 60)
    print("STEP 7: GRAPH THE FUNCTION")
    print("=" * 60)
    print()

    # Create figure and axis
    plt.figure(figsize=(10, 8))
    ax = plt.gca()

    # Generate smooth curve data (use many points for smooth curves)
    x_range = np.linspace(-10, 10, 1000)
    y_values = []

    for x in x_range:
        try:
            # Prepare expressions for evaluation
            num_expr = numerator_str
            den_expr = denominator_str

            # Add multiplication signs
            num_expr = re.sub(r'(\d)([x])', r'\1*\2', num_expr)
            num_expr = re.sub(r'([x])([\(])', r'\1*\2', num_expr)
            num_expr = re.sub(r'([\)])([x])', r'\1*\2', num_expr)

            den_expr = re.sub(r'(\d)([x])', r'\1*\2', den_expr)
            den_expr = re.sub(r'([x])([\(])', r'\1*\2', den_expr)
            den_expr = re.sub(r'([\)])([x])', r'\1*\2', den_expr)

            # Replace x with value
            num_expr = num_expr.replace('x', f'({x})')
            den_expr = den_expr.replace('x', f'({x})')

            # Replace ^ with **
            num_expr = num_expr.replace('^', '**')
            den_expr = den_expr.replace('^', '**')

            # Evaluate
            num_val = eval(num_expr)
            den_val = eval(den_expr)

            if abs(den_val) < 1e-10:  # Very close to zero
                y_values.append(np.nan)  # Use NaN to create gap at asymptote
            else:
                y = num_val / den_val
                # Limit extreme values for better visualization
                if abs(y) > 20:
                    y_values.append(np.nan)
                else:
                    y_values.append(y)
        except:
            y_values.append(np.nan)

    # Plot the function
    plt.plot(x_range, y_values, 'b-', linewidth=2, label=f'f(x) = {numerator_str} / ({denominator_str})')

    # Plot vertical asymptotes
    for va in vertical_asymptotes:
        if -10 <= va <= 10:
            plt.axvline(x=va, color='red', linestyle='--', linewidth=1.5, label=f'VA: x = {va}' if va == vertical_asymptotes[0] else '')

    # Plot horizontal asymptote
    if horizontal_asymptote and horizontal_asymptote.startswith("y = "):
        try:
            ha_value = float(horizontal_asymptote.split("=")[1].strip())
            plt.axhline(y=ha_value, color='green', linestyle='--', linewidth=1.5, label=f'HA: {horizontal_asymptote}')
        except:
            pass

    # Mark x-intercepts
    for x_int in x_intercepts:
        if -10 <= x_int <= 10:
            plt.plot(x_int, 0, 'ro', markersize=8, label='X-intercept' if x_int == x_intercepts[0] else '')

    # Mark y-intercept (if exists at x=0)
    if 0 in plot_points_dict and plot_points_dict[0] is not None:
        plt.plot(0, plot_points_dict[0], 'go', markersize=8, label='Y-intercept')

    # Set up the grid
    plt.grid(True, alpha=0.3)

    # Set axis labels
    plt.xlabel('x', fontsize=12)
    plt.ylabel('f(x)', fontsize=12)
    plt.title(f'Graph of f(x) = {numerator_str} / ({denominator_str})', fontsize=14, fontweight='bold')

    # Set axis limits
    plt.xlim(-10, 10)
    plt.ylim(-10, 10)

    # Add axes at origin
    plt.axhline(y=0, color='k', linewidth=0.5)
    plt.axvline(x=0, color='k', linewidth=0.5)

    # Add legend
    plt.legend(loc='best', fontsize=10)

    # Save the plot to a file
    plt.tight_layout()

    # Generate filename based on function
    import time
    timestamp = int(time.time())
    filename = f"rational_function_graph_{timestamp}.png"

    plt.savefig(filename, dpi=150, bbox_inches='tight')

    print(f"Graph saved as: {filename}")
    print(f"Full path: /home/adminuser/programming/projects/rational-functions/python/{filename}")
    print()

    print("High-quality graph saved! You can download it later.")
    print()

    # Close the plot
    plt.close()

    # Also display ASCII version for immediate viewing in terminal
    print("-" * 60)
    print("TERMINAL PREVIEW (ASCII):")
    print("-" * 60)
    print()

    plot_ascii_graph(numerator_str, denominator_str, plot_points_dict, vertical_asymptotes, horizontal_asymptote)


def plot_ascii_graph(numerator_str, denominator_str, plot_points_dict, vertical_asymptotes, horizontal_asymptote):
    """
    Create an improved ASCII graph for terminal viewing.
    """
    # Filter out undefined points
    valid_points = {x: y for x, y in plot_points_dict.items() if y is not None}

    if not valid_points:
        print("No valid points to graph!")
        return

    # Get ranges
    x_values = sorted(valid_points.keys())
    y_values = list(valid_points.values())

    x_min, x_max = min(x_values), max(x_values)
    y_min, y_max = min(y_values), max(y_values)

    # Add padding to y range
    y_range = y_max - y_min
    if y_range == 0:
        y_range = 1
    y_min -= y_range * 0.1
    y_max += y_range * 0.1

    # Limit y-range for display (avoid extreme values near asymptotes)
    if y_max - y_min > 20:
        y_center = (y_max + y_min) / 2
        y_min = y_center - 10
        y_max = y_center + 10

    # Graph dimensions
    width = 70
    height = 25

    # Create empty grid
    grid = [[' ' for _ in range(width)] for _ in range(height)]

    # Draw axes
    # Find where y=0 should be
    if y_min <= 0 <= y_max:
        zero_row = int(height - ((0 - y_min) / (y_max - y_min)) * height)
        if 0 <= zero_row < height:
            for col in range(width):
                grid[zero_row][col] = '─'

    # Find where x=0 should be
    if x_min <= 0 <= x_max:
        zero_col = int(((0 - x_min) / (x_max - x_min)) * width)
        if 0 <= zero_col < width:
            for row in range(height):
                if grid[row][zero_col] == '─':
                    grid[row][zero_col] = '┼'
                else:
                    grid[row][zero_col] = '│'

    # Draw vertical asymptotes
    for va in vertical_asymptotes:
        if x_min <= va <= x_max:
            va_col = int(((va - x_min) / (x_max - x_min)) * width)
            if 0 <= va_col < width:
                for row in range(height):
                    if grid[row][va_col] == ' ':
                        grid[row][va_col] = '┊'

    # Draw horizontal asymptote
    if horizontal_asymptote and horizontal_asymptote.startswith("y = "):
        try:
            ha_value = float(horizontal_asymptote.split("=")[1].strip())
            if y_min <= ha_value <= y_max:
                ha_row = int(height - ((ha_value - y_min) / (y_max - y_min)) * height)
                if 0 <= ha_row < height:
                    for col in range(width):
                        if grid[ha_row][col] == ' ':
                            grid[ha_row][col] = '·'
        except:
            pass

    # Plot the function points
    for x, y in valid_points.items():
        if x_min <= x <= x_max and y_min <= y <= y_max:
            col = int(((x - x_min) / (x_max - x_min)) * (width - 1))
            row = int((height - 1) - ((y - y_min) / (y_max - y_min)) * (height - 1))

            if 0 <= row < height and 0 <= col < width:
                grid[row][col] = '●'

    # Print the graph
    print(f"Y-axis: [{y_min:.1f}, {y_max:.1f}] | X-axis: [{x_min}, {x_max}]")
    print()
    print("Legend: ● function  │ y-axis  ─ x-axis  ┊ vert asymptote  · horiz asymptote")
    print()

    # Print top border
    print("  ╔" + "═" * width + "╗")

    # Print grid with y-axis labels
    for i, row in enumerate(grid):
        y_val = y_max - (i / height) * (y_max - y_min)
        print(f"{y_val:5.1f} ║" + "".join(row) + "║")

    # Print bottom border
    print("  ╚" + "═" * width + "╝")

    # Print x-axis labels
    x_labels = f"    {x_min}"
    x_labels += " " * (width - len(str(x_min)) - len(str(x_max))) + str(x_max)
    print(x_labels)
    print()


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

        # Ask for display mode
        print("=" * 60)
        print("CHOOSE DISPLAY MODE")
        print("=" * 60)
        print()
        print("  1. Step-by-step guide (educational - shows all work)")
        print("  2. Quick answer (just calculate and show final result)")
        print()

        mode_choice = input("Enter choice (1 or 2): ").strip()
        step_by_step = (mode_choice == '1')

        if step_by_step:
            print()
            print("Step-by-step mode selected. You'll see detailed explanations.")
        else:
            print()
            print("Quick mode selected. Calculating final answer...")

        print()

        # Analyze the function (always use graphing mode for complete analysis)
        try:
            analyze_rational_function(numerator, denominator, verbose=step_by_step, graphing_mode=True)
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
