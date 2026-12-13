from numpy import *

# arr1 = array([

#              [1,2,3,6,3,3],
#              [4,5,6,7,6,4]
#             ])

# arr2 = arr1.flatten()

# arr3 = arr2.reshape(2,2,3)
# print(arr3) 

# m= matrix('1 2 3; 5 6 7; 1 6 7')
# print (m)
# print(diagonal(m))
# print(m.min())


m1 = matrix('1 2 3; 6 4 5; 1 6 7')
m2 = matrix('1 4 5; 6 7 8; 2 4 5')
#m3= m1 + m2
m3 = m1 * m2
print(m3)