# -*- coding: utf-8 -*-
"""
Tableprint utilities
"""
from __future__ import print_function, unicode_literals
from wcwidth import wcswidth
import math
import re

__all__ = ('humantime',)


def humantime(time):
    """Converts a time in seconds to a reasonable human readable time

    Parameters
    ----------
    t : float
        The number of seconds

    Returns
    -------
    time : string
        The human readable formatted value of the given time
    """
    try:
        time = float(time)
    except (ValueError, TypeError):
        raise ValueError("Input must be numeric")

    # weeks
    if time >= 7 * 60 * 60 * 24:
        weeks = math.floor(time / (7 * 60 * 60 * 24))
        timestr = "{:g} weeks, ".format(weeks) + humantime(time % (7 * 60 * 60 * 24))

    # days
    elif time >= 60 * 60 * 24:
        days = math.floor(time / (60 * 60 * 24))
        timestr = "{:g} days, ".format(days) + humantime(time % (60 * 60 * 24))

    # hours
    elif time >= 60 * 60:
        hours = math.floor(time / (60 * 60))
        timestr = "{:g} hours, ".format(hours) + humantime(time % (60 * 60))

    # minutes
    elif time >= 60:
        minutes = math.floor(time / 60.)
        timestr = "{:g} min., ".format(minutes) + humantime(time % 60)

    # seconds
    elif (time >= 1) | (time == 0):
        timestr = "{:g} s".format(time)

    # milliseconds
    elif time >= 1e-3:
        timestr = "{:g} ms".format(time * 1e3)

    # microseconds
    elif time >= 1e-6:
        timestr = "{:g} \u03BCs".format(time * 1e6)

    # nanoseconds or smaller
    else:
        timestr = "{:g} ns".format(time * 1e9)

    return timestr


def ansi_len(string):
    """Extra length due to any ANSI sequences in the string."""
    return len(string) - wcswidth(re.compile(r'\x1b[^m]*m').sub('', string))


def format_line(data, linestyle):
    """Formats a list of elements using the given line style"""
    if not data:
        return ""
    
    # Convert all data elements to strings
    str_data = [str(item) for item in data]
    
    # If linestyle is a dictionary with formatting information
    if isinstance(linestyle, dict):
        widths = linestyle.get('widths', [])
        separator = linestyle.get('separator', ' | ')
        alignment = linestyle.get('alignment', 'left')
        
        if widths:
            # Parse widths to ensure we have the right number
            widths = parse_width(widths, len(str_data))
            
            # Format each element according to its width and alignment
            formatted_elements = []
            for i, (item, width) in enumerate(zip(str_data, widths)):
                # Calculate actual width considering ANSI sequences
                actual_len = len(item) - ansi_len(item)
                padding = max(0, width - actual_len)
                
                if alignment == 'right':
                    formatted_item = ' ' * padding + item
                elif alignment == 'center':
                    left_pad = padding // 2
                    right_pad = padding - left_pad
                    formatted_item = ' ' * left_pad + item + ' ' * right_pad
                else:  # left alignment (default)
                    formatted_item = item + ' ' * padding
                
                formatted_elements.append(formatted_item)
            
            return separator.join(formatted_elements)
    
    # If linestyle is just a separator string
    elif isinstance(linestyle, str):
        return linestyle.join(str_data)
    
    # Default: space-separated
    return ' '.join(str_data)


def parse_width(width, n):
    """Parses an int or array of widths

    Parameters
    ----------
    width : int or array_like
    n : int
    """
    if isinstance(width, int):
        widths = [width] * n

    else:
        assert len(width) == n, "Widths and data do not match"
        widths = width

    return widths
