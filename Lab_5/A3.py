a = input()
print(''.join([i.upper()[0] for i in a.split() if len(i)>=3]))
