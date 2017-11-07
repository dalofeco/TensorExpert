class PricesList:
    """An array of prices with loop around capability

    Attributes:
        prices: Array of all prices.
        index: Index of last inserted element
        maxElements: Max num of elements in array
        arrayFull: Indicates whether array is already full (overwrite)
        
    Functions: 
        addPrice(price): Adds new price onto the data structure
        average(): Calculates and returns the average of prices stored
    """
    
    def __init__(self, maxElements):
        self.prices = [];
        self.index = 0;
        self.maxElements = maxElements;
        self.arrayFull = False;
    
    # Adds price onto array
    def addPrice(self, price):
        
        # Check if array is already full
        if (len(self.prices) == self.maxElements):
            
            # If index is past limit, loop around
            self.index = (self.index + 1) % self.maxElements;
            
            # Mark array full
            self.arrayFull = True;

            # Update index with new price element    
            self.prices[self.index] = float(price);
        
        # Else just append new value
        else:
            self.prices.append(float(price));
            self.index += 1;
            
    # Define average function
    def average(self):
        
        # Default to -1 return value
        pricesAvg = -1;
        
        # Make sure prices is not null
        if (self.prices):
            # Make sure prices has more than one element
            if (len(self.prices) > 0):
                
                # Calculate average
                pricesAvg = sum(self.prices) / len(self.prices)
                
        return pricesAvg; 
        
    # Define marginal average function
    def marginAverage(self):
        # Default to -1 return value
        marginalAvg = -1;
        
        # Make sure prices is not null
        if (self.prices):
            # Make sure prices has more than one element
            if (len(self.prices) > 0):
                differencesSum = 0;

                for i in range(len(self.prices)-1):
                    
                    if (self.arrayFull):
                        firstIndex = (self.index + i + 2) % self.maxElements;
                        secondIndex = (self.index + i + 1) % self.maxElements;
                    else:
                        firstIndex = i + 1;
                        secondIndex = i;
                    
                    differencesSum += (self.prices[firstIndex] - self.prices[secondIndex]);
                
                marginalAvg = float(differencesSum / len(self.prices))
                
                
        return marginalAvg; 
        
        