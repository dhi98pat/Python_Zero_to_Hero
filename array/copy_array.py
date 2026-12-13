from numpy import *

# arr1 = array([1, 2, 3, 4, 5])
# arr2 = array([6, 7, 8, 9, 10])

# arr3 = arr1 + arr2
# print("Addition of two arrays:", arr3)


# arr1 = array([1, 2, 3, 4, 5])
# print(sum(arr1)) 
# print(min(arr1)) # Output: 1
# print(unique(arr1)) # Output: [1 2 3 4 5]

# arr1 = array([1, 2, 3, 4, 5])
# arr2 = array([6, 7, 8, 9, 10])

# print(concatenate((arr1, arr2))) # Output: [ 1  2  3  4  5  6  7  8  9 10]


arr1 = array([1, 2, 3, 4, 5])
#arr2 = arr1
arr2 = arr1.view() # view() creates a new array object that looks at the same data
#arr2 = arr1.copy() # copy() creates a new array object with its own data
arr1[1] = 20
print (arr1)
print (arr2)

print (id(arr1))
print (id(arr2))