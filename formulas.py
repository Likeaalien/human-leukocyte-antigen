import numpy as np

HLA_LOCI = {
    "A": ("A*",),
    "B": ("B*",),
    "C": ("C*",),
    "DR": ("DRB", "DRA"),
    "DQ": ("DQA", "DQB"),
    "DP": ("DPA", "DPB")
}

# Calculates cosine similarity between two vectors
def cosine_similarity_formula(vec_A, vec_B):
    norm_a = np.linalg.norm(vec_A)
    norm_b = np.linalg.norm(vec_B)

    if norm_a == 0 or norm_b == 0:
        return None

    total_similarity = np.dot(vec_A, vec_B) / (norm_a * norm_b)

    return total_similarity

# Calculates Bray-Curtis dissimilarity between two vectors
def bray_curtis_formula(vec_A, vec_B):
    allele_frequency_overlap = 0

    for i in range(len(vec_A)):
        allele_frequency_overlap += min(vec_A[i], vec_B[i])

    freq_sum_a = np.sum(vec_A)
    freq_sum_b = np.sum(vec_B)

    denominator = freq_sum_a + freq_sum_b
    if denominator == 0:
        return None
    # Ovo sam lose skapirao 1 - broj ustvari predstavlja razlicite alele a ne slicne
    bray_curtis_dissimilarity = 2 * allele_frequency_overlap / denominator

    return bray_curtis_dissimilarity

# Calculates Jensen-Shannon divergence between two vectors
def jensen_shannon_formula(vec_A, vec_B):
    jsd = 0

    for i in range(len(vec_A)):
        p_i = vec_A[i]
        q_i = vec_B[i]
        m_i = (p_i + q_i) / 2

        if p_i > 0:
            jsd += p_i * np.log2(p_i / m_i) / 2
        if q_i > 0:
            jsd += q_i * np.log2(q_i / m_i) / 2

    return jsd

# Prepares allele frequency vectors for each shared HLA locus
def prepare_allele_vectors(country_a_data, country_b_data):
    cosine_similarity_calculation = 0
    bray_curtis_dissimilarity_calculation = 0
    jensen_shannon_divergence_calculation = 0
    shared_country_count = 0

    for locus in HLA_LOCI:
        country_a_allel = country_a_data.get(locus, {})
        country_b_allel = country_b_data.get(locus, {})

        if not country_a_allel or not country_b_allel:
            continue

        shared_country_count += 1

        alleles_union = sorted(set(country_a_allel) | set(country_b_allel))

        vec_country_a = np.array([country_a_allel.get(key, 0) for key in alleles_union], dtype=float)
        vec_country_b = np.array([country_b_allel.get(key, 0) for key in alleles_union], dtype=float)

        cosine_similarity_calculation += cosine_similarity_formula(vec_country_a, vec_country_b)
        bray_curtis_dissimilarity_calculation += bray_curtis_formula(vec_country_a, vec_country_b)
        jensen_shannon_divergence_calculation += jensen_shannon_formula(vec_country_a, vec_country_b)

    if shared_country_count == 0:
        return None
        
    average_similarity = cosine_similarity_calculation / shared_country_count
    average_bray_curtis_dissimilarity = bray_curtis_dissimilarity_calculation / shared_country_count
    average_jensen_shannon_divergence_calculation = jensen_shannon_divergence_calculation / shared_country_count
    
    return average_similarity, average_bray_curtis_dissimilarity, average_jensen_shannon_divergence_calculation