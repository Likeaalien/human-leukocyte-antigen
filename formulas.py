import numpy as np

HLA_LOCI = {
    "A": ("A*",),
    "B": ("B*",),
    "C": ("C*",),
    "DR": ("DRB", "DRA"),
    "DQ": ("DQA", "DQB"),
    "DP": ("DPA", "DPB")
}

# Calculates cosine similarity between two countries HLA allele frequencies.
def cosine_similarity(country_a_data, country_b_data):
    total_similarity = 0
    shared_country_count = 0

    for locus in HLA_LOCI:
        country_a_allel = country_a_data.get(locus, {})
        country_b_allel = country_b_data.get(locus, {})

        if not country_a_allel or not country_b_allel:
            continue

        shared_country_count += 1

        alleles_union = sorted(set(country_a_allel) | set(country_b_allel))

        vec_A = np.array([country_a_allel.get(key, 0) for key in alleles_union], dtype=float)
        vec_B = np.array([country_b_allel.get(key, 0) for key in alleles_union], dtype=float)

        total_similarity += np.dot(vec_A, vec_B) / (np.linalg.norm(vec_A) * np.linalg.norm(vec_B))

    if shared_country_count == 0:
        return None
        
    average_similarity = total_similarity / shared_country_count
    
    return average_similarity