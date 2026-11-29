import itertools
import numpy as np
class Proposition:
    def __init__(self, name, description):
        self.name = name
        self.description = description
        # Create unique representation mapping (name + index)
        self.element_map = {}
        self.reverse_element_map = {}
        for i, element in enumerate(self.description):
            unique_name = f"{self.name}{i+1}"
            self.element_map[element] = unique_name
            self.reverse_element_map[unique_name] = element
        
        self.power_set = [subset for i in range(len(self.description) + 1) for subset in itertools.combinations(self.description, r=i)]
    
    def get_combination_index(self, combination_str):
        """
        Takes input like "(E1, E3)" and returns the index of this combination in the power set.
        """
        # Remove parentheses and split by comma
        combination_str = combination_str.strip("()")
        if not combination_str:  # Empty set case "()"
            element_names = []
        else:
            element_names = [name.strip() for name in combination_str.split(",")]
        
        # Map back to original description elements
        try:
            original_elements = [self.reverse_element_map[name] for name in element_names]
            # Sort to match the order in power_set (combinations are ordered)
            original_elements_tuple = tuple(sorted(original_elements, key=self.description.index))
            
            # Find the index in power_set
            return self.power_set.index(original_elements_tuple)
        except (KeyError, ValueError) as e:
            raise ValueError(f"Invalid combination string: {combination_str}. Error: {e}")
    
    def format_power_set_element(self, power_set_element):
        """
        Converts a power set element (tuple) to its shortened representation.
        """
        if not power_set_element:  # Empty set
            return "[]"
        
        # Convert each element to its shortened form
        shortened_elements = [self.element_map[element] for element in power_set_element]
        return ", ".join(shortened_elements)

class Relation:
    def __init__(self, name, domain, codomain, relations):
        self.name = name
        self.domain = domain
        self.codomain = codomain
        self.relations = relations
        self.non_zero_rows = set([self.domain.get_combination_index(relation[0]) for relation in relations])
        column_indices = {name: i for i, name in enumerate(self.codomain.reverse_element_map)}
        self.target_columns = []
        for _, target in relations:
            target_name = target.strip()
            if target_name.startswith("(") and target_name.endswith(")"):
                target_name = target_name[1:-1].strip()
            if not target_name or "," in target_name:
                raise ValueError(f"Relation target {target!r} must name exactly one codomain element")
            if target_name not in column_indices:
                raise ValueError(f"Unknown codomain element in relation target {target!r}")
            self.target_columns.append(column_indices[target_name])
        self.non_zero_cols = set(self.target_columns)
    def relation_matrix(self):
        # Return a matrix of size |domain.power_set| x |codomain.description| where each entry is 0 or 1. A 1 indicates the relation holds between the two elements.
        matrix = [[0 for _ in range(len(self.codomain.description))] for _ in range(len(self.domain.power_set))]
        for (source, _), column in zip(self.relations, self.target_columns):
            matrix[self.domain.get_combination_index(source)][column] = 1
        return matrix
    
def printRelationMatrix(relation, non_zero = False):
    if non_zero and not relation.non_zero_rows:
        print("(empty relation)")
        return

    matrix = relation.relation_matrix()
    if non_zero:
        rows = sorted(relation.non_zero_rows)
        cols = sorted(relation.non_zero_cols)
    else:
        rows = range(len(matrix))
        cols = range(len(relation.codomain.description))
    # Get column headers (codomain elements in shortened format)
    col_headers = [f"{relation.codomain.name}{i+1}" for i in cols]
    # Calculate the maximum width for row labels to ensure proper alignment
    row_labels = [relation.domain.format_power_set_element(relation.domain.power_set[i]) for i in rows]
    max_row_width = max(len(label) for label in row_labels)

    # Print column headers with proper spacing
    print(" " * (max_row_width + 2), end="")  # Space for row labels
    for header in col_headers:
        print(f"{header:>5}", end="")
    print()  # New line after headers

    # Print each row with its label
    for i, row_label in zip(rows, row_labels):
        print(f"{row_label:<{max_row_width}}", end="  ")  # Left-aligned row label with padding
        for j in cols:
            print(f"{matrix[i][j]:>5}", end="")
        print()  # New line after each row



"""
hypotheses = Proposition("H", ["It rained yesterday", "It did not rain yesterday", "my neighbour spilled water"])
evidences = Proposition("E", ["The ground is wet", "There was a rainbow yesterday", "The air is humid"])

explanation_relation = [("H1", "E1"), ("H1", "E2"), ("H1", "E3"), ("H3", "E1")]
contradiction_relation = [("H1", "H2")]
Explanation = Relation("Explanation", hypotheses, evidences, explanation_relation)
Contradiction = Relation("Contradiction", hypotheses, hypotheses, contradiction_relation)

"""

'''
oxygen_hypotheses = Proposition("OH", ["Pure air contains oxygen principle.", "Pure air contains matter of fire and heat.", "In combustion, oxygen from the air combines with the burning body.", "Oxygen has weight.", "In calcination, metals add oxygen to become calxes.", "In reduction, oxygen is given off."])
phlogiston_hypotheses = Proposition("PH", ["Combustible bodies contain phlogiston.", "Combustible bodies contain matter of heat.", "In combustion, phlogiston is given off.", "Phlogiston can pass from one body to another.", "Metals contain phlogiston.", "In calcination, phlogiston is given off."])
evidences = Proposition("E", ["In combustion, heat and light are given off.", "Inflammability is transmittable from one body to another.", "Combustion only occurs in the presence of pure air.", "Increase in weight of a burned body is exactly equal to weight of air absorbed. ", "Metals undergo calcination.", "In calcination, bodies increase weight.", "In calcination, volume of air diminishes.", "In reduction, effervescence appears."])
combustion_relation = [("OH1, OH2, OH3", "E1"), ("OH1, OH3", "E3"), ("OH1, OH3, OH4", "E4"), ("OH1, OH5", "E5"), ("OH1, OH4, OH5", "E6"), ("OH1, OH5", "E7"), ("OH1, OH6", "E8")]
phlogiston_relation = [("PH1, PH2, PH3", "E1"), ("PH1, PH3, PH4", "E2"), ("PH5, PH6", "E5")]
contradiction_relation = [("OH3", "PH3"), ("OH5", "PH6")]

oxygen_explaination = Relation("Explanation", oxygen_hypotheses, evidences, combustion_relation)
phlogiston_explaination = Relation("Explanation", phlogiston_hypotheses, evidences, phlogiston_relation)
Contradiction = Relation("Contradiction", oxygen_hypotheses, phlogiston_hypotheses, contradiction_relation)
'''

#printRelationMatrix(oxygen_explaination)
#printRelationMatrix(phlogiston_explaination)
#printRelationMatrix(Contradiction)

def getScore(relation1):
    matrix1 = np.array(relation1.relation_matrix(), dtype=float)
    score =  np.sum(matrix1, axis = 1)
    
    #distribute normalize score to each cohypothesis
    for i in relation1.non_zero_rows:
        number_of_cohypotheses = len(relation1.domain.power_set[i])
        if number_of_cohypotheses > 1:
            for j in relation1.domain.power_set[i]:
                abbreviation = relation1.domain.element_map[j]
                score[relation1.domain.get_combination_index(abbreviation)] += float(score[i] / number_of_cohypotheses)


    score = score[1:len(relation1.domain.description) + 1]
    score = np.sum(score) / len(score)
    score *= len(relation1.non_zero_cols) / len(relation1.codomain.description)
    #score **= len(relation1.non_zero_cols) / len(relation1.codomain.description)

    return score

def returnRelations(hypothese, evidences, explanation, contradiction):
    pass
    
    

hypothesis_set = Proposition("H", ["Pure air contains oxygen principle.", "Pure air contains matter of fire and heat.", "In combustion, oxygen from the air combines with the burning body.", "Oxygen has weight.", "In calcination, metals add oxygen to become calxes.", "In reduction, oxygen is given off.", "Combustible bodies contain phlogiston.", "Combustible bodies contain matter of heat.", "In combustion, phlogiston is given off.", "Phlogiston can pass from one body to another.", "Metals contain phlogiston.", "In calcination, phlogiston is given off."])
evidence_set = Proposition("E", ["In combustion, heat and light are given off.", "Inflammability is transmittable from one body to another.", "Combustion only occurs in the presence of pure air.", "Increase in weight of a burned body is exactly equal to weight of air absorbed. ", "Metals undergo calcination.", "In calcination, bodies increase weight.", "In calcination, volume of air diminishes.", "In reduction, effervescence appears."])

explanation_list = [("H1, H2, H3", "E1"), ("H1, H3", "E3"), ("H1, H3, H4", "E4"), ("H1, H5", "E5"), ("H1, H4, H5", "E6"), ("H1, H5", "E7"), ("H1, H6", "E8"), ("H7, H8, H9", "E1"), ("H7, H9, H10", "E2"), ("H11, H12", "E5")]
contradiction_list = [("H3", "H9"), ("H5", "H12")]

explanation_relation = Relation("Explanation", hypothesis_set, evidence_set, explanation_list)
contradiction_relation = Relation("Contradiction", hypothesis_set, hypothesis_set, contradiction_list)
