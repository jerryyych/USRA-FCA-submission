import numpy as np

def map_description(abbrev, description, element_map):
    element_map[abbrev] = description
    element_map[description] = abbrev
    return element_map


class PowerSet:
    """
    A class to generate and manage a power set with efficient index lookup.
    """
    
    def __init__(self, elements):
        """
        Initialize the PowerSet with a collection of elements.
        
        Args:
            elements: An iterable of strings (or any hashable elements)
        """
        self.elements = list(elements)
        self.power_set = []
        self._index_map = {}
        self._generate_power_set()
    
    def _generate_power_set(self):
        """Generate all subsets using bit manipulation approach."""
        n = len(self.elements)
        for i in range(2**n):
            subset = frozenset(
                self.elements[j] 
                for j in range(n) 
                if i & (1 << j)
            )
            self.power_set.append(subset)
            self._index_map[subset] = len(self.power_set) - 1
    
    def get_index(self, element):
        """
        Get the index of a subset in the power set.
        
        Args:
            element: The subset to look up (can be a set, frozenset, list, or tuple)
        
        Returns:
            The index of the subset, or None if not found
        """
        if not isinstance(element, frozenset):
            element = frozenset(element)
        return self._index_map.get(element)


def print_power_set_relations(list_of_strings, list_of_tuples_1, list_of_tuples_2, skip_zeros=False):
    """
    For each element in the power set of list_of_strings and each element in list_of_strings,
    print whether the pair is in list_of_tuples_1 (print 1), list_of_tuples_2 (print -1), 
    or neither (print 0).
    
    Args:
        list_of_strings: A list of strings to generate the power set from
        list_of_tuples_1: List of tuples (set_of_strings, single_string) - pairs to mark as 1
        list_of_tuples_2: List of tuples (set_of_strings, single_string) - pairs to mark as -1
        skip_zeros: If True, do not print tuples with value 0 (default: False)
    """
    elements = set(list_of_strings)
    lookup = {}
    for pairs, value in ((list_of_tuples_1, 1), (list_of_tuples_2, -1)):
        for subset, element in pairs:
            members = tuple(sorted(set(subset)))
            key = (members, element)
            if key in lookup and lookup[key] != value:
                raise ValueError(f"Pair {key!r} appears in both relation lists")
            unknown_members = set(members) - elements
            if unknown_members:
                raise ValueError(f"Unknown subset members in pair {key!r}: {sorted(unknown_members)!r}")
            lookup[key] = value

    if skip_zeros:
        pairs = (pair for pair in sorted(lookup) if pair[1] in elements)
    else:
        subsets = (tuple(sorted(subset)) for subset in PowerSet(list_of_strings).power_set)
        pairs = ((members, element) for members in subsets for element in list_of_strings)

    for members, element in pairs:
        subset_label = "{" + ", ".join(repr(member) for member in members) + "}" if members else "set()"
        value = lookup.get((members, element), 0)
        print(f"(({subset_label}, {element!r}), {value})")


# Test with the example from the user
if __name__ == "__main__":
    list_of_strings = ["OH1", "OH2", "OH3", "OH4", "OH5", "OH6", "PH1", "PH2", "PH3", "PH4", "PH5", "PH6", "E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8"]
    list_of_tuples_1 = [({"OH1", "OH2", "OH3"}, "E1"), ({"OH1", "OH3"}, "E3"), ({"OH1", "OH3", "OH4"}, "E4"), ({"OH1", "OH5"}, "E5"), ({"OH1", "OH4", "OH5"}, "E6"), ({"OH1", "OH5"}, "E7"), ({"OH1", "OH6"}, "E8"), ({"PH1", "PH2", "PH3"}, "E1"), ({"PH1", "PH3", "PH4"}, "E2"), ({"PH5", "PH6"}, "E5")]
    list_of_tuples_2 = [({"OH3"}, "PH3"), ({"OH5"}, "PH6")]
    
    print_power_set_relations(list_of_strings, list_of_tuples_1, list_of_tuples_2, skip_zeros=True)
