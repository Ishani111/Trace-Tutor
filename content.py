# (id, name, notes the tutor must stay grounded in)
CONCEPTS = [
 ("binary_search", "Binary search", "Needs sorted data. Keep bounds lo and hi, check the middle, discard the half that cannot hold the target. O(log n)."),
 ("recursion", "Recursion", "A function solves a smaller version of the same problem. Needs a base case and progress toward it."),
]
# (id, concept, level, prompt, [(stdin, expected)])
EXERCISES = [
 ("bs1", "binary_search", 1, "Line 1: sorted integers. Line 2: target. Print its index, or -1. Use binary search.",
  [("1 3 5 7 9\n7", "3"), ("1 3 5\n2", "-1"), ("4\n4", "0")]),
 ("bs2", "binary_search", 2, "Same input, with duplicates. Print the FIRST index of the target, or -1.",
  [("1 2 2 2 3\n2", "1"), ("5 5 5\n5", "0"), ("1 3\n2", "-1")]),
 ("bs3", "binary_search", 3, "Read n. Print the integer square root of n using binary search (no math module).",
  [("0", "0"), ("17", "4"), ("1000000000000", "1000000")]),
 ("rc1", "recursion", 1, "Read n. Print n factorial using recursion.", [("0", "1"), ("5", "120")]),
 ("rc2", "recursion", 2, "Read integers on one line. Print their sum recursively.", [("1 2 3", "6"), ("-4 4", "0")]),
]
