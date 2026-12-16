value = "50%"
parentpx = "264"
unitf = value[-2]
unitb = value[-1]
stdnum = 0
if not unitb == "%":
    amount = float(value[:-2])
    if not value[-2:] == "px":
        match unitf:
            case "v":
                if unitb == "w":
                    stdnum = 480
                elif unitb == "h":
                    stdnum = 272
                else:
                    print(f"Not supprted command yet: {value[-2:]}")
            case _:
                print(f"Not supprted command yet: {value[-2:]}")
        px = int(stdnum / (100 / amount))
    else:
        px = int(amount)
else:
    amount = float(value[:-1])
    px = int(int(parentpx) / (100 / amount))

print(px)