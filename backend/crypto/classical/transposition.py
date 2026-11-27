from math import ceil


def rail_fence(text, key, decrypt=False, pattern=False):
    data = str(text)
    rails = int(key)
    if rails < 2:
        raise ValueError("Rail Fence requires at least 2 rails")
    if not decrypt:
        rows = ["" for _ in range(rails)]
        r = 0
        direction = 1
        zigzag = []
        for c in data:
            rows[r] += c
            zigzag.append(r)
            if r == rails-1:
                direction = -1
            elif r == 0:
                direction = 1
            r += direction
        result = "".join(rows)
        return {"result": result, "zigzag": zigzag} if pattern else result
    zigzag = []
    r = 0
    direction = 1
    for _ in data:
        zigzag.append(r)
        if r == rails-1:
            direction = -1
        elif r == 0:
            direction = 1
        r += direction
    counts = [zigzag.count(i) for i in range(rails)]
    rows = []
    pos = 0
    for count in counts:
        rows.append(data[pos:pos+count])
        pos += count
    output = []
    offsets = [0]*rails
    for rail in zigzag:
        output.append(rows[rail][offsets[rail]])
        offsets[rail] += 1
    return "".join(output)


def _permutation(size, key):
    values = [int(x) for x in str(key).replace(",", " ").split()]
    if sorted(values) != list(range(size)):
        raise ValueError(f"Permutation key must contain each index 0 to {size-1}")
    return values


def block_transposition(text, key, decrypt=False, block_size=None):
    block_size = int(block_size or 0)
    if block_size < 2:
        raise ValueError("Block size must be at least 2")
    perm = _permutation(block_size, key)
    inverse = [0]*block_size
    for i,p in enumerate(perm):
        inverse[p] = i
    result = []
    data = str(text)
    for start in range(0, len(data), block_size):
        block = data[start:start+block_size]
        if len(block) < block_size:
            if decrypt:
                result.append(block)
            else:
                padded = block.ljust(block_size, "X")
                result.append("".join(padded[i] for i in perm))
            continue
        order = inverse if decrypt else perm
        rearranged = "".join(block[i] for i in order)
        result.append(rearranged)
    result = "".join(result)
    return result.rstrip("X") if decrypt else result


def _column_order(keyword):
    keyword = str(keyword).upper()
    if not keyword or not keyword.isalpha():
        raise ValueError("Columnar keyword must contain letters only")
    return sorted(range(len(keyword)), key=lambda i: (keyword[i], i))


def keyed_columnar(text, key, decrypt=False, matrix=False, original_length=None):
    data = str(text)
    order = _column_order(key)
    width = len(key)
    if not decrypt:
        rows = [data[i:i+width] for i in range(0,len(data),width)]
        result = "".join("".join(row[col] for row in rows if col < len(row)) for col in order)
        return {"result":result,"before":rows,"after":order} if matrix else result
    length = len(data)
    rows_count = ceil(length/width)
    lengths = [ceil((length-i)/width) for i in range(width)]
    columns = {}
    pos = 0
    for col in order:
        take = rows_count if col < length % width or length % width == 0 else rows_count-1
        columns[col] = data[pos:pos+take]
        pos += take
    out = []
    for r in range(rows_count):
        for c in range(width):
            if r < len(columns[c]):
                out.append(columns[c][r])
    result = "".join(out)
    return result[:original_length] if original_length is not None else result


def combined(text, keyless_key, keyed_key, keyless_method="rail", decrypt=False):
    if not decrypt:
        if keyless_method == "rail":
            stage1 = rail_fence(text, keyless_key)
        else:
            stage1 = block_transposition(text, keyless_key, block_size=int(keyless_key))
        stage2 = keyed_columnar(stage1, keyed_key)
        return {"stage1":stage1,"stage2":stage2,"result":stage2}
    stage1 = keyed_columnar(text, keyed_key, decrypt=True, original_length=len(text))
    if keyless_method == "rail":
        stage2 = rail_fence(stage1, keyless_key, decrypt=True)
    else:
        stage2 = block_transposition(stage1, keyless_key, decrypt=True, block_size=int(keyless_key))
    return {"stage1":stage1,"stage2":stage2,"result":stage2}


def double_transposition(text, key1, key2, decrypt=False):
    if decrypt:
        stage1 = keyed_columnar(text, key2, decrypt=True)
        stage2 = keyed_columnar(stage1, key1, decrypt=True)
        return {"stage1":stage1,"stage2":stage2,"result":stage2}
    stage1 = keyed_columnar(text, key1)
    stage2 = keyed_columnar(stage1, key2)
    return {"stage1":stage1,"stage2":stage2,"result":stage2}
