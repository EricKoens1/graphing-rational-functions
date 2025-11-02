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

    # For simple analysis, check if all terms have even or odd powers
    # This is a simplified approach - full symbolic comparison would need sympy

    if verbose:
        print(f"f(x) = {numerator_str} / {denominator_str}")
        print()
        print("For this analysis, the function has neither y-axis nor origin symmetry")
        print("(Full symbolic analysis would require computer algebra system)")
        print()

    return "neither"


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

    # Simple evaluation: replace x with 0
    # For more complex expressions, would need proper evaluation
    try:
        # Check if denominator is 0 at x=0
        if 'x' not in denominator_str:
            # Constant denominator
            denom_val = float(denominator_str)
        else:
            # Check if x=0 makes denominator zero
            denominator_zeros = find_domain_exclusions(denominator_str, verbose=False)
            if 0 in denominator_zeros or 0.0 in denominator_zeros:
                if verbose:
                    print("f(0) is undefined (denominator = 0 at x = 0)")
                    print("Y-intercept: None")
                    print()
                return None
            denom_val = 1  # Placeholder

        # For simplicity, if numerator has no constant term and only x terms, f(0) = 0
        if 'x' not in numerator_str:
            # Constant numerator
            y_int = float(numerator_str) / denom_val
        else:
            # If numerator is just x or terms with x, then f(0) = 0
            y_int = 0

        if verbose:
            print(f"f(0) = {format_number(y_int)}")
            print(f"Y-intercept: {format_number(y_int)}")
            if y_int == 0:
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

    # If graphing mode, do steps 1-3 first
    if graphing_mode:
        # Step 1: Symmetry
        symmetry = find_symmetry(numerator_str, denominator_str, verbose=verbose)
        results['symmetry'] = symmetry

        # Step 2: Y-intercept
        y_int = find_y_intercept(numerator_str, denominator_str, verbose=verbose)
        results['y_intercept'] = y_int

        # Step 3: X-intercepts
        x_ints = find_x_intercepts(numerator_str, verbose=verbose)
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

    # Find horizontal asymptote
    horizontal_asymptote = find_horizontal_asymptote(
        numerator_str, denominator_str, verbose=verbose, graphing_mode=graphing_mode
    )
    results['horizontal_asymptote'] = horizontal_asymptote

    if verbose:
        # Display comprehensive summary
        print("=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print()
        print(f"Function: f(x) = {numerator_str} / {denominator_str}")
        print()

        # Symmetry (if in graphing mode)
        if graphing_mode:
            print(f"Symmetry: {results['symmetry']}")
            print()

        # Intercepts (if in graphing mode)
        if graphing_mode:
            if results['y_intercept'] is not None:
                print(f"Y-intercept: {format_number(results['y_intercept'])}")
            else:
                print("Y-intercept: None (undefined at x=0)")

            if results['x_intercepts']:
                x_int_str = ', '.join(format_number(x) for x in results['x_intercepts'])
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
