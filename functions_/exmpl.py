# def greet():                  # defing a function
#     print("Hello")
#     print("Good Morning")
# greet()    ## calling a function

def add_sub (x,y):
    c = x + y
    d = x - y
    return c,d

result1, result2 = add_sub(5,6)
print(result1, result2)    