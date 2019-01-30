'''
Safe.py by Dalofeco

Safe.py provides convenience safety and reliability assuring methods
that make convinient safety features easy to access from any project

March 2018
'''

# Verbose logging option
VERBOSE = True


# Validates input passed in as originalValue 
# and makes sure each value is present within
# the whitelist array provided as permittedValues
# 
# NOTE: All values in permittedValues array must be
#       of the same type as originalValue and 
#       comparable using '==' operator.
# 
# PARAMETERS:
#   originalValue: *
#   permittedValues: list
#
def inputValidator(originalValue, permittedValues):
    # Make sure permittedValues is a list
    if isinstance(permittedValues, list):

        # Make sure permittedValues list is not empty
        if len(permittedValues) != 0:

            # Cycle through each value in permittedValues
            for value in permittedValues:

                # Make sure originalValue is of same type as the value
                if isinstance(originalValue, type(value)):

                    # If there is a match, then return true
                    if originalValue == value:
                        return True

                # Throw type error if not same value
                else:
                    print("Safe.inputValidator: Values in list don't have required type.")
                    return False
    else:
        print("Safe.inputValidator: PermittedValues list cannot be empty.")
        return False

    return False


# Checks for the existance of each key specified in 
# keyValues array in the specified dictObject. Returns
# true if all keys were found, false if at least was not.
# 
# PARAMETERS:
#   dictObject: dictionary
#   keyValues: array
#
def keysInDict(dictObject, keyValues):
    # Values should be an array of key values

    # Check that input variables are of expected type
    if isinstance(keyValues, list) and isinstance(dictObject, dict):

        # Iterate through all values
        for v in keyValues:

            # Make sure v is a string
            if isinstance(v, str):

                # Check that v is in the dictObject
                if v not in dictObject:
                    if VERBOSE:
                        print(v + " is not in :")
                        print(dictObject)
                    return False
            else:
                if VERBOSE:
                    print("Invalid value in key values array parameter: expected a string")

                return False
    else:
        if VERBOSE:
            print("Invalid parameters: expected dict and array, got {} and {}".format(type(dictObject), type(keyValues)))

        return False

    return True


# Tries to create directory without overwriting a 
# previous one. The directory is specified by parameter.
# 
# PARAMETERS:
#   dir: string
# def tryCreateDirectory(directory):
#     try:
#         dirs = os.listdir(directory)
#         os.mkdir(directory)
#         return True
#
#     except FileExistsError:
#         return False
