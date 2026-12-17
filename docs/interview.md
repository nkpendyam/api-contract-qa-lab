# Interview drill
1. Rerun the duplicate-reference case. Explain why the second quantity differs: it detects any overwrite that a 409 alone could miss.
2. Explain 0/1/10/11 as lower/upper boundary tests; a numeric-looking string and a boolean are separate JSON type cases.
3. Describe fixture isolation: one in-memory server per method, unique loopback port and cleanup.
4. Name what this proves (local functional behavior), what it cannot prove (production behavior), and one next functional case you would add.
