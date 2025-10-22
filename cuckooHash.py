from BitHash import BitHash, ResetBitHash 
import random
import pytest


#I hereby certify that this program is solely the result of my own work and is
#in compliance with the Academic Integrity policy of the course syllabus and the 
#academic integrity policy of the CS department.


class CuckooHash(object):

    def __init__(self, size, maxEvictions = 150):
        self.__size = size
        self.__table1 = [None] * size 
        self.__table2 = [None] * size
        self.__numItems = 0    
        self.__maxEvictions = maxEvictions  
        
        
    def __len__(self): return self.__numItems
        
        
    # This function takes a key as a parameter, hashes it twice and returns 
    # a tuple containing two indexes, one for each table    
    def hash(self, key):
        index1 = BitHash(key)           
        index2 = BitHash(key, 10)
        
        return (index1 % self.__size , index2 % self.__size)   
        
    # The insert method takes two parameters, k as the key and d as the data    
    def insert(self, k, d):
        
        if self.__numItems >= self.__size: self.__grow()  #if both tables combined are 50% full, grow the size of the table
            
        index1, index2 = self.hash(k)                     # hash the given key                  
        index = index1                                    # always start with insertion in the first table 
        table = self.__table1
          
        for i in range(self.__maxEvictions):              # This loop ensures the insertion does not perform more than the desired limit for 
                                                          # number of evictions in a row 
                
                if table[index] is None:                  # if the index in the current table is empty
                    table[index] = (k,d)                  # insert the key data pair, increment num of items and return True
                    self.__numItems += 1
                    return True
                
                (k,d), table[index] = table[index], (k,d)     # else, evict the item in that index and insert the new key data pair instead
                                                              # save the evicted key data pair as the new (k,d) tuple to insert it in the other table
                                                               
    
                if table == self.__table1:                    # if this time of the loop we are checking the first table
                    index1, index2 = self.hash((k,d)[0])      # hash the the evicted pair's key
                    index = index2                            # use the index for the second table and change table to the second table 
                    table = self.__table2  
               
                else:                               
                    index1, index2 = self.hash((k,d)[0])     # else, we were checking the second table- hash the evicted pair's key
                    index = index1                           # and check the first table next time through the loop 
                    table = self.__table1
            
            
        self.__grow(reset = True)       # if we're out of the loop, means we've reached max evictions, grow the tables and reset bit hash  
        self.insert(k,d)                # insert the evicted key data pair
    
        return True        
    
    
    # This method takes key k as a parameter. If the key is in the cuckoohash, the method returns the data associated with that key. 
    # if the key is not found, the method will return "None"
    def find(self, k):
        
        index1, index2 = self.hash(k)                 # get the indexes of the given key for each table
        pair1 = self.__table1[index1]                 # check for the given key in both tables 
        pair2 = self.__table2[index2]                 
        if pair1 and pair1[0] == k:  return pair1[1]  #if the key is found, return the data stored as the second position of the tuple 
        if pair2 and pair2[0] == k:  return pair2[1]
    
                                                          
        return None                                   # return None if the key was not found 
    
    
    # This method takes a key, k, as a parameter. 
    # The method deletes the key data pair associated with the key and return True if deletion was successful
    # otherwise, returns False.
    def delete(self, k):
        
        index1, index2 = self.hash(k)                 # get the indexes of the given key for each table
        pair1 = self.__table1[index1]                 # check for the given key in both tables 
        pair2 = self.__table2[index2]  
        if pair1 and pair1[0] == k:                   #if the key is found, change that index in the table to None
            self.__table1[index1] = None 
            self.__numItems -= 1                      #decrement number of items and return True if the key was successfully removed 
            return True 
        
        elif pair2 and pair2[0] == k:
            self.__table2[index2] = None
            self.__numItems -= 1
            return True 
        

        return False  
                                                     # if the key is not in any of the tables, return False 
        
                                   
        
    def __grow(self, reset = False):
        
        size = 2*self.__size                   # set the new size to be twice the size of the original table
        if reset: 
            ResetBitHash()                     # invoked when max evictions was reached. get a new hash function with reset bit hash 
        
        new = CuckooHash(size)                 # create a new cuckooHash object in the new size
        
        for i in range(self.__size):           # loop through both tables and insert all the key data tuples in the new CuckooHash object
            pair1 = self.__table1[i]
            pair2 = self.__table2[i]
            if pair1: 
                new.insert(pair1[0], pair1[1])  #insert the key and data to the new cuckoohash object 

            if pair2: 
                new.insert(pair2[0], pair2[1])
                
                
        self.__table1 = new.__table1        # set the original tables to the new tables      
        self.__table2 = new.__table2
        self.__numItems = new.__numItems    # set the number of items to new's number of items
        self.__size = new.__size            # set size to the new size
        
         

#TESTS GROW 

#This test inserts size key data pairs, twice the size of the cuckoohash object which makes it grow
# and then checks that that that all were inserted and can be found using the find method
# The tests run on cukoohash objects of different sizes 


def test_growSmall(): 
    c = CuckooHash(10) 
    size = 20
    for i in range(size):
        c.insert(i, str(i))
    assert len(c) == size 
    for i in range(size):
        assert c.find(i) == str(i)     
    


def test_growSimple(): 
    c = CuckooHash(200) 
    size = 400
    for i in range(size):
        c.insert(i, str(i))
    assert len(c) == size 
    for i in range(size):
        assert c.find(i) == str(i)     
    

def test_growMedium(): 
    c = CuckooHash(2000) 
    size = 4000
    for i in range(size):
        c.insert(i, str(i))
    assert len(c) == size 
    for i in range(size):
        assert c.find(i) == str(i)  
        


def test_growBig(): 
    c = CuckooHash(10000) 
    size = 20000
    for i in range(size):
        c.insert(i, str(i))
    assert len(c) == size 
    for i in range(size):
        assert c.find(i) == str(i)
    


    
#TESTS INSERT 

#This test inserts 5 key data pairs and makes sure the number of insertions matches the legnth 

def test_insertTiny(): 
    c = CuckooHash(20) 
    size = 5
    for i in range(size):
        c.insert(i, str(i))
    assert len(c) == size 
    

#This test inserts a random size of key data pairs and makes sure the number of insertions matches the legnth 

def test_insertSimple(): 
    c = CuckooHash(500) 
    size = random.randint(10,200)
    for i in range(size):
        c.insert(i, random.random())
    assert len(c) == size 
    

def test_insertSimple2(): 
    c = CuckooHash(1000) 
    size = 450
    for i in range(size):
        c.insert(i, random.random())
    assert len(c) == size 


#These tests check insertion with with grow and make sure that the number of insertions matches
#the length of the cuckoohash object 
# The tests run on cukoohash objects of different sizes 


def test_insertSmall(): 
    c = CuckooHash(100) 
    size = 80
    for i in range(size):
        c.insert(i, random.random())
    assert len(c) == size
    

def test_insertMedium(): 
    c = CuckooHash(1000) 
    size = 700
    for i in range(size):
        c.insert(i, random.random())
    assert len(c) == size
    

def test_insertBig(): 
    c = CuckooHash(10000) 
    size = 7000
    for i in range(size):
        c.insert(i, random.random())
    assert len(c) == size
    

def test_insertBig2(): 
    c = CuckooHash(10000) 
    size = 20000
    for i in range(size):
        c.insert(i, random.random())
    assert len(c) == size



#TESTS DELETE 

#These tests insert size number of key data pairs, delete a percentage of the pairs and then 
#check that the length is matching the size of the remaining pairs, and that the deleted keys can not be found
# The tests run on cukoohash objects of different sizes 

def test_deleteSmall(): 
    c = CuckooHash(10) 
    size = 8
    for i in range(size):
        c.insert(i, random.random())    
    for i in range(int(size/2)): 
        c.delete(i)
    assert len(c) == int(size*0.5)
    for i in range(int(size/2)):
        assert c.find(i) == None    
    

def test_deleteSimple(): 
    c = CuckooHash(400) 
    size = 100
    for i in range(size):
        c.insert(i, random.random())
        
    for i in range(int(size/2)): 
        c.delete(i)
    
    assert len(c) == int(size*0.5)
    for i in range(int(size/2)):
        assert c.find(i) == None    
    
    
def test_deleteMedium(): 
    c = CuckooHash(1000) 
    size = 400
    for i in range(size):
        c.insert(i, random.random())
        
    for i in range(int(size/4)): 
        c.delete(i)
    
    assert len(c) == int(size*0.75)
    for i in range(int(size/4)):
        assert c.find(i) == None
    
    
    
def test_deleteBig(): 
    c = CuckooHash(10000) 
    size = 6000
    for i in range(size):
        c.insert(i, random.random())
        
    for i in range(int(size/2)): 
        c.delete(i) 
    
    assert len(c) == int(size*0.5)
    for i in range(int(size/2)):
        assert c.find(i) == None    
    

#TESTS FIND 


#These tests insert a size amount of key data pairs and then loop through the cuckoohash object 
# to check that all the ket data pairs are there and that each key returns its matching data 
# The tests run on cukoohash objects of different sizes 

def test_findSmall():
    c = CuckooHash(10) 
    size = 5
    for i in range(size):
        c.insert(i, str(i))
    for i in range(size):
        assert c.find(i) == str(i) 
        
        
def test_findSimple():
    c = CuckooHash(50) 
    size = 30
    for i in range(size):
        c.insert(i, str(i))
    for i in range(size):
        assert c.find(i) == str(i) 
        
        
def test_findSimple2():
    c = CuckooHash(100) 
    size = 40
    for i in range(size):
        c.insert(i, str(i))
    for i in range(size):
        assert c.find(i) == str(i)  
        

def test_findMedium():
    c = CuckooHash(1000) 
    size = 350
    for i in range(size):
        c.insert(i, str(i))
    for i in range(size):
        assert c.find(i) == str(i) 
        
        
def test_findBig():
    c = CuckooHash(10000) 
    size = 4000
    for i in range(size):
        c.insert(i, str(i))
    for i in range(size):
        assert c.find(i) == str(i) 
        
        
pytest.main(["-v", "-s", "cuckooHash.py"])                  
