[cuckoo-hash-README.md](https://github.com/user-attachments/files/27410504/cuckoo-hash-README.md)
# Cuckoo Hash

A Python implementation of a Cuckoo Hash table using two hash tables and an eviction-based insertion strategy. Guarantees **O(1)** average-case lookup and deletion, with automatic table growth and full pytest coverage.

## How it works

Cuckoo hashing maintains two separate hash tables. Every key has exactly one candidate slot in each table. On insert:

1. The key is hashed twice to get one index per table
2. If the slot in table 1 is empty, insert there
3. If not, evict the existing item and place the new key — the evicted item then tries its alternate slot in table 2
4. This continues (bouncing between tables) until an empty slot is found or `maxEvictions` is reached

If `maxEvictions` is hit, the tables double in size, `BitHash` is reset to generate new hash functions, and all items are re-inserted from scratch.

## Features

- Dual-table design with two independent hash functions via `BitHash`
- Eviction-based collision resolution — no chaining, no linear probing
- Automatic table doubling when load hits 50% or max evictions is reached
- `ResetBitHash` called on cycle detection to avoid infinite eviction loops
- Full `pytest` suite covering insert, find, delete, and grow across small → large scales

## Methods

| Method | Description |
|---|---|
| `insert(k, d)` | Inserts key-data pair; grows table if needed |
| `find(k)` | Returns data for key, or `None` if not found |
| `delete(k)` | Removes key-data pair; returns `True`/`False` |
| `__len__()` | Returns current number of items stored |

## Usage

```python
from cuckooHash import CuckooHash

c = CuckooHash(size=100)
c.insert("name", "Danielle")
c.find("name")    # returns "Danielle"
c.delete("name")  # returns True
len(c)            # returns current item count
```

## Running tests

```bash
pytest -v -s cuckooHash.py
```

Tests cover insert, find, delete, and grow across table sizes from 10 to 10,000 slots, including edge cases like growing mid-insert and re-hashing after max evictions.

## Tech

Python · Data Structures · Algorithms · pytest · BitHash
