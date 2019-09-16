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
    META_FIELDS = []

    # Define expected class attributes
    EXPECTED_ATTRIBUTES = []

    # Expected generate details are unique elements of attributes and details
    META_GENERATE_FIELDS = list(set(EXPECTED_ATTRIBUTES))

    # Load expected details
    def __init__(self, metadata):

        # Define details dict
        self.metadata = {}

        # Fill dataset dict with expected details or None if not present
        for key in self.META_FIELDS:
            if key in metadata:
                self.metadata[key] = metadata[key]
            else:
                self.metadata[key] = None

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
        for detail in self.META_FIELDS:
            if detail in self.metadata:
                summary[detail] = self.metadata[detail]

        return summary
