
class Safe:

	# Constructor
	def __init__(self, verbose):
		self.verbose = verbose;

	# Values should be an array of key values
	def keysInDict(self, dictObject, keyValues):

		# Check that input variables are of expected type
		if (isinstance(keyValues, list) and isinstance(dictObject, dict)):

			# Iterate through all values
			for v in keyValues:

				# Make sure v is a string
				if (isinstance(v, str)):
					
					# Check that v is in the dictObject
					if (not v in dictObject):
						if (self.verbose):
							print v + " is not in :"
							print dictObject;
							exit();
						return False;

				else:
					print "Invalid value in values array parameter: expected a string"; 
					return False;
		else:
			print "Invalid parameters: expected dict and array";
			return False;

		return True;

