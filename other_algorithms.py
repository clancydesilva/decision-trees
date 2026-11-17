from math import log2
from tracked_list import TrackedList


class HuffmanCoding:
    # Encapsulates Huffman tree construction using a tracked min-priority queue
    class TrackedPriorityQueue(TrackedList):
        # Min-priority queue inheriting comparison and swap tracking from TrackedList
        def __init__(self, tracked_arr: TrackedList):
            super().__init__(list(tracked_arr.array))
            self.backing_tracker = tracked_arr
            self.heap_size = len(tracked_arr)
            # Track symbol/subtree weights (which increase as nodes merge) and tree topology
            self.nodes = [
                {"weight": val, "symbol": idx, "left": None, "right": None}
                for idx, val in enumerate(tracked_arr.array)
            ]

        def compare(self, i: int, j: int) -> bool:
            # Compare active priority queue node weights and record in the backing TrackedList
            result = self.nodes[i]["weight"] < self.nodes[j]["weight"]
            self.comparisons.append((i, j, result))
            self.events.append(("cmp", i, j, result))
            self.backing_tracker.comparisons.append((i, j, result))
            self.backing_tracker.events.append(("cmp", i, j, result))
            return result

        def swap(self, i: int, j: int) -> None:
            # Swap heap nodes and mirror the index swap onto the backing TrackedList
            self.nodes[i], self.nodes[j] = self.nodes[j], self.nodes[i]
            self.array[i], self.array[j] = self.array[j], self.array[i]
            self.swaps.append((i, j))
            self.events.append(("swap", i, j))
            self.backing_tracker.swap(i, j)

        def siftDown(self, root: int, size: int) -> None:
            # Restore min-heap property from root down to size using tracked comparisons
            while True:
                left = 2 * root + 1
                right = 2 * root + 2
                if left >= size:
                    break

                # Determine smaller child deterministically
                smallest_child = left
                if right < size and self.compare(right, left):
                    smallest_child = right

                # If smaller child is less than current root, swap and continue sifting down
                if self.compare(smallest_child, root):
                    self.swap(root, smallest_child)
                    root = smallest_child
                else:
                    break

        def buildMinHeap(self) -> None:
            # Floyd bottom-up min-heap construction in O(n) comparisons
            for i in range(self.heap_size // 2 - 1, -1, -1):
                self.siftDown(i, self.heap_size)

        def buildHuffmanTree(self):
            # Repeatedly extract the two minimum-weight nodes and merge them into a parent node
            if self.heap_size <= 1:
                return self.nodes[0] if self.heap_size == 1 else None

            self.buildMinHeap()

            while self.heap_size > 1:
                # 1. Extract first minimum at index 0 by swapping to end of active heap
                self.heap_size -= 1
                if self.heap_size > 0:
                    self.swap(0, self.heap_size)
                    self.siftDown(0, self.heap_size)
                min_first = self.nodes[self.heap_size]

                # 2. Second minimum is now at index 0; merge min_first and min_second at root
                min_second = self.nodes[0]
                merged_node = {
                    "weight": min_first["weight"] + min_second["weight"],
                    "symbol": None,
                    "left": min_first,
                    "right": min_second,
                }
                self.nodes[0] = merged_node

                # 3. Sift the newly merged parent node down into its priority queue position
                self.siftDown(0, self.heap_size)

            return self.nodes[0]


def huffmanCoding(arr: TrackedList) -> TrackedList:
    # Construct a Huffman code tree from n input weights using TrackedPriorityQueue
    pq = HuffmanCoding.TrackedPriorityQueue(arr)
    pq.buildHuffmanTree()
    return arr


def isValidHuffmanResult(input_perm, output_seq) -> bool:
    # Verify permutation conservation and that the initial min-heap extraction placed the minimum weight at n-1
    if sorted(output_seq) != sorted(input_perm):
        return False
    if len(output_seq) >= 2 and output_seq[-1] != min(input_perm):
        return False
    return True


# Metadata and theoretical bounds for additional algorithms
OTHER_ALGORITHM_INFO = {
    huffmanCoding: {
        "name": "Huffman Coding",
        "time_best": "O(n log n)",
        "time_avg": "O(n log n)",
        "time_worst": "O(n log n)",
        "comparisons_best": lambda n: max(0, n - 1),
        "comparisons_worst": lambda n: int(4 * n * log2(max(n, 2))) if n >= 2 else 0,
        "swaps_best": lambda n: max(0, n - 1),
        "swaps_worst": lambda n: int(3 * n * log2(max(n, 2))) if n >= 2 else 0,
        "validator": isValidHuffmanResult,
    },
}

# Ordered list of algorithms defined in this module
OTHER_ALGORITHMS = [
    huffmanCoding,
]
