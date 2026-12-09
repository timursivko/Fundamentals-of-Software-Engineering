text = input()

while (a := text.rfind('(')) != -1:
    close = text.find(')', a)
    if close == -1:
        break

    start = a - 1 if a > 0 and text[a - 1] == ' ' else a
    text = text[:start] + text[close + 1:]

print(text.strip())
