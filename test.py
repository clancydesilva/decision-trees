from itertools import permutations
from math import factorial
from tracked_list import TrackedList
from algorithms import (
    bubbleSort,
    selectionSort,
    insertionSort,
    cocktailShakerSort,
    shellSort,
    quickSortLomuto,
    quickSortHoare,
    heapSort,
    mergeSort,
    bitonicSort,
    ALL_ALGORITHMS,
    ALGORITHM_INFO,
)
from evaluate import (
    evaluate,
    evaluateAll,
    printEvaluation,
    printComparisonTable,
    runScenarios,
)
from decision_tree import DecisionTree, buildAllTrees, isValidMaxHeap
from other_algorithms import OTHER_ALGORITHMS, OTHER_ALGORITHM_INFO


def testSingleEvaluate():
    # Evaluate bubbleSort on a small input and check all output invariants
    print("\n>>> testSingleEvaluate: bubbleSort on [5, 3, 1, 4, 2]")
    result = evaluate(bubbleSort, [5, 3, 1, 4, 2])
    printEvaluation(result)

    assert result["sorted_correctly"], "Sort failed"
    assert result["replay_matches"], "Swap replay mismatch"
    assert result["comparisons_in_bounds"], f"Comparisons {result['comparisons']} out of bounds"
    assert result["swaps_in_bounds"], f"Swaps {result['swaps']} out of bounds"
    assert result["elapsed_ms"] >= 0, "Negative time"
    assert result["algorithm"] == "Bubble Sort"
    assert result["n"] == 5
    print("  PASSED\n")


def testEvaluateAllDefault():
    # Evaluate all sorting algorithms on a standard arbitrary list
    print(">>> testEvaluateAllDefault: all algorithms on [64, 34, 25, 12, 22, 11]")
    data = [64, 34, 25, 12, 22, 11]
    results = evaluateAll(data)

    assert len(results) == len(ALL_ALGORITHMS), f"Expected {len(ALL_ALGORITHMS)} results, got {len(results)}"

    for r in results:
        assert r["sorted_correctly"], f"{r['algorithm']} did not sort correctly"
        assert r["replay_matches"], f"{r['algorithm']} swap replay mismatch"
        assert r["comparisons_in_bounds"], f"{r['algorithm']} comparisons out of bounds"
        assert r["swaps_in_bounds"], f"{r['algorithm']} swaps out of bounds"
        assert r["elapsed_ms"] >= 0, f"{r['algorithm']} negative time"

    printComparisonTable(results)
    print("  PASSED\n")


def testEvaluateAllSubset():
    # Evaluate a custom subset of algorithms on a four-element list
    print(">>> testEvaluateAllSubset: [insertionSort, quickSortHoare] on [9, 1, 5, 3]")
    subset = [insertionSort, quickSortHoare]
    results = evaluateAll([9, 1, 5, 3], algorithms=subset)

    assert len(results) == 2
    assert results[0]["algorithm"] == "Insertion Sort"
    assert results[1]["algorithm"] == "Quick Sort (Hoare)"

    for r in results:
        assert r["sorted_correctly"]
        assert r["replay_matches"]
        assert r["comparisons_in_bounds"], f"{r['algorithm']} comparisons out of bounds"
        assert r["swaps_in_bounds"], f"{r['algorithm']} swaps out of bounds"

    printComparisonTable(results)
    print("  PASSED\n")


def testBestCase():
    # Test best-case scenario on pre-sorted input
    print(">>> testBestCase: all algorithms on sorted [1..10]")
    data = list(range(1, 11))
    results = evaluateAll(data)

    for r in results:
        assert r["sorted_correctly"], f"{r['algorithm']} failed on sorted input"
        assert r["comparisons_in_bounds"], f"{r['algorithm']} comparisons out of bounds"
        assert r["swaps_in_bounds"], f"{r['algorithm']} swaps out of bounds"
        assert r["swaps"] == 0 or r["algorithm"] == "Heap Sort", \
            f"{r['algorithm']} did {r['swaps']} swaps on sorted input"

    printComparisonTable(results)
    print("  PASSED\n")


def testWorstCase():
    # Test worst-case scenario on reverse-sorted input
    print(">>> testWorstCase: all algorithms on reversed [10..1]")
    data = list(range(10, 0, -1))
    results = evaluateAll(data)

    for r in results:
        assert r["sorted_correctly"], f"{r['algorithm']} failed on reverse sorted input"
        assert r["comparisons_in_bounds"], \
            f"{r['algorithm']} comparisons {r['comparisons']} out of bounds ({r['comparisons_best']}-{r['comparisons_worst']})"
        assert r["swaps_in_bounds"], \
            f"{r['algorithm']} swaps {r['swaps']} out of bounds ({r['swaps_best']}-{r['swaps_worst']})"

    printComparisonTable(results)
    print("  PASSED\n")


def testEdgeCases():
    # Test edge cases with single-element and two-element inputs
    print(">>> testEdgeCases: single element and two elements")

    for fn in ALL_ALGORITHMS:
        r1 = evaluate(fn, [42])
        assert r1["sorted_correctly"], f"{r1['algorithm']} failed on single element"
        assert r1["comparisons"] == 0, f"{r1['algorithm']} did comparisons on single element"
        assert r1["swaps"] == 0

    for fn in ALL_ALGORITHMS:
        r2 = evaluate(fn, [2, 1])
        assert r2["sorted_correctly"], f"{r2['algorithm']} failed on [2, 1]"
        assert r2["replay_matches"], f"{r2['algorithm']} replay failed on [2, 1]"

    print("  PASSED\n")


def testTiming():
    # Verify that execution timing produces non-negative floats
    print(">>> testTiming: verify elapsed_ms is a positive float for larger input")
    data = list(range(100, 0, -1))
    result = evaluate(bubbleSort, data)
    assert isinstance(result["elapsed_ms"], float)
    assert result["elapsed_ms"] >= 0
    print(f"  Bubble sort on {len(data)} elements: {result['elapsed_ms']:.3f} ms")
    print("  PASSED\n")


def testRunScenariosAll():
    # Verify scenario runner with all algorithms
    print(">>> testRunScenariosAll")
    runScenarios()
    print("  PASSED\n")


def testRunScenariosSubset():
    # Verify scenario runner with subset of algorithms
    print(">>> testRunScenariosSubset: [selectionSort, heapSort]")
    runScenarios(algorithms=[selectionSort, heapSort])
    print("  PASSED\n")


def testPrintEvaluationAll():
    # Verify detailed output printing for all algorithms on arbitrary list
    print(">>> testPrintEvaluationAll: detailed output for each algorithm on [8, 3, 6, 1, 5]")
    data = [8, 3, 6, 1, 5]
    for fn in ALL_ALGORITHMS:
        r = evaluate(fn, data)
        printEvaluation(r)
        assert r["sorted_correctly"]
        assert r["replay_matches"]
        assert r["comparisons_in_bounds"], f"{r['algorithm']} comparisons out of bounds"
        assert r["swaps_in_bounds"], f"{r['algorithm']} swaps out of bounds"
    print("  PASSED\n")


def testBitonicSort():
    # Verify the bitonic network sorts every permutation, including sizes that are not powers of two
    print(">>> testBitonicSort: all permutations for n=1..7")
    for n in range(1, 8):
        comparison_counts = set()
        for perm in permutations(range(1, n + 1)):
            tracker = TrackedList(list(perm))
            bitonicSort(tracker)
            assert tracker.array == sorted(perm), f"bitonicSort failed on {perm}"
            # Replay recorded swaps on the untouched input to confirm the annotations are faithful
            replayed = list(perm)
            for i, j in tracker.swaps:
                replayed[i], replayed[j] = replayed[j], replayed[i]
            assert replayed == tracker.array, f"bitonicSort swap replay mismatch on {perm}"
            comparison_counts.add(tracker.comparisonCount)
        # Oblivious network: comparison count must not depend on the input
        expected = ALGORITHM_INFO[bitonicSort]["comparisons_best"](n)
        assert comparison_counts == {expected}, f"n={n}: got {comparison_counts}, expected {{{expected}}}"
    print("  PASSED\n")


def testDecisionTrees():
    # Verify decision tree construction and swap-replay verification for n=3 and n=4
    print(">>> testDecisionTrees: verifying all leaves across all algorithms for n=3 and n=4")
    expected_count = len(ALL_ALGORITHMS) + len(OTHER_ALGORITHMS)
    for n in (3, 4):
        trees = buildAllTrees(n)
        assert len(trees) == expected_count
        for algo_fn, tree in trees.items():
            assert tree.verifyAllLeaves(), f"{tree.algorithm_name} failed leaf verification at n={n}"
            assert tree.leafCount() == factorial(n), (
                f"{tree.algorithm_name} expected {factorial(n)} leaves for n={n}, got {tree.leafCount()}"
            )

    # Verify custom validator predicate support (e.g. max-heap verification)
    assert isValidMaxHeap([1, 3, 2], [3, 1, 2]), "Expected [3, 1, 2] to be a valid max-heap"
    assert not isValidMaxHeap([1, 3, 2], [1, 3, 2]), "Expected [1, 3, 2] to fail max-heap check"

    # Verify hard cap rejection for n > 7
    try:
        DecisionTree(bubbleSort, 8)
        assert False, "Expected DecisionTree to reject n=8"
    except ValueError:
        pass
    print("  PASSED\n")


if __name__ == "__main__":
    testSingleEvaluate()
    testEvaluateAllDefault()
    testEvaluateAllSubset()
    testBestCase()
    testWorstCase()
    testEdgeCases()
    testTiming()
    testRunScenariosAll()
    testRunScenariosSubset()
    testPrintEvaluationAll()
    testBitonicSort()
    testDecisionTrees()
    print("\n" + "=" * 60)
    print("  ALL TESTS PASSED")
    print("=" * 60)
