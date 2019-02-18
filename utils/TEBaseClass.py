'''

TEBaseClass.py by Dalofeco

This file defines a generic base class that loads its 'details' property with expected values
defined as a class variable and the details dictionary parameter passed to the constructor.


'''

import abc


class TEBaseClass:

    #
    # Define expected details in a list of key values
    #   and these will be loaded every time constructor
    #   is called with a specified details dict.
    #

    # Define expected class details
    EXPECTED_DETAILS = []

    # Define expected class attributes
    EXPECTED_ATTRIBUTES = []

    # Expected generate details are unique elements of attributes and details
    EXPECTED_GENERATE_DETAILS = list(set(EXPECTED_ATTRIBUTES + EXPECTED_DETAILS))

    # Load expected details
    def __init__(self, details):

        # Define details dict
        self.details = {}

        # Fill dataset dict with expected details or None if not present
        for key in self.EXPECTED_DETAILS:
            if key in details:
                self.details[key] = details[key]
            else:
                self.details[key] = None

    #
    # Define getitem inner method for [] access
    #
    def __getitem__(self, item):
        return getattr(self, item)

    #
    #   export(self)
    #
    #   Exports all attributes and details specified
    #       by class or subclass.
    #
    #   Allows exporting of all class details. By overriding and calling the super()'s method
    #       (much like constructors) all superclass properties will also be exported.
    #
    def export(self):

        # Define an empty summary dict
        summary = {}

        # Populate with expected attributes
        for attribute in self.EXPECTED_ATTRIBUTES:
            summary[attribute] = self[attribute]

        # Populate with expected details if specified
        for detail in self.EXPECTED_DETAILS:
            if detail in self.details:
                summary[detail] = self.details[detail]

        return summary
