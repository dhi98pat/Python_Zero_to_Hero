## Ask the user to enter the length of the array and then enter the values to be stored in the array. Finally, print the array.

from array import *

arr = array('i',[])

n = int(input("enter the lenght of the array: "))

for i in range(n):
    x = int(input("enter the next value: "))
    arr.append(x)
print(arr)    

val = int(input("enter the value to search: "))
k = 0
for e in arr:
    if e == val:
        print("value found at index: ", k)
        break
    k += 1
else:
        print("value not found")    

## print(arr.index(val))        