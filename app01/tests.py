from django.test import TestCase


# Create your tests here.
dict= {'a':1,'b':4,'c':2}

dic2 = sorted(dict.items(),key = lambda x:x[1],reverse = True)
print(dic2)