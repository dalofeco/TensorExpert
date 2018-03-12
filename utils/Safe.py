# Verbose logging option
VERBOSE = True
        
# Validates input with whitelist
def inputValidator(originalValue, permittedValues):
    # Original value of same type as elements in permittedValues list
    # Make sure permittedValues list is not empty
    if (len(permittedValues) != 0):
        for value in permittedValues:

            # Make sure originalValue is of same type as the value
            if (isinstanceof(originalValue, type(value))):

                # If there is a match, then return true
                if (originalValue == value):
                    return True;

            # Throw type error if not same value
            else:
                print("inputValidator: Values in list don't have required type.");
                return False;
    else:
        print("inputValidator: PermittedValues list cannot be empty.")
        return False;

    return False;

# Values should be an array of key values
def keysInDict(dictObject, keyValues):
    # Check that input variables are of expected type
    if (isinstance(keyValues, list) and isinstance(dictObject, dict)):

        # Iterate through all values
        for v in keyValues:

            # Make sure v is a string
            if (isinstance(v, str)):

                # Check that v is in the dictObject
                if (not v in dictObject):
                    if (VERBOSE):
                        print(v + " is not in :")
                        print(dictObject);
                    return False
            else:
                if (VERBOSE):
                    print("Invalid value in values array parameter: expected a string"); 

                return False;
    else:
        if (VERBOSE):
            print ("Invalid parameters: expected dict and array");

        return False;

    return True;

# Try to create directory, ignore if already exists
def tryCreateDirectory(dir):
    try:
        os.mkdir(dir)
        return True
    
    except FileExistsError:
        return False
        
