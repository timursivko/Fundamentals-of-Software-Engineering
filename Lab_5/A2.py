a = input()
for sep in '.!?':
    a = a.replace(sep, sep + '\n')

sentences = [s.strip() for s in a.split('\n') if s.strip()]

print(*sentences, sep='\n')
print(f'Предложений в тексте: {len(sentences)}')
