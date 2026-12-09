from collections import Counter
from itertools import zip_longest


def dezip(b: str):
    h = ''
    for i, let in enumerate(b):
        if let.isdigit():
            h += (int(let) - 1) * b[i + 1] # ну там после ещё одно добавляеться поэтому -1
            continue

        h += let

    return h

dnas = {}
with open("AA5/sequences.1.txt") as file:
    while a := file.readline().strip():
        protein, organism, dna = a.split("	")
        dna = dezip(dna)

        dnas.update({protein: {"dna": dna, "organism": organism}})

with open("AA5/commands.1.txt") as file, open("AA5/genedata.hi.1.txt", 'w') as out:
    out.write("Tsimur Siuko\nGenetic Searching\n")
    i = 0
    while a := file.readline().strip():
        i += 1

        out.write("--------------------------------------------------------------------------\n")
        command, *args = a.split("	")

        out.write(f"{i:03d}   {command}   {"   ".join(args)}\n")
        match command:
            case 'search':
                out.write("organism				protein\n")
                ser = dezip(args[0])

                found = ["		".join((v['organism'], k, '\n')) for k, v in dnas.items() if ser in v['dna']]
                if found:
                    out.write("".join(found))
                else:
                    out.write("NOT FOUND\n")

            case 'diff':
                if any((found := x) not in dnas for x in args):
                    print("MISSING:", found)
                    continue

                diff = sum(k != v for k, v in zip_longest(dnas[args[0]]['dna'], dnas[args[1]]['dna']))
                out.write(f"amino-acids difference: \n{diff}\n")

            case 'mode':
                ct = Counter(dnas[args[0]]['dna'])
                key, occurs = max(ct.items(), key=lambda a: (a[1], -ord(a[0])))

                out.write("amino-acid occurs: \n")
                out.write(f"{key:<11}{occurs}\n")



    out.write("--------------------------------------------------------------------------\n")
